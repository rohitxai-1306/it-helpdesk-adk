"""Create the tickets table and fill it with fictional training data.

Run from the project root:  python -m scripts.ticket_data
"""

import sqlite3

from contextlib import closing

from helpdesk.settings import DATABASE_URL


# sqlite+aiosqlite:///desk.db  ->  desk.db
DATABASE_FILE = DATABASE_URL.split(":///", 1)[1]


# Ticket ID, employee, issue, priority, status.
TICKET_DATA = [
    ("T100", "Rohit", "VPN connection issue", "High", "Open"),
    ("T101", "Rohit", "Outlook synchronization", "Medium", "In Progress"),
    ("T102", "Rohit", "Laptop performance", "Low", "Resolved"),
    ("T200", "Maya", "Printer offline", "Medium", "Open"),
    ("T201", "Maya", "Software installation", "Low", "Pending"),
]


CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS tickets (
    ticket_id TEXT PRIMARY KEY,
    employee  TEXT NOT NULL,
    issue     TEXT NOT NULL,
    priority  TEXT NOT NULL,
    status    TEXT NOT NULL
)
"""


def main():

    with closing(sqlite3.connect(DATABASE_FILE)) as db:

        # "with db" saves the changes, or undoes them if something fails.
        with db:
            db.execute(CREATE_TABLE)

            # Existing tickets are left as they are, so it is safe to run again.
            db.executemany(
                "INSERT OR IGNORE INTO tickets VALUES (?, ?, ?, ?, ?)",
                TICKET_DATA,
            )

        print(f"Tickets in {DATABASE_FILE}:")

        for row in db.execute("SELECT * FROM tickets ORDER BY ticket_id"):
            print(" | ".join(row))


if __name__ == "__main__":
    main()
