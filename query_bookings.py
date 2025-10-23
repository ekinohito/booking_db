# query_bookings.py
import pyodbc
from datetime import datetime, timedelta

SERVER = '51.250.16.130'  # or your server name
DATABASE = 'booking'
USERNAME = 'sa'
PASSWORD = 'Toor123!'

conn_str = (
    f'DRIVER={{ODBC Driver 17 for SQL Server}};'
    f'SERVER={SERVER};'
    f'DATABASE={DATABASE};'
    f'UID={USERNAME};'
    f'PWD={PASSWORD}'
)

def run_queries():
    conn = pyodbc.connect(conn_str)
    cursor = conn.cursor()

    print("🔍 Query 1: All bookings with user and room info")
    cursor.execute("""
        SELECT 
            b.id AS booking_id,
            u.username,
            r.name AS room_name,
            b.start_time,
            b.end_time
        FROM Bookings b
        JOIN Users u ON b.user_id = u.id
        JOIN Rooms r ON b.room_id = r.id
        ORDER BY b.start_time
    """)
    rows = cursor.fetchall()
    for row in rows:
        print(f"Booking {row.booking_id}: {row.username} booked '{row.room_name}' from {row.start_time} to {row.end_time}")

    print("\n🔍 Query 2: Upcoming bookings (next 30 days)")
    future_date = datetime.now().replace(microsecond=0) + timedelta(days=30)
    cursor.execute("""
        SELECT r.name, b.start_time, u.username
        FROM Bookings b
        JOIN Rooms r ON b.room_id = r.id
        JOIN Users u ON b.user_id = u.id
        WHERE b.start_time >= ? AND b.start_time <= ?
        ORDER BY b.start_time
    """, datetime.now(), future_date)
    upcoming = cursor.fetchall()
    if upcoming:
        for r in upcoming:
            print(f" → {r.name} booked by {r.username} at {r.start_time}")
    else:
        print(" → No upcoming bookings.")

    print("\n🔍 Query 3: Check room availability (e.g., Conference Room A next week)")
    cursor.execute("SELECT id FROM Rooms WHERE name = ?", "Conference Room A")
    room_id = cursor.fetchone()
    if room_id:
        room_id = room_id[0]
        next_week_start = datetime.now().replace(hour=9, minute=0, second=0, microsecond=0) + timedelta(days=7)
        next_week_end = next_week_start + timedelta(hours=8)  # 9am–5pm

        cursor.execute("""
            SELECT start_time, end_time
            FROM Bookings
            WHERE room_id = ? AND NOT (end_time <= ? OR start_time >= ?)
        """, room_id, next_week_start, next_week_end)

        conflicts = cursor.fetchall()
        if conflicts:
            print(f" ❌ Conference Room A is NOT available on {next_week_start.date()}")
            for c in conflicts:
                print(f"   Busy: {c.start_time} – {c.end_time}")
        else:
            print(f" ✅ Conference Room A is available on {next_week_start.date()}")

    cursor.close()
    conn.close()

if __name__ == "__main__":
    run_queries()