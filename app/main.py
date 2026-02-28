from fastapi import FastAPI, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
import requests
import os

from .database import Base, engine, SessionLocal
from .models import VisaQuery

from dotenv import load_dotenv
load_dotenv()

# Create tables if they dont exist
Base.metadata.create_all(bind=engine)

app = FastAPI()

# Load API key
RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY")
RAPIDAPI_HOST = "visa-requirement.p.rapidapi.com"
BASE_URL = "https://visa-requirement.p.rapidapi.com/v2"

# DB Dependence
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Pydantic models
class VisaRequest(BaseModel):
    passport_country: str
    destination_country: str


# ENDPOINT: visa-check
@app.post("/api/visa-check")
def visa_check(payload: VisaRequest, db: Session = Depends(get_db)):
    url = f"{BASE_URL}/visa/check"

    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
        "x-rapidapi-host": RAPIDAPI_HOST,
        "x-rapidapi-key": RAPIDAPI_KEY
    }

    data = {
        "passport": payload.passport_country,
        "destination": payload.destination_country
    }

    response = requests.post(url, data=data, headers=headers)
    api_response = response.json()

    # Save in DB
    query = VisaQuery(
        passport_country=payload.passport_country,
        destination_country=payload.destination_country,
        purpose="tourism",
        result_status=api_response.get("status", "unknown")
    )
    db.add(query)
    db.commit()

    return api_response


# ENDPOINT: passports
@app.get("/api/passports")
def get_passports():
    url = f"{BASE_URL}/passports"

    headers = {
        "x-rapidapi-host": RAPIDAPI_HOST,
        "x-rapidapi-key": RAPIDAPI_KEY
    }

    response = requests.get(url, headers=headers)
    return response.json()


# ENDPOINT: destinations
@app.get("/api/destinations")
def get_destinations():
    url = f"{BASE_URL}/destinations"

    headers = {
        "x-rapidapi-host": RAPIDAPI_HOST,
        "x-rapidapi-key": RAPIDAPI_KEY
    }

    response = requests.get(url, headers=headers)
    return response.json()


# ENDPOINT: visa map (all countries according to passport)
@app.post("/api/visa-map")
def visa_map(passport: str):
    url = f"{BASE_URL}/visa/map"

    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
        "x-rapidapi-host": RAPIDAPI_HOST,
        "x-rapidapi-key": RAPIDAPI_KEY
    }

    data = {"passport": passport}

    response = requests.post(url, data=data, headers=headers)
    return response.json()


# ENDPOINT: custom passport rank
@app.post("/api/passport-rank")
def passport_rank():
    url = f"{BASE_URL}/passport/rank/custom"

    headers = {
        "Content-Type": "application/json",
        "x-rapidapi-host": RAPIDAPI_HOST,
        "x-rapidapi-key": RAPIDAPI_KEY
    }

    payload = {
        "weights": {
            "Visa-free": 2,
            "Visa on arrival": 1,
            "Visa required": 0,
            "eVisa": 1,
            "eTA": 1,
            "Tourist card": 0,
            "Freedom of movement": 3,
            "Not admitted": -1
        }
    }

    response = requests.post(url, json=payload, headers=headers)
    return response.json()
