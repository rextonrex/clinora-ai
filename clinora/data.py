"""Deterministic synthetic encounter generation and atomic CSV-to-SQLite loading."""
import csv
import random
import sqlite3
import tempfile
import os
from datetime import date, timedelta
from pathlib import Path
from .config import Settings

DIAGNOSES = ("Cardiology", "Respiratory", "Diabetes", "Orthopedics", "Neurology", "General Medicine")
INSURANCES = ("Medicare", "Medicaid", "Private", "Self-pay")
FACILITIES = ("North Campus", "Central Campus", "West Campus")
AGE_GROUPS = ("18–39", "40–59", "60–74", "75+")
RISK_BANDS = ("Low", "Moderate", "High")
FIELDS = ("encounter_id", "discharge_date", "diagnosis", "insurance", "facility",
          "age_group", "risk_score", "risk_band", "length_of_stay", "readmitted_30d")

def generate_csv(path: Path, count: int = 2400, seed: int = 2025) -> None:
    rng = random.Random(seed)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(FIELDS)
        for i in range(count):
            diagnosis = rng.choices(DIAGNOSES, weights=[22, 18, 16, 14, 10, 20])[0]
            insurance = rng.choices(INSURANCES, weights=[35, 20, 37, 8])[0]
            facility = rng.choices(FACILITIES, weights=[38, 42, 20])[0]
            age = rng.choices(AGE_GROUPS, weights=[18, 29, 30, 23])[0]
            score = min(0.98, max(0.02, rng.betavariate(2.2, 3.4)
                                    + (0.12 if age == "75+" else 0)
                                    + (0.08 if diagnosis in {"Cardiology", "Respiratory"} else 0)))
            score = round(score, 3)
            band = "High" if score >= 0.65 else "Moderate" if score >= 0.35 else "Low"
            los = max(1, min(24, round(rng.gauss(2.5 + 6 * score, 2.2))))
            # Simulation, not a validated clinical model.
            probability = min(0.65, 0.035 + score * 0.37 + (0.035 if diagnosis == "Respiratory" else 0))
            writer.writerow((f"SYN-{i+1:05}", (date(2025,1,1)+timedelta(days=rng.randrange(365))).isoformat(),
                             diagnosis, insurance, facility, age, score, band, los,
                             int(rng.random() < probability)))

def load_database(csv_path: Path, db_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=db_path.parent, suffix=".sqlite")
    os.close(fd)
    try:
        with sqlite3.connect(tmp) as db:
            db.executescript("""
            CREATE TABLE encounters (
                encounter_id TEXT PRIMARY KEY,
                discharge_date TEXT NOT NULL,
                diagnosis TEXT NOT NULL,
                insurance TEXT NOT NULL,
                facility TEXT NOT NULL,
                age_group TEXT NOT NULL,
                risk_score REAL NOT NULL CHECK(risk_score BETWEEN 0 AND 1),
                risk_band TEXT NOT NULL CHECK(risk_band IN ('Low', 'Moderate', 'High')),
                length_of_stay INTEGER NOT NULL CHECK(length_of_stay > 0),
                readmitted_30d INTEGER NOT NULL CHECK(readmitted_30d IN (0,1))
            );
            CREATE INDEX idx_diagnosis ON encounters(diagnosis);
            CREATE INDEX idx_discharge ON encounters(discharge_date);
            CREATE INDEX idx_risk ON encounters(risk_band);
            """)
            with csv_path.open(newline="", encoding="utf-8") as stream:
                reader = csv.DictReader(stream)
                if tuple(reader.fieldnames or []) != FIELDS:
                    raise ValueError("Unexpected encounter CSV schema.")
                db.executemany("INSERT INTO encounters VALUES (?,?,?,?,?,?,?,?,?,?)",
                    ([row[key] for key in FIELDS] for row in reader))
            db.commit()
        os.replace(tmp, db_path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

def ensure_data(settings: Settings) -> None:
    if not settings.csv_path.exists():
        generate_csv(settings.csv_path)
    if not settings.database.exists() or settings.database.stat().st_mtime < settings.csv_path.stat().st_mtime:
        load_database(settings.csv_path, settings.database)

if __name__ == "__main__":
    settings = Settings.from_env()
    generate_csv(settings.csv_path)
    load_database(settings.csv_path, settings.database)
    print(f"Generated {settings.csv_path.name} and {settings.database.name}")
