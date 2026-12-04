import csv
import hashlib
import io
import json
import os
import secrets
import time
import tempfile
import uuid
from contextlib import asynccontextmanager
from datetime import date
from typing import Annotated
from pathlib import Path

from fastapi import Cookie, Depends, FastAPI, File, Form, HTTPException, Response, UploadFile
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from openpyxl import Workbook
from pydantic import BaseModel, Field
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from .analysis import SOLUTION_WEIGHTS, TAXONOMY, rank_solutions, root_cause
from .ollama import OllamaError, configured_ollama
from .store import db, initialize, password_hash, recording
from .transcription import MAX_UPLOAD_BYTES


@asynccontextmanager
async def lifespan(app):
    initialize()
    yield


app = FastAPI(title="VOCALIS AI", lifespan=lifespan)


class Login(BaseModel):
    email: str = Field(max_length=320)
    password: str = Field(max_length=256)


class Action(BaseModel):
    issue: str = Field(min_length=1, max_length=100)
    description: str = Field(min_length=1, max_length=500)
    owner: str = Field(min_length=1, max_length=100)
    due: date


class Review(BaseModel):
    category: str = Field(max_length=100)
    note: str = Field(min_length=1, max_length=500)


Score = Annotated[float, Field(ge=0, le=1)]


class Alternative(BaseModel):
    description: str = Field(min_length=1, max_length=300)
    scores: dict[str, Score]


class Comparison(BaseModel):
    alternatives: list[Alternative] = Field(min_length=2, max_length=10)
    weights: dict[str, Score] | None = None


class Progress(BaseModel):
    progress: int = Field(ge=0, le=100)


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def identity(vocalis_session: str = Cookie(default="", max_length=128)):
    with db() as connection:
        user = connection.execute(
            """SELECT users.id, users.org, users.email, organizations.name
               FROM sessions JOIN users ON sessions.user=users.id
               JOIN organizations ON organizations.id=users.org
               WHERE sessions.digest=? AND sessions.expires>?""",
            (digest(vocalis_session), int(time.time())),
        ).fetchone()
    if user is None:
        raise HTTPException(401, "Sign in to continue.")
    return dict(user)


def audit(connection, user, event, target):
    connection.execute(
        "INSERT INTO audit(org,user,event,target) VALUES (?,?,?,?)",
        (user["org"], user["id"], event, target),
    )


@app.middleware("http")
async def request_policy(request, call_next):
    if request.method not in ("GET", "HEAD", "OPTIONS") and request.headers.get("sec-fetch-site") == "cross-site":
        return Response(status_code=403)
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; script-src 'self'; style-src 'self'; "
        "object-src 'none'; frame-ancestors 'none'; base-uri 'none'"
    )
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/api/health")
def health():
    with db() as connection:
        connection.execute("SELECT count(*) FROM organizations").fetchone()
    return {"status": "ok"}


@app.post("/api/login")
def login(body: Login, response: Response):
    with db() as connection:
        user = connection.execute(
            "SELECT * FROM users WHERE email=?", (body.email.strip().lower(),),
        ).fetchone()
        stored = user["password"] if user else "00000000000000000000000000000000:"
        if not secrets.compare_digest(password_hash(body.password, stored.split(":")[0]), stored):
            raise HTTPException(401, "Invalid email or password.")
        token = secrets.token_urlsafe(32)
        now = int(time.time())
        connection.execute("DELETE FROM sessions WHERE expires<=?", (now,))
        connection.execute("INSERT INTO sessions VALUES (?,?,?)", (digest(token), user["id"], now + 28800))
        audit(connection, user, "session.created", str(user["id"]))
    response.set_cookie("vocalis_session", token, httponly=True, samesite="strict",
                        secure=os.getenv("VOCALIS_SECURE_COOKIE") == "1", max_age=28800)
    return {"email": user["email"]}


@app.post("/api/logout")
def logout(response: Response, vocalis_session: str = Cookie(default="", max_length=128)):
    with db() as connection:
        connection.execute("DELETE FROM sessions WHERE digest=?", (digest(vocalis_session),))
    response.delete_cookie("vocalis_session")
    return {"ok": True}


@app.get("/api/me")
def me(user=Depends(identity)):
    return {"email": user["email"], "organization": user["name"]}


@app.post("/api/calls", status_code=202)
def upload(audio: UploadFile = File(...), authorized: bool = Form(False), user=Depends(identity)):
    if not authorized:
        raise HTTPException(422, "Confirm authorization before uploading.")

    if audio.size is not None and audio.size > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "The WAV recording exceeds 128 MiB.")
    header = audio.file.read(12)
    if header[:4] != b"RIFF" or header[8:12] != b"WAVE":
        raise HTTPException(415, "Upload a RIFF WAV recording.")
    checksum = hashlib.sha256(header)
    size = len(header)
    call = uuid.uuid4().hex
    label = (audio.filename or "Recording").replace("\\", "/").rsplit("/", 1)[-1][:180]
    path = recording(user["org"], call)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    staged_path = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as staged:
            staged_path = Path(staged.name)
            staged.write(header)
            while chunk := audio.file.read(1024 * 1024):
                size += len(chunk)
                if size > MAX_UPLOAD_BYTES:
                    raise HTTPException(413, "The WAV recording exceeds 128 MiB.")
                checksum.update(chunk)
                staged.write(chunk)
        value = checksum.hexdigest()
        with db() as connection:
            connection.execute("BEGIN IMMEDIATE")
            previous = connection.execute(
                "SELECT id,status FROM calls WHERE org=? AND digest=?", (user["org"], value),
            ).fetchone()
            if previous:
                return {**dict(previous), "duplicate": True}
            staged_path.rename(path)
            connection.execute(
                """INSERT INTO calls(id,org,label,digest,created,status)
                   VALUES (?,?,?,?,CURRENT_TIMESTAMP,'Queued')""",
                (call, user["org"], label, value),
            )
            audit(connection, user, "call.uploaded_with_authorization", call)
    except Exception:
        path.unlink(missing_ok=True)
        raise
    finally:
        if staged_path is not None:
            staged_path.unlink(missing_ok=True)
    return {"id": call, "status": "Queued", "duplicate": False}


def call_record(connection, user, call):
    row = connection.execute("SELECT * FROM calls WHERE org=? AND id=?", (user["org"], call)).fetchone()
    if row is None:
        raise HTTPException(404, "Call not found.")
    return row


@app.get("/api/calls/{call}")
def detail(call: str, user=Depends(identity)):
    with db() as connection:
        row = dict(call_record(connection, user, call))
        history = connection.execute(
            "SELECT * FROM executions WHERE call=? ORDER BY rowid", (call,),
        ).fetchall()
        revisions = connection.execute(
            "SELECT category,note,created FROM review_revisions WHERE call=? ORDER BY id DESC",
            (call,),
        ).fetchall()
    return {key: row[key] for key in ("id", "label", "status", "created", "duration", "error", "synthetic")} | {
        "report": json.loads(row["report"]) if row["report"] else None,
        "executions": [dict(item) for item in history],
        "revisions": [dict(item) for item in revisions],
    }


def intelligence_provider():
    try:
        return configured_ollama()
    except ValueError as error:
        raise HTTPException(503, "Ollama configuration is invalid.") from error


@app.get("/api/intelligence/health")
def intelligence_health(user=Depends(identity)):
    engine = intelligence_provider()
    if engine is None:
        return {"status": "disabled"}
    try:
        return engine.health()
    except OllamaError as error:
        raise HTTPException(503, "The configured Ollama service could not be reached or checked.") from error


@app.post("/api/calls/{call}/intelligence/stream")
def intelligence_stream(call: str, user=Depends(identity)):
    with db() as connection:
        report = call_record(connection, user, call)["report"]
        if report is None:
            raise HTTPException(409, "Process the call before starting intelligence analysis.")
    engine = intelligence_provider()
    if engine is None:
        raise HTTPException(503, "Ollama is not configured.")
    segments = json.loads(report)["segments"]

    def events():
        try:
            for event in engine.stream_analysis(segments):
                yield json.dumps(event, ensure_ascii=False) + "\n"
        except OllamaError:
            yield json.dumps({"type": "error", "message": "Ollama analysis could not complete."}) + "\n"

    return StreamingResponse(events(), media_type="application/x-ndjson")


@app.post("/api/calls/{call}/review", status_code=201)
def review(call: str, body: Review, user=Depends(identity)):
    if body.category not in {*TAXONOMY, "Unclassified"}:
        raise HTTPException(422, "Choose an existing category.")
    with db() as connection:
        row = call_record(connection, user, call)
        if row["report"] is None:
            raise HTTPException(409, "Process the call before recording a review.")
        connection.execute(
            "INSERT INTO review_revisions(call,user,category,note) VALUES (?,?,?,?)",
            (call, user["id"], body.category, body.note),
        )
        connection.execute("UPDATE calls SET status='Completed' WHERE id=? AND org=?",
                           (call, user["org"]))
        audit(connection, user, "call.reviewed", call)
    return {"status": "Completed"}


@app.get("/api/calls/{call}/audio")
def audio_download(call: str, user=Depends(identity)):
    with db() as connection:
        call_record(connection, user, call)
    path = recording(user["org"], call)
    if not path.is_file():
        raise HTTPException(404, "Audio recording unavailable.")
    return FileResponse(path, media_type="audio/wav")


@app.post("/api/calls/{call}/retry")
def retry(call: str, user=Depends(identity)):
    with db() as connection:
        call_record(connection, user, call)
        changed = connection.execute(
            "UPDATE calls SET status='Queued',error=NULL WHERE org=? AND id=? AND status='Failed'",
            (user["org"], call),
        ).rowcount
        if not changed:
            raise HTTPException(409, "Only failed calls can be retried.")
        audit(connection, user, "call.retried", call)
    return {"status": "Queued"}


@app.get("/api/overview")
def overview(days: int = 30, user=Depends(identity)):
    if not 1 <= days <= 365:
        raise HTTPException(422, "Choose between 1 and 365 days.")
    scope = (user["org"], f"-{days - 1} days")
    clause = "org=? AND created>=date('now',?)"
    category = """coalesce((SELECT category FROM review_revisions WHERE call=calls.id
                            ORDER BY id DESC LIMIT 1), json_extract(report,'$.category'))"""
    with db() as connection:
        connection.execute("BEGIN")
        totals = connection.execute(
            f"""SELECT count(*) AS total, count(report) AS processed, sum(synthetic) AS synthetic,
                count(CASE WHEN status='Failed' THEN 1 END) AS failed,
                count(CASE WHEN status IN ('Queued','Transcribing','Analyzing') THEN 1 END) AS pending,
                avg(duration) AS average_duration FROM calls WHERE {clause}""",
            scope,
        ).fetchone()
        trend = connection.execute(
            f"SELECT date(created) AS day,count(*) AS count FROM calls WHERE {clause} GROUP BY day ORDER BY day",
            scope,
        ).fetchall()
        issues = connection.execute(
            f"""SELECT {category} AS category,count(*) AS count
                FROM calls WHERE {clause} AND report IS NOT NULL GROUP BY category ORDER BY count DESC, category""",
            scope,
        ).fetchall()
        recent = connection.execute(
            f"""SELECT id,label,created,status,duration,synthetic,{category} AS category
                FROM calls WHERE {clause} ORDER BY created DESC,id DESC LIMIT 60""",
            scope,
        ).fetchall()
    return {"taxonomy": [*TAXONOMY, "Unclassified"], "solution_weights": SOLUTION_WEIGHTS, "totals": dict(totals), "trend": [dict(row) for row in trend],
            "issues": [dict(row) | {"hypotheses": root_cause(row["category"], row["count"])} for row in issues],
            "calls": [dict(row) for row in recent]}


@app.post("/api/solutions/compare")
def compare(body: Comparison, user=Depends(identity)):
    weights = body.weights if body.weights is not None else SOLUTION_WEIGHTS
    if weights.keys() != SOLUTION_WEIGHTS.keys() or sum(weights.values()) <= 0:
        raise HTTPException(422, "Supply all criterion weights and at least one positive weight.")
    options = {entry.description: entry.scores for entry in body.alternatives}
    if len(options) != len(body.alternatives) or any(scores.keys() != weights.keys() for scores in options.values()):
        raise HTTPException(422, "Use distinct alternatives and score each criterion.")
    return {"ranked": rank_solutions(options, weights), "weights": weights}


@app.get("/api/actions")
def actions(user=Depends(identity)):
    with db() as connection:
        return [dict(row) for row in connection.execute(
            """SELECT id,issue,description,owner,due,progress,
               (due<date('now') AND progress<100) AS overdue FROM actions WHERE org=? ORDER BY due,id""",
            (user["org"],),
        )]


@app.post("/api/actions", status_code=201)
def create_action(body: Action, user=Depends(identity)):
    key = uuid.uuid4().hex
    with db() as connection:
        connection.execute("INSERT INTO actions VALUES (?,?,?,?,?,?,0)",
                           (key, user["org"], body.issue, body.description, body.owner, body.due.isoformat()))
        audit(connection, user, "action.created", key)
    return {"id": key}


@app.patch("/api/actions/{key}")
def progress(key: str, body: Progress, user=Depends(identity)):
    with db() as connection:
        changed = connection.execute("UPDATE actions SET progress=? WHERE id=? AND org=?",
                                     (body.progress, key, user["org"])).rowcount
        if not changed:
            raise HTTPException(404, "Action not found.")
        audit(connection, user, "action.updated", key)
    return {"progress": body.progress}


def spreadsheet_safe(value):
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


@app.get("/api/reports/{format}")
def export(format: str, user=Depends(identity)):
    if format not in {"csv", "xlsx", "pdf"}:
        raise HTTPException(404, "Unknown report format.")
    with db() as connection:
        rows = connection.execute(
            """SELECT label,created,status,duration,
               coalesce((SELECT category FROM review_revisions WHERE call=calls.id
                         ORDER BY id DESC LIMIT 1),json_extract(report,'$.category')),synthetic
               FROM calls WHERE org=? ORDER BY created DESC,id LIMIT 10000""",
            (user["org"],),
        ).fetchall()
        audit(connection, user, "report.exported", format)
    table = [("Recording", "UTC date", "Status", "Seconds", "Category", "Synthetic")]
    table.extend(tuple(spreadsheet_safe(value) for value in row) for row in rows)
    buffer = io.BytesIO()
    if format == "csv":
        output = io.StringIO(newline="")
        csv.writer(output).writerows(table)
        buffer.write(output.getvalue().encode("utf-8-sig"))
        media = "text/csv"
    elif format == "xlsx":
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Calls"
        for row in table:
            sheet.append(list(row))
        workbook.save(buffer)
        media = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    else:
        document = canvas.Canvas(buffer, pagesize=A4)
        document.setTitle("VOCALIS AI Operations Report")
        for offset in range(0, len(table), 39):
            document.setFont("Helvetica-Bold", 16)
            document.drawString(42, 795, "VOCALIS AI | Operations report")
            document.setFont("Helvetica", 9)
            document.drawString(42, 776, f"{len(rows)} call records included (up to 10,000)")
            for index, row in enumerate(table[offset:offset + 39]):
                line = "  |  ".join(str(item or "")[:28] for item in row)
                document.drawString(42, 752 - index * 17, line[:110])
            document.showPage()
        document.save()
        media = "application/pdf"
    return Response(buffer.getvalue(), media_type=media,
                    headers={"Content-Disposition": f'attachment; filename="vocalis-calls.{format}"'})


app.mount("/", StaticFiles(directory=Path(__file__).parent / "static", html=True), name="ui")
