# insert_sample_data.py
import pyodbc
from datetime import datetime, timedelta

# Same connection settings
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

def insert_data():
    conn = pyodbc.connect(conn_str)
    cursor = conn.cursor()

    # Insert Maps
    cursor.execute("INSERT INTO Maps (image_path) VALUES (?)", "/maps/floor1.png")
    cursor.execute("INSERT INTO Maps (image_path) VALUES (?)", "/maps/floor2.png")
    cursor.execute("SELECT id FROM Maps WHERE image_path = ?", "/maps/floor1.png")
    map1_id = cursor.fetchone()[0]
    cursor.execute("SELECT id FROM Maps WHERE image_path = ?", "/maps/floor2.png")
    map2_id = cursor.fetchone()[0]

    # Insert Users
    cursor.execute("INSERT INTO Users (username, profile_picture) VALUES (?, ?)", "alice", "/profiles/alice.jpg")
    cursor.execute("INSERT INTO Users (username, profile_picture) VALUES (?, ?)", "bob", "/profiles/bob.jpg")
    cursor.execute("SELECT id FROM Users WHERE username = ?", "alice")
    alice_id = cursor.fetchone()[0]
    cursor.execute("SELECT id FROM Users WHERE username = ?", "bob")
    bob_id = cursor.fetchone()[0]

    # Insert Rooms
    cursor.execute("""
        INSERT INTO Rooms (name, latitude, longitude, map_id)
        VALUES (?, ?, ?, ?)
    """, "Conference Room A", 40.7128, -74.0060, map1_id)

    cursor.execute("""
        INSERT INTO Rooms (name, latitude, longitude, map_id)
        VALUES (?, ?, ?, ?)
    """, "Meeting Pod B", 40.7130, -74.0062, map2_id)

    cursor.execute("SELECT id FROM Rooms WHERE name = ?", "Conference Room A")
    room_a_id = cursor.fetchone()[0]
    cursor.execute("SELECT id FROM Rooms WHERE name = ?", "Meeting Pod B")
    room_b_id = cursor.fetchone()[0]

    # Insert Bookings (next week, 2-hour slots)
    now = datetime.now()
    start1 = now + timedelta(days=7)
    end1 = start1 + timedelta(hours=2)
    start2 = now + timedelta(days=7, hours=3)
    end2 = start2 + timedelta(hours=1)

    cursor.execute("""
        INSERT INTO Bookings (user_id, room_id, start_time, end_time)
        VALUES (?, ?, ?, ?)
    """, alice_id, room_a_id, start1, end1)

    cursor.execute("""
        INSERT INTO Bookings (user_id, room_id, start_time, end_time)
        VALUES (?, ?, ?, ?)
    """, bob_id, room_b_id, start2, end2)

    conn.commit()
    cursor.close()
    conn.close()
    print("✅ Sample data inserted!")

if __name__ == "__main__":
    insert_data()