# create_tables.py
import pyodbc

# Connection settings – UPDATE THESE!
SERVER = '51.250.16.130'  # or your server name
DATABASE = 'booking'
USERNAME = 'sa'
PASSWORD = 'Toor123!'

# Use SQL Server Authentication (or Windows auth if preferred)
conn_str = (
    f'DRIVER={{ODBC Driver 17 for SQL Server}};'
    f'SERVER={SERVER};'
    f'DATABASE={DATABASE};'
    f'UID={USERNAME};'
    f'PWD={PASSWORD}'
)

def create_tables():
    conn = pyodbc.connect(conn_str)
    cursor = conn.cursor()

    # Drop tables if they exist (optional, for clean setup)
    cursor.execute("IF OBJECT_ID('Bookings', 'U') IS NOT NULL DROP TABLE Bookings")
    cursor.execute("IF OBJECT_ID('Rooms', 'U') IS NOT NULL DROP TABLE Rooms")
    cursor.execute("IF OBJECT_ID('Users', 'U') IS NOT NULL DROP TABLE Users")
    cursor.execute("IF OBJECT_ID('Maps', 'U') IS NOT NULL DROP TABLE Maps")

    # Create tables
    cursor.execute("""
    CREATE TABLE Users (
        id INT IDENTITY(1,1) PRIMARY KEY,
        username NVARCHAR(50) NOT NULL UNIQUE,
        profile_picture NVARCHAR(255) NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE Maps (
        id INT IDENTITY(1,1) PRIMARY KEY,
        image_path NVARCHAR(255) NOT NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE Rooms (
        id INT IDENTITY(1,1) PRIMARY KEY,
        name NVARCHAR(100) NOT NULL,
        latitude DECIMAL(9,6) NOT NULL,
        longitude DECIMAL(9,6) NOT NULL,
        map_id INT NOT NULL,
        CONSTRAINT FK_Rooms_Maps FOREIGN KEY (map_id) REFERENCES Maps(id)
    )
    """)

    cursor.execute("""
    CREATE TABLE Bookings (
        id INT IDENTITY(1,1) PRIMARY KEY,
        user_id INT NOT NULL,
        room_id INT NOT NULL,
        start_time DATETIME2 NOT NULL,
        end_time DATETIME2 NOT NULL,
        CONSTRAINT FK_Bookings_Users FOREIGN KEY (user_id) REFERENCES Users(id),
        CONSTRAINT FK_Bookings_Rooms FOREIGN KEY (room_id) REFERENCES Rooms(id),
        CONSTRAINT CHK_Booking_Time CHECK (end_time > start_time)
    )
    """)

    # Create indexes
    cursor.execute("CREATE INDEX IX_Bookings_Room_Time ON Bookings (room_id, start_time, end_time)")
    cursor.execute("CREATE INDEX IX_Bookings_User ON Bookings (user_id)")

    conn.commit()
    cursor.close()
    conn.close()
    print("✅ Tables created successfully!")

if __name__ == "__main__":
    create_tables()
