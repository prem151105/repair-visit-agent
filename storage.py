import os
from pathlib import Path

import psycopg
from pymongo import MongoClient
from agent import TECHS


def save(rows):
    # One simulation per day in a dedicated demo database.
    with psycopg.connect(os.environ["DATABASE_URL"]) as db:
        db.execute(Path("schema.sql").read_text())
        day = db.execute("SELECT CURRENT_DATE + 1").fetchone()[0]
        db.execute("SELECT pg_advisory_xact_lock(4201)")
        db.execute("DELETE FROM schedule WHERE day=%s", (day,))
        for tech in TECHS:
            db.execute("INSERT INTO technicians VALUES (%s) ON CONFLICT DO NOTHING", (tech,))
        for r in rows:
            i = r["customer"]
            db.execute("""INSERT INTO customers VALUES (%s,%s,%s) ON CONFLICT(id)
                DO UPDATE SET do_not_call=customers.do_not_call OR excluded.do_not_call""",
                       (i, f"Home {i:02}", r["status"] == "opt_out"))
            db.execute("""INSERT INTO visits VALUES (%s,%s,%s,%s) ON CONFLICT(day,customer)
                DO UPDATE SET status=excluded.status, original_hour=excluded.original_hour""",
                       (day, i, int(r["original"] or 0) or None, r["status"]))
            if not r["original"]:
                db.execute("INSERT INTO waiting_list VALUES (%s,%s,%s) ON CONFLICT DO NOTHING",
                           (day, i, i-10))
            db.execute("INSERT INTO responses(day,customer,pressed,outcome) VALUES (%s,%s,%s,%s)",
                       (day, i, r["key"], r["status"]))
            if "assignment" in r:
                hour, tech = r["assignment"].split(":")
                db.execute("INSERT INTO schedule VALUES (%s,%s,%s,%s)", (day, tech, int(hour), i))
        print(db.execute(Path("schedule.sql").read_text()).fetchall())
    with MongoClient(os.environ["MONGO_URL"], serverSelectionTimeoutMS=5000) as client:
        calls = client.repair.calls
        calls.insert_many([dict(r, day=str(day)) for r in rows])
        print(calls.find_one({"day": str(day), "customer": 1}, {"_id": 0}))
        print("Human queue", calls.distinct("customer", {"human": True, "day": str(day)}))
