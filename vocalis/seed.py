"""Generate a standalone synthetic dataset for an existing organization."""
import argparse
import hashlib
import json
import random
from datetime import datetime, timedelta, timezone

from .analysis import analyze
from .store import db, initialize

SCENARIOS = (
    "I am upset about my refund", "My refund has been delayed",
    "I was charged twice for the payment", "Thank you for correcting my payment",
    "My delivery is late", "The package has not arrived",
    "The app gives an error", "The app is broken",
    "I need to cancel my account", "Thank you for helping with my account",
    "أريد استرداد المبلغ", "عندي خطأ في التطبيق", "لم يتم توصيل الطلب",
)


def seed(name):
    initialize()
    rng = random.Random(14)
    now = datetime.now(timezone.utc).replace(hour=20, minute=0, second=0, microsecond=0)
    with db() as connection:
        org = connection.execute("SELECT id FROM organizations WHERE name=?", (name,)).fetchone()
        if org is None:
            raise ValueError("Provision the organization with vocalis.admin first.")
        for index in range(1000):
            key = hashlib.sha256(f"synthetic-v1:{org['id']}:{index}".encode()).hexdigest()
            text = rng.choice(SCENARIOS)
            duration = rng.randint(26, 790)
            created = (now - timedelta(days=rng.randrange(183), minutes=rng.randrange(720))).strftime("%Y-%m-%d %H:%M:%S")
            report = analyze([{"start": 0, "end": 4, "text": text, "speaker": None}])
            report["language"] = "ar" if not text.isascii() else "en"
            report["method"] = "Synthetic text fixture analyzed by deterministic transcript rules"
            connection.execute(
                """INSERT OR IGNORE INTO calls(id,org,label,digest,created,status,report,duration,synthetic)
                   VALUES (?,?,?,?,?,'Human Review Required',?,?,1)""",
                (key, org["id"], f"Synthetic call {index + 1:04d}", key, created, json.dumps(report), duration),
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("organization")
    seed(parser.parse_args().organization)
