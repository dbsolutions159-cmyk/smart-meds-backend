from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uuid
import threading
import time
import math
import requests

from ai import generate_ai_response
from utils import detect_medicine

app = FastAPI()

# =========================
# ✅ CORS
# =========================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =========================
# 🧠 IN-MEMORY DB
# =========================
orders = []
users = []
pharmacies = []

# =========================
# MODELS
# =========================

class Order(BaseModel):
    medicine: str
    address: str
    phone: str
    email: str
    lat: float = None
    lng: float = None

class AIRequest(BaseModel):
    query: str

class User(BaseModel):
    email: str
    name: str

class Pharmacy(BaseModel):
    email: str
    name: str
    address: str
    phone: str
    lat: float = None
    lng: float = None

class LocationUpdate(BaseModel):
    order_id: str
    lat: float
    lng: float

# =========================
# HOME
# =========================

@app.get("/")
def home():
    return {"message": "SmartMeds PRO MAX 🚀 (REAL MAP ENABLED)"}

# =========================
# USER LOGIN
# =========================

@app.post("/login")
def login(user: User):
    existing = next((u for u in users if u["email"] == user.email), None)

    if not existing:
        new_user = {
            "id": str(uuid.uuid4())[:6],
            **user.dict()
        }
        users.append(new_user)
        return new_user

    return existing

# =========================
# PHARMACY LOGIN
# =========================

@app.post("/pharmacy/login")
def pharmacy_login(pharmacy: Pharmacy):
    existing = next((p for p in pharmacies if p["email"] == pharmacy.email), None)

    if not existing:
        new_pharmacy = {
            "id": str(uuid.uuid4())[:6],
            **pharmacy.dict(),
            "status": "Active"
        }
        pharmacies.append(new_pharmacy)
        return new_pharmacy

    return existing

# =========================
# 📍 DISTANCE CALCULATION
# =========================

def calculate_distance(lat1, lng1, lat2, lng2):
    if not all([lat1, lng1, lat2, lng2]):
        return 999999
    return math.sqrt((lat1 - lat2)**2 + (lng1 - lng2)**2)

# =========================
# 🏪 SMART PHARMACY ASSIGN
# =========================

def assign_pharmacy(order):
    if len(pharmacies) == 0:
        return None

    valid = [p for p in pharmacies if p.get("lat") and p.get("lng")]

    if not valid:
        return pharmacies[0]["email"]

    best = min(
        valid,
        key=lambda p: calculate_distance(
            order.get("lat"),
            order.get("lng"),
            p.get("lat"),
            p.get("lng")
        )
    )

    return best["email"]

# =========================
# 🚚 DELIVERY FLOW
# =========================

def simulate_delivery(order):
    try:
        time.sleep(3)
        order["status"] = "Accepted"

        time.sleep(3)
        order["status"] = "Packed"

        time.sleep(3)
        order["status"] = "Out for Delivery"

        time.sleep(5)
        order["status"] = "Delivered"

    except Exception as e:
        print("Delivery error:", e)

# =========================
# 📦 CREATE ORDER
# =========================

@app.post("/order")
def create_order(order: Order):

    assigned = assign_pharmacy(order.dict())

    new_order = {
        "id": str(uuid.uuid4())[:6],
        **order.dict(),
        "status": "Pending",
        "pharmacy": assigned,
        "delivery_lat": None,
        "delivery_lng": None
    }

    if assigned:
        new_order["status"] = "Assigned"

    orders.append(new_order)

    threading.Thread(
        target=simulate_delivery,
        args=(new_order,),
        daemon=True
    ).start()

    return new_order

# =========================
# 📦 TRACK ORDER
# =========================

@app.get("/order/{order_id}")
def get_order(order_id: str):
    for o in orders:
        if o["id"] == order_id:
            return o
    return {"error": "Order not found"}

# =========================
# 📍 DELIVERY LOCATION
# =========================

@app.post("/delivery/location")
def update_location(data: LocationUpdate):
    for o in orders:
        if o["id"] == data.order_id:
            o["delivery_lat"] = data.lat
            o["delivery_lng"] = data.lng
            return {"status": "Location updated"}
    return {"error": "Order not found"}

@app.get("/delivery/location/{order_id}")
def get_location(order_id: str):
    for o in orders:
        if o["id"] == order_id:
            return {
                "lat": o.get("delivery_lat"),
                "lng": o.get("delivery_lng"),
                "status": o["status"]
            }
    return {"error": "Order not found"}

# =========================
# 📦 GET ORDERS
# =========================

@app.get("/orders")
def get_orders():
    return orders

# =========================
# 🏪 PHARMACY ORDERS
# =========================

@app.get("/pharmacy/orders")
def pharmacy_orders(email: str = None):
    if email:
        return [o for o in orders if o["pharmacy"] == email]
    return orders

# =========================
# 🔄 UPDATE ORDER STATUS
# =========================

@app.post("/order/update-status/{order_id}")
def update_status(order_id: str, status: str):
    for o in orders:
        if o["id"] == order_id:
            o["status"] = status
            return o
    return {"error": "Order not found"}

# =========================
# ❌ REJECT ORDER
# =========================

@app.post("/order/reject/{order_id}")
def reject_order(order_id: str):
    for o in orders:
        if o["id"] == order_id:
            o["status"] = "Rejected"
            return o
    return {"error": "Order not found"}

# =========================
# 🗺️ REAL HOSPITAL API (🔥 NEW)
# =========================

@app.get("/real-hospitals")
def real_hospitals(lat: float, lng: float):

    try:
        query = f"""
        [out:json];
        node
          [amenity=hospital]
          (around:5000,{lat},{lng});
        out;
        """

        url = "https://overpass-api.de/api/interpreter"

        response = requests.get(url, params={"data": query}, timeout=10)
        data = response.json()

        hospitals = []

        for el in data.get("elements", []):
            hospitals.append({
                "name": el.get("tags", {}).get("name", "Hospital"),
                "lat": el.get("lat"),
                "lng": el.get("lon")
            })

        return hospitals[:15]

    except:
        return []

# =========================
# 🤖 AI CHAT
# =========================

@app.post("/ai")
def ai_chat(data: AIRequest):
    try:
        reply = generate_ai_response(data.query)
        if not reply:
            raise Exception()
    except:
        reply = "Rest karein, paani piyen. Doctor consult karein."

    medicine = detect_medicine(reply)

    return {
        "reply": reply,
        "medicine": medicine,
        "show_order_button": True if medicine else False
    }