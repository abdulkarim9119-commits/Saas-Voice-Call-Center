"""Copy an offline VOCALIS data directory to or from a gzip archive."""
import argparse
import sqlite3
import tarfile
import tempfile
from pathlib import Path

from .store import root


def check_database(path):
    with sqlite3.connect(path.as_uri() + "?mode=ro", uri=True) as connection:
        if connection.execute("PRAGMA quick_check").fetchone()[0] != "ok":
            raise ValueError("The SQLite database did not pass its integrity check.")


def backup(data, archive):
    if not (data / "vocalis.sqlite3").is_file():
        raise ValueError("No initialized database found.")
    if (data / "vocalis.sqlite3-wal").exists():
        raise ValueError("Stop the web and worker services before backing up.")
    check_database(data / "vocalis.sqlite3")
    with archive.open("xb") as output:
        with tarfile.open(fileobj=output, mode="w:gz") as bundle:
            bundle.add(data / "vocalis.sqlite3", arcname="vocalis.sqlite3")
            if (data / "audio").is_dir():
                bundle.add(data / "audio", arcname="audio")


def restore(data, archive):
    if any(data.iterdir()):
        raise ValueError("Restore requires an empty data directory.")
    with tempfile.TemporaryDirectory(dir=data) as temporary:
        staging = Path(temporary)
        with tarfile.open(archive, "r:gz") as bundle:
            for entry in bundle.getmembers():
                parts = Path(entry.name).parts
                if not (entry.isdir() or entry.isfile()) or not (
                    parts == ("vocalis.sqlite3",) or parts and parts[0] == "audio"
                ) or ".." in parts:
                    raise ValueError("Unexpected archive entry.")
            bundle.extractall(staging, filter="data")
        database = staging / "vocalis.sqlite3"
        if not database.is_file():
            raise ValueError("Archive does not contain a database.")
        check_database(database)
        for item in staging.iterdir():
            item.rename(data / item.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("operation", choices=("backup", "restore"))
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    operation = backup if args.operation == "backup" else restore
    operation(root(), args.archive.resolve())
