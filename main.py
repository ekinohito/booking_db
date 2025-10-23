# main.py
import os
from datetime import datetime
from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import pyodbc

# --- Database Config ---
SERVER = '51.250.16.130'  # or your server name
DATABASE = 'booking'
USERNAME = 'sa'
PASSWORD = 'Toor123!'

def get_db_connection():
    conn_str = (
        f"DRIVER={{ODBC Driver 17 for SQL Server}};"
        f"SERVER={SERVER};"
        f"DATABASE={DATABASE};"
        f"UID={USERNAME};"
        f"PWD={PASSWORD}"
    )
    return pyodbc.connect(conn_str)

# --- FastAPI Setup ---
app = FastAPI()

# Optional: serve static files (e.g., CSS, images)
app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")

# --- Helper Functions ---
def fetch_all(query, params=()):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return rows

def execute_query(query, params=()):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(query, params)
    conn.commit()
    conn.close()

# --- Routes ---

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    users = fetch_all("SELECT id, username FROM Users ORDER BY username")
    rooms = fetch_all("SELECT id, name FROM Rooms ORDER BY name")
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"users": users, "rooms": rooms}
    )

@app.post("/book")
async def book_room(
    request: Request,
    user_id: int = Form(...),
    room_id: int = Form(...),
    start_time: str = Form(...),
    end_time: str = Form(...)
):
    try:
        start = datetime.fromisoformat(start_time)
        end = datetime.fromisoformat(end_time)
        if end <= start:
            raise ValueError("End time must be after start time")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid datetime: {e}")

    # Check for conflicts
    conflicts = fetch_all("""
        SELECT 1 FROM Bookings 
        WHERE room_id = ? AND NOT (end_time <= ? OR start_time >= ?)
    """, (room_id, start, end))

    if conflicts:
        raise HTTPException(status_code=400, detail="Room is already booked in this time slot!")

    execute_query("""
        INSERT INTO Bookings (user_id, room_id, start_time, end_time)
        VALUES (?, ?, ?, ?)
    """, (user_id, room_id, start, end))

    return RedirectResponse(url="/bookings", status_code=303)

@app.get("/create_user", response_class=HTMLResponse)
async def create_user_form(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="create_user.html",
        context={}
    )

@app.post("/create_user")
async def create_user(request: Request, username: str = Form(...), profile_picture: str = Form("")):
    execute_query("INSERT INTO Users (username, profile_picture) VALUES (?, ?)", (username, profile_picture or None))
    return RedirectResponse(url="/", status_code=303)

@app.get("/create_room", response_class=HTMLResponse)
async def create_room_form(request: Request):
    maps = fetch_all("SELECT id, image_path FROM Maps")
    return templates.TemplateResponse(
        request=request,
        name="create_room.html",
        context={"maps": maps}
    )

@app.post("/create_room")
async def create_room(
    request: Request,
    name: str = Form(...),
    latitude: float = Form(...),
    longitude: float = Form(...),
    map_id: int = Form(...)
):
    execute_query("""
        INSERT INTO Rooms (name, latitude, longitude, map_id)
        VALUES (?, ?, ?, ?)
    """, (name, latitude, longitude, map_id))
    return RedirectResponse(url="/", status_code=303)

@app.get("/bookings", response_class=HTMLResponse)
async def view_bookings(request: Request):
    bookings = fetch_all("""
        SELECT b.id, u.username, r.name, b.start_time, b.end_time
        FROM Bookings b
        JOIN Users u ON b.user_id = u.id
        JOIN Rooms r ON b.room_id = r.id
        ORDER BY b.start_time DESC
    """)
    return templates.TemplateResponse(
        request=request,
        name="bookings.html",
        context={"bookings": bookings}
    )