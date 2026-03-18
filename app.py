
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import List
from datetime import datetime
import sqlite3
import os

app = FastAPI()

# Static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Database setup
DATABASE = 'iot_data.db'

# Ensure the database and tables are created
if not os.path.exists(DATABASE):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE devices (
                        device_id TEXT PRIMARY KEY,
                        name TEXT NOT NULL,
                        status TEXT NOT NULL,
                        last_active TEXT NOT NULL
                    )''')
    cursor.execute('''CREATE TABLE iotdata (
                        device_id TEXT,
                        timestamp TEXT,
                        value REAL,
                        FOREIGN KEY(device_id) REFERENCES devices(device_id)
                    )''')
    cursor.execute('''CREATE TABLE alerts (
                        alert_id TEXT PRIMARY KEY,
                        device_id TEXT,
                        condition TEXT,
                        threshold REAL,
                        FOREIGN KEY(device_id) REFERENCES devices(device_id)
                    )''')
    # Seed data
    cursor.execute("INSERT INTO devices (device_id, name, status, last_active) VALUES ('device1', 'Temperature Sensor', 'active', '2023-10-01 10:00:00')")
    cursor.execute("INSERT INTO iotdata (device_id, timestamp, value) VALUES ('device1', '2023-10-01 10:00:00', 23.5)")
    cursor.execute("INSERT INTO alerts (alert_id, device_id, condition, threshold) VALUES ('alert1', 'device1', 'temperature >', 25.0)")
    conn.commit()
    conn.close()

# Data models
class Device(BaseModel):
    device_id: str
    name: str
    status: str
    last_active: datetime

class IoTData(BaseModel):
    device_id: str
    timestamp: datetime
    value: float

class Alert(BaseModel):
    alert_id: str
    device_id: str
    condition: str
    threshold: float

# API Endpoints
@app.get("/api/devices", response_model=List[Device])
def get_devices():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM devices")
    devices = cursor.fetchall()
    conn.close()
    return [Device(device_id=row[0], name=row[1], status=row[2], last_active=row[3]) for row in devices]

@app.post("/api/devices", response_model=Device)
def create_device(device: Device):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO devices (device_id, name, status, last_active) VALUES (?, ?, ?, ?)",
                       (device.device_id, device.name, device.status, device.last_active))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(status_code=400, detail="Device already exists")
    conn.close()
    return device

@app.get("/api/data", response_model=List[IoTData])
def get_device_data(device_id: str):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM iotdata WHERE device_id = ?", (device_id,))
    data = cursor.fetchall()
    conn.close()
    return [IoTData(device_id=row[0], timestamp=row[1], value=row[2]) for row in data]

@app.post("/api/alerts", response_model=Alert)
def create_alert(alert: Alert):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO alerts (alert_id, device_id, condition, threshold) VALUES (?, ?, ?, ?)",
                       (alert.alert_id, alert.device_id, alert.condition, alert.threshold))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(status_code=400, detail="Alert already exists")
    conn.close()
    return alert

@app.get("/api/analytics", response_model=List[IoTData])
def get_analytics_data(device_id: str):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM iotdata WHERE device_id = ?", (device_id,))
    data = cursor.fetchall()
    conn.close()
    return [IoTData(device_id=row[0], timestamp=row[1], value=row[2]) for row in data]

# HTML Endpoints
@app.get("/", response_class=HTMLResponse)
def read_dashboard(request):
    return templates.TemplateResponse("dashboard.html", {"request": request})

@app.get("/devices", response_class=HTMLResponse)
def read_devices(request):
    return templates.TemplateResponse("devices.html", {"request": request})

@app.get("/analytics", response_class=HTMLResponse)
def read_analytics(request):
    return templates.TemplateResponse("analytics.html", {"request": request})

@app.get("/alerts", response_class=HTMLResponse)
def read_alerts(request):
    return templates.TemplateResponse("alerts.html", {"request": request})

@app.get("/settings", response_class=HTMLResponse)
def read_settings(request):
    return templates.TemplateResponse("settings.html", {"request": request})

