import datetime
import sqlite3
from collections import defaultdict
from typing import Dict, Any, List


class DatabaseDriver:
    conn = sqlite3.connect("tracker.db")

    def __init__(self):
        # Create network event table
        self.conn.execute("""CREATE TABLE IF NOT EXISTS network_event (
                     id INTEGER PRIMARY KEY,
                     datetime INTEGER NOT NULL,
                     type_id INTEGER NOT NULL,
                     message TEXT NOT NULL);""")

        # Create top-up table
        self.conn.execute("""CREATE TABLE IF NOT EXISTS topup (
                     id INTEGER PRIMARY KEY,
                     datetime INTEGER NOT NULL,
                     amount REAL NOT NULL,
                     hours INTEGER NOT NULL);""")


    def create_or_ignore_network_event(self, rid: int, dt: str, eid: int, msg: str) -> Dict[str, str]:
        """
        Accepts network fields and writes network event to database if there's no such record with matching id.

        :param rid:
        :param dt:
        :param eid:
        :param msg:
        :return:
        """
        try:
            self.conn.execute("""
                         INSERT INTO network_event (id, datetime, type_id, message)
                         VALUES (?, ?, ?, ?)
                         """, (rid, dt, eid, msg,))
            self.conn.commit()

            return {"status": "OK", "message": "Record created successfully"}
        except sqlite3.IntegrityError:
            return {"status": "ERROR", "message": "Record already exists!"}


    def fetch_all_network_events(self) -> List[Dict[str, Any]]:
        self.conn.execute("SELECT * FROM network_event ORDER BY datetime")

    def create_topup(self, dt, cost: float):
        total_time = int(cost * 36)

        self.conn.execute("""INSERT INTO topup (datetime, amount, hours)
                        VALUES (?, ?, ?)""", (dt.isoformat(), cost, total_time,))
        self.conn.commit()


    def calculate_network_time_by_every_month(self) -> Dict[str, float]:
        print("Calculating network time by every month...")
        events = self.conn.execute(
            "SELECT datetime, type_id FROM network_event ORDER BY datetime"
        ).fetchall()

        monthly = defaultdict(float)
        last_connect = None

        for dt_str, type_id in events:
            dt = datetime.datetime.strptime(dt_str, "%Y-%m-%d %H:%M:%S")
            if type_id == 10000:
                last_connect = dt
            elif type_id == 10001 and last_connect:
                hours = (dt - last_connect).total_seconds() / 3600
                month = last_connect.strftime("%Y-%m")
                monthly[month] += hours
                last_connect = None

        return {k: round(v, 2) for k, v in monthly.items()}


    def calculate_network_time_since(self, since: str) -> float:
        """
        Calculate total connected hours from all sessions after a given datetime.
        since: ISO format string, e.g. '2025-12-01 00:00:00'
        """
        events = self.conn.execute(
            "SELECT datetime, type_id FROM network_event WHERE datetime >= ? ORDER BY datetime",
            (since,)
        ).fetchall()

        total = 0.0
        last_connect = None

        for dt_str, type_id in events:
            dt = datetime.datetime.strptime(dt_str, "%Y-%m-%d %H:%M:%S")
            if type_id == 10000:
                last_connect = dt
            elif type_id == 10001 and last_connect:
                total += (dt - last_connect).total_seconds() / 3600
                last_connect = None

        # if still connected right now, count up to present
        if last_connect:
            total += (datetime.datetime.now() - last_connect).total_seconds() / 3600

        return round(total, 2)


    def get_last_record_id(self) -> int:
        last_record_id = self.conn.execute("SELECT MAX(id) FROM network_event").fetchone()[0]
        return last_record_id or 0