"""Two local service stores. Replay a delivery after a lost acknowledgement."""
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory


def demo(directory):
    with closing(sqlite3.connect(directory / "orders.db")) as orders, \
         closing(sqlite3.connect(directory / "receipts.db")) as receipts:
        orders.executescript("""
            CREATE TABLE orders (id INTEGER PRIMARY KEY);
            CREATE TABLE outbox (event_id TEXT PRIMARY KEY, order_id INTEGER);
        """)
        receipts.execute("CREATE TABLE receipts (event_id TEXT PRIMARY KEY, order_id INTEGER)")
        # One local transaction commits both the order and the event to publish.
        with orders:
            orders.execute("INSERT INTO orders VALUES (27)")
            orders.execute("INSERT INTO outbox VALUES ('order-created-27', 27)")

        for attempt in (1, 2):
            event = orders.execute("SELECT event_id, order_id FROM outbox").fetchone()
            with receipts:
                # The unique event ID guards the business effect of a replay.
                result = receipts.execute("INSERT OR IGNORE INTO receipts VALUES (?, ?)", event)
                print(f"delivery {attempt}: {result.rowcount} receipt(s) created")
            if attempt == 2:
                # On attempt 1, simulate losing the ACK after the receiver committed.
                with orders:
                    orders.execute("DELETE FROM outbox WHERE event_id = ?", (event[0],))


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        demo(Path(directory))
