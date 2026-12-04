"use strict";

const get = (id) => document.getElementById(id);
let snapshot;
let activeCall;
let dashboardVersion = 0;
let callVersion = 0;
const pending = new Set(["Queued", "Transcribing", "Analyzing"]);

function node(tag, value, className) {
  const element = document.createElement(tag);
  if (value != null) element.textContent = value;
  if (className) element.className = className;
  return element;
}

function notify(message) {
  const box = get("notice");
  box.textContent = message;
  box.hidden = !message;
}

async function api(path, options = {}) {
  const response = await fetch("/api" + path, options);
  const result = await response.json();
  if (!response.ok) throw new Error(typeof result.detail === "string" ? result.detail : "Request failed.");
  return result;
}

function json(method, body) {
  return {method, headers: {"Content-Type": "application/json"}, body: JSON.stringify(body)};
}

function bindForm(id, callback) {
  get(id).addEventListener("submit", async (event) => {
    event.preventDefault();
    const form = event.currentTarget;
    const fields = new FormData(form);
    const submit = form.querySelector("button");
    submit.disabled = true;
    try {
      notify("");
      await callback(fields, form);
    } catch (error) {
      notify(error.message);
    } finally {
      submit.disabled = false;
    }
  });
}

function bars(target, rows, label) {
  target.replaceChildren();
  if (!rows.length) return target.append(node("p", "No data in this period.", "muted"));
  const max = Math.max(...rows.map((row) => row.count), 1);
  for (const row of rows) {
    const line = node("div", null, "bar-row");
    const meter = node("meter");
    meter.max = max;
    meter.value = row.count;
    meter.setAttribute("aria-label", label(row));
    line.append(node("span", label(row)), meter, node("span", row.count));
    target.append(line);
  }
}

function renderCalls() {
  if (!snapshot) return;
  const filter = get("search").value.toLowerCase();
  const rows = snapshot.calls.filter((call) =>
    [call.label, call.status, call.category].join(" ").toLowerCase().includes(filter));
  get("recent").replaceChildren();
  for (const call of rows) {
    const row = node("tr");
    const label = node("td");
    const open = node("button", call.label);
    open.addEventListener("click", () => showCall(call.id).catch((error) => notify(error.message)));
    label.append(open);
    if (call.synthetic) label.append(node("div", "Synthetic", "muted"));
    const status = node("td");
    status.append(node("span", call.status, "pill"));
    row.append(label, node("td", call.created), node("td", call.category || "—"), status);
    get("recent").append(row);
  }
  if (!rows.length) {
    const row = node("tr");
    const cell = node("td", "No matching calls.");
    cell.colSpan = 4;
    row.append(cell);
    get("recent").append(row);
  }
}

async function refresh() {
  const version = ++dashboardVersion;
  const data = await api("/overview?days=" + get("days").value);
  if (version !== dashboardVersion) return;
  snapshot = data;
  if (!get("compare-fields").childElementCount) buildComparison(data.solution_weights);
  const totals = data.totals;
  const metrics = [
    ["Total calls", totals.total], ["Processed calls", totals.processed],
    ["Awaiting processing", totals.pending], ["Failed jobs", totals.failed],
  ];
  get("metrics").replaceChildren(...metrics.map(([label, value]) => {
    const card = node("article", null, "card metric");
    card.append(node("span", label, "muted"), node("strong", value.toLocaleString()));
    return card;
  }));
  const periods = new Map();
  for (const row of data.trend) {
    const range = Number(get("days").value);
    const day = new Date(row.day + "T00:00:00Z");
    day.setUTCDate(day.getUTCDate() - (day.getUTCDay() + 6) % 7);
    const week = "Week of " + day.toISOString().slice(0, 10);
    const key = range > 30 ? row.day.slice(0, 7) : range > 7 ? week : row.day;
    periods.set(key, (periods.get(key) || 0) + row.count);
  }
  bars(get("trend"), Array.from(periods, ([day, count]) => ({day, count})), (row) => row.day);
  bars(get("categories"), data.issues, (row) => row.category);
  const items = data.issues.filter((issue) => issue.hypotheses.length);
  get("hypotheses").replaceChildren(...items.map((issue) => {
    const entry = node("details");
    entry.append(node("summary", issue.category + " · " + issue.count + " calls"));
    for (const hypothesis of issue.hypotheses) {
      entry.append(node("h3", hypothesis.status + " hypothesis"), node("p", hypothesis.hypothesis),
                   node("p", hypothesis.verification, "muted"));
    }
    return entry;
  }));
  if (!items.length) get("hypotheses").append(node("p", "No recurring classified issues in this period.", "muted"));
  const synthetic = totals.synthetic ? " · " + totals.synthetic + " synthetic records" : "";
  get("updated").textContent = "Updated " + new Date().toLocaleTimeString() + synthetic;
  renderCalls();
}

async function showCall(id) {
  const version = ++callVersion;
  const call = await api("/calls/" + id);
  if (version !== callVersion) return;
  activeCall = call;
  get("call-title").textContent = call.label;
  const target = get("call-report");
  target.replaceChildren(node("p", call.status, "pill"));
  if (call.error) {
    target.append(node("p", call.error));
    const retry = node("button", "Retry processing");
    retry.onclick = async () => {
      try {
        await api("/calls/" + id + "/retry", {method: "POST"});
        await showCall(id);
        await refresh();
      } catch (error) {
        notify(error.message);
      }
    };
    target.append(retry);
  }
  if (call.report) {
    const report = call.report;
    const audio = node("audio");
    if (!call.synthetic) {
      audio.controls = true;
      audio.preload = "none";
      audio.src = "/api/calls/" + id + "/audio";
      target.append(audio);
    } else {
      target.append(node("p", "Synthetic transcript fixture", "muted"));
    }
    target.append(node("h3", report.category), node("p", report.intent),
                  node("p", report.method, "muted"),
                  node("p", "Speaker attribution: " + report.speaker_attribution),
                  node("p", "Resolution: " + report.resolution),
                  node("p", "Quality: " + report.quality.status),
                  node("p", "Compliance: " + report.compliance.status),
                  node("h3", "Timestamped transcript"));
    const evidence = node("ol");
    report.segments.forEach((segment, index) => {
      const item = node("li");
      if (!call.synthetic) {
        const seek = node("button", segment.start.toFixed(2) + " s");
        seek.onclick = () => {
          audio.currentTime = segment.start;
          audio.play().catch((error) => notify(error.message));
        };
        item.append(seek);
      }
      item.append(node("span", " " + segment.text));
      if (segment.low_confidence) item.append(node("span", "Review segment", "pill"));
      for (const tone of report.sentiment.filter((entry) => entry.segment === index)) {
        item.append(node("span", tone.label, "pill"));
      }
      evidence.append(item);
    });
    target.append(evidence);
    if (report.transcription) {
      const transcription = report.transcription;
      target.append(node("h3", "Speech recognition"),
                    node("p", transcription.provider + " · " + transcription.model + " · " + report.language));
      for (const reason of transcription.review_reasons) target.append(node("p", reason, "muted"));
    }
    if (report.intelligence?.status === "completed") {
      const analysis = report.intelligence;
      target.append(node("h3", "Ollama analysis · " + analysis.model),
                    node("p", analysis.summary), node("p", analysis.primary_intent),
                    node("p", "Sentiment: " + analysis.sentiment));
      if (analysis.evidence_segments.length) {
        target.append(node("p", "Transcript segments: " +
          analysis.evidence_segments.map((index) => index + 1).join(", "), "muted"));
      }
    } else if (report.intelligence?.status === "unavailable") {
      target.append(node("p", "Ollama analysis unavailable.", "muted"));
    }
    if (call.revisions.length) {
      target.append(node("h3", "Human review history"));
      for (const revision of call.revisions) {
        target.append(node("p", revision.category + " · " + revision.created + " UTC"),
                      node("p", revision.note, "muted"));
      }
    }
    if (snapshot?.taxonomy) {
      const correction = node("details");
      correction.append(node("summary", "Record human review"));
      const form = node("form");
      const classification = node("select");
      classification.replaceChildren(...snapshot.taxonomy.map((category) => node("option", category)));
      classification.value = call.revisions[0]?.category || report.category;
      const categoryLabel = node("label", "Reviewed category");
      categoryLabel.append(classification);
      const note = node("textarea");
      note.required = true;
      note.maxLength = 500;
      const noteLabel = node("label", "Review note");
      noteLabel.append(note);
      const submit = node("button", "Save review");
      form.append(categoryLabel, noteLabel, submit);
      form.onsubmit = async (event) => {
        event.preventDefault();
        submit.disabled = true;
        try {
          await api("/calls/" + id + "/review", json("POST", {
            category: classification.value, note: note.value,
          }));
          await Promise.all([showCall(id), refresh()]);
        } catch (error) {
          notify(error.message);
        } finally {
          submit.disabled = false;
        }
      };
      correction.append(form);
      target.append(correction);
    }
  }
  if (!get("call-dialog").open) get("call-dialog").showModal();
}

function buildComparison(weights) {
  const table = node("table");
  const head = node("tr");
  head.append(node("th", "Criterion"), node("th", "Weight"));
  const labels = node("tr");
  labels.append(node("th", "Alternative"), node("td"));
  const alternatives = ["A", "B", "C"];
  for (const alternative of alternatives) {
    head.append(node("th", alternative));
    const cell = node("td");
    const name = node("input");
    name.name = alternative;
    name.required = true;
    name.setAttribute("aria-label", "Alternative " + alternative);
    cell.append(name);
    labels.append(cell);
  }
  table.append(head, labels);
  function scoreInput(name, label, value) {
    const input = node("input");
    input.type = "number";
    input.name = name;
    input.min = 0;
    input.max = 100;
    input.required = true;
    input.value = value ?? "";
    input.setAttribute("aria-label", label);
    const cell = node("td");
    cell.append(input);
    return cell;
  }
  for (const [key, weight] of Object.entries(weights)) {
    const criterion = key.replaceAll("_", " ");
    const row = node("tr");
    row.append(node("th", criterion), scoreInput("weight-" + key, "Weight for " + criterion, Math.round(weight * 100)));
    for (const alternative of alternatives) {
      row.append(scoreInput(alternative + "-" + key, alternative + " score for " + criterion));
    }
    table.append(row);
  }
  get("compare-fields").append(table);
}

async function loadActions() {
  const actions = await api("/actions");
  get("action-list").replaceChildren(...actions.map((action) => {
    const entry = node("details");
    const tag = action.overdue ? " · Overdue" : "";
    entry.append(node("summary", action.issue + " · " + action.progress + "%" + tag),
                 node("p", action.description), node("p", action.owner + " · " + action.due, "muted"));
    const form = node("form");
    const label = node("label", "Progress (%)");
    const value = node("input");
    value.type = "number";
    value.min = 0;
    value.max = 100;
    value.required = true;
    value.value = action.progress;
    label.append(value);
    form.append(label, node("button", "Save progress"));
    form.onsubmit = async (event) => {
      event.preventDefault();
      try {
        await api("/actions/" + action.id, json("PATCH", {progress: Number(value.value)}));
        await loadActions();
        notify("Progress saved.");
      } catch (error) {
        notify(error.message);
      }
    };
    entry.append(form);
    return entry;
  }));
  if (!actions.length) get("action-list").append(node("p", "No corrective actions yet.", "muted"));
}

async function enter() {
  const user = await api("/me");
  get("org").textContent = user.organization;
  get("signin").hidden = true;
  get("workspace").hidden = false;
  await Promise.all([refresh(), loadActions()]);
}

bindForm("login-form", async (fields, form) => {
  await api("/login", json("POST", Object.fromEntries(fields)));
  form.reset();
  await enter();
});
bindForm("upload-form", async (fields, form) => {
  const files = fields.getAll("audio");
  if (files.length > 10) throw new Error("Select up to 10 recordings per batch.");
  const jobs = [];
  const failures = [];
  for (const file of files) {
    const upload = new FormData();
    upload.set("audio", file);
    upload.set("authorized", fields.get("authorized"));
    try {
      jobs.push(await api("/calls", {method: "POST", body: upload}));
    } catch (error) {
      failures.push(file.name + ": " + error.message);
    }
  }
  if (!failures.length) form.reset();
  if (jobs.length) {
    await refresh();
    if (files.length === 1) await showCall(jobs[0].id);
  }
  const duplicateCount = jobs.filter((job) => job.duplicate).length;
  notify([
    jobs.length - duplicateCount + " queued",
    duplicateCount + " previously uploaded",
    ...failures,
  ].join(" · "));
});
bindForm("compare-form", async (fields) => {
  const criteria = Object.keys(snapshot.solution_weights);
  const scores = (prefix) => Object.fromEntries(criteria.map((key) => [key, Number(fields.get(prefix + key)) / 100]));
  const alternatives = ["A", "B", "C"].map((name) => ({description: fields.get(name), scores: scores(name + "-")}));
  const result = await api("/solutions/compare", json("POST", {alternatives, weights: scores("weight-")}));
  get("ranking").replaceChildren(...result.ranked.map((option) =>
    node("li", option.description + " · " + (option.score * 100).toFixed(1) + "%")));
});
bindForm("action-form", async (fields, form) => {
  await api("/actions", json("POST", Object.fromEntries(fields)));
  form.reset();
  await loadActions();
});
get("logout").onclick = async () => {
  try {
    await api("/logout", {method: "POST"});
    location.reload();
  } catch (error) {
    notify(error.message);
  }
};
get("days").onchange = () => refresh().catch((error) => notify(error.message));
get("search").oninput = renderCalls;
get("call-dialog").addEventListener("close", () => {
  ++callVersion;
  activeCall = undefined;
  get("call-report").replaceChildren();
});
get("theme").onclick = () => {
  const dark = document.documentElement.classList.toggle("dark");
  get("theme").setAttribute("aria-pressed", dark);
  get("theme").textContent = dark ? "Light mode" : "Dark mode";
};
get("language").onclick = () => {
  const root = document.documentElement;
  const language = root.lang === "en" ? "ar" : "en";
  root.lang = language;
  root.dir = language === "ar" ? "rtl" : "ltr";
  get("language").textContent = language === "ar" ? "English" : "العربية";
  document.querySelectorAll("[data-en]").forEach((element) => {
    element.textContent = element.dataset[language];
  });
};
function activeLink() {
  document.querySelectorAll("nav a").forEach((link) => {
    if (link.hash === (location.hash || "#overview")) link.setAttribute("aria-current", "location");
    else link.removeAttribute("aria-current");
  });
}
window.addEventListener("hashchange", activeLink);
activeLink();
setInterval(async () => {
  if (document.hidden || get("workspace").hidden) return;
  try {
    if (snapshot?.totals.pending) await refresh();
    if (activeCall && pending.has(activeCall.status)) await showCall(activeCall.id);
  } catch (error) {
    get("updated").textContent = "Refresh failed. Last successful results are shown.";
    notify(error.message);
  }
}, 3500);
enter().catch((error) => {
  if (get("workspace").hidden) get("signin").hidden = false;
  if (error.message !== "Sign in to continue.") notify(error.message);
});
