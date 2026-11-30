
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from pathlib import Path

from db import get_connection


# Initialize application
app = FastAPI(
    title="Home Improvement Ping Post",
    description="Home Improvement Lead Generation and Distribution System",
    version="3.0"
)


# Lead information structure
class Lead(BaseModel):
    first_name: str
    last_name: str
    phone: str
    email: str
    zip_code: str
    project_type: str
    homeowner: str
    timeline: str
    consent: bool


# Buyer information structure
class Buyer(BaseModel):
    buyer_name: str
    zip_codes: list[str]
    project_types: list[str]
    bid_amount: float = Field(gt=0)


# Homepage
@app.get("/", response_class=HTMLResponse)
def home():
    file_path = Path(__file__).parent / "templates" / "index.html"

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Landing page not found."
        )

    return file_path.read_text(encoding="utf-8")


# Submit and permanently save a lead
@app.post("/leads")
def create_lead(lead: Lead):

    if not lead.consent:
        raise HTTPException(
            status_code=400,
            detail="Consent is required."
        )

    connection = get_connection()

    try:
        cursor = connection.execute("""
            INSERT INTO leads (
                first_name, last_name, phone, email, zip_code,
                project_type, homeowner, timeline, consent
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            lead.first_name,
            lead.last_name,
            lead.phone,
            lead.email,
            lead.zip_code,
            lead.project_type,
            lead.homeowner,
            lead.timeline,
            int(lead.consent)
        ))

        connection.commit()

        return {
            "message": "Lead saved permanently!",
            "lead_id": cursor.lastrowid
        }

    finally:
        connection.close()


# View all saved leads
@app.get("/all-leads")
def get_all_leads():

    connection = get_connection()

    try:
        rows = connection.execute("""
            SELECT * FROM leads
            ORDER BY lead_id DESC
        """).fetchall()

        return {
            "total_leads": len(rows),
            "leads": [dict(row) for row in rows]
        }

    finally:
        connection.close()


# View one specific lead
@app.get("/leads/{lead_id}")
def get_lead(lead_id: int):

    connection = get_connection()

    try:
        row = connection.execute("""
            SELECT * FROM leads
            WHERE lead_id = ?
        """, (lead_id,)).fetchone()

        if row is None:
            raise HTTPException(
                status_code=404,
                detail="Lead not found."
            )

        return dict(row)

    finally:
        connection.close()


# Register a buyer
@app.post("/buyers")
def register_buyer(buyer: Buyer):

    connection = get_connection()

    try:
        cursor = connection.execute("""
            INSERT INTO buyers (
                buyer_name, zip_codes, project_types, bid_amount
            )
            VALUES (?, ?, ?, ?)
        """, (
            buyer.buyer_name,
            ",".join(buyer.zip_codes),
            ",".join(buyer.project_types),
            buyer.bid_amount
        ))

        connection.commit()

        return {
            "message": "Buyer registered successfully!",
            "buyer_id": cursor.lastrowid
        }

    finally:
        connection.close()


# View all buyers
@app.get("/buyers")
def get_buyers():

    connection = get_connection()

    try:
        rows = connection.execute("""
            SELECT * FROM buyers
            ORDER BY buyer_id DESC
        """).fetchall()

        return {
            "total_buyers": len(rows),
            "buyers": [dict(row) for row in rows]
        }

    finally:
        connection.close()


# Match a lead with eligible buyers and simulate bids
@app.post("/ping/{lead_id}")
def ping_buyers(lead_id: int):

    connection = get_connection()

    try:
        lead = connection.execute("""
            SELECT * FROM leads
            WHERE lead_id = ?
        """, (lead_id,)).fetchone()

        if lead is None:
            raise HTTPException(
                status_code=404,
                detail="Lead not found."
            )

        if not lead["consent"]:
            raise HTTPException(
                status_code=403,
                detail="Lead-sharing consent is required."
            )

        buyers = connection.execute("""
            SELECT * FROM buyers
            WHERE active = 1
        """).fetchall()

        eligible_buyers = []

        for buyer in buyers:

            buyer_zips = buyer["zip_codes"].split(",")
            buyer_projects = buyer["project_types"].split(",")

            if (
                lead["zip_code"] in buyer_zips
                and lead["project_type"] in buyer_projects
            ):
                eligible_buyers.append(buyer)

        if not eligible_buyers:
            return {
                "message": "No eligible buyers found.",
                "lead_id": lead_id,
                "bids": []
            }

        results = []

        for buyer in eligible_buyers:

            connection.execute("""
                INSERT INTO ping_bids (
                    lead_id, buyer_id, bid_amount, status
                )
                VALUES (?, ?, ?, ?)
            """, (
                lead_id,
                buyer["buyer_id"],
                buyer["bid_amount"],
                "received"
            ))

            results.append({
                "buyer_id": buyer["buyer_id"],
                "buyer_name": buyer["buyer_name"],
                "bid_amount": buyer["bid_amount"],
                "status": "received"
            })

        connection.commit()

        results.sort(
            key=lambda item: item["bid_amount"],
            reverse=True
        )

        return {
            "message": "Ping simulation completed successfully!",
            "lead_id": lead_id,
            "eligible_buyers": len(results),
            "bids": results,
            "highest_bid": results[0]
        }

    finally:
        connection.close()


# Application health check
@app.get("/health")
def health():

    return {
        "status": "Online",
        "application": "Home Improvement Ping Post",
        "database": "Connected"
    }
