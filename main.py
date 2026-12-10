from fastapi import FastAPI, HTTPException, Depends, Header
from pydantic import BaseModel, Field
from typing import Optional, Literal
import asyncio
from secrets import compare_digest

app = FastAPI(
    title = "Webhook Intelligence API",
    description = "A webhook event inspection platform",
    version = "1.0.0"
)

class Customer(BaseModel):
    id: str
    email : str

class WebhookEvent(BaseModel):
    event_id : str = Field(min_length = 3)
    event_type : Literal["PAYMENT.SUCCESS", "PAYMENT.FAILED", "REFUND.INITIATED"]
    source : str = Field(min_length = 2)
    amount : float = Field(gt = 0)
    currency : str = Field(min_length = 3, max_length = 3, pattern = "^[A-Z]{3}$")
    customer : Customer

class EventCreatedResponse(BaseModel):
    message: str
    event_id : str
    status : str

class EventListResponse(BaseModel):
    total_events: int
    events: list[WebhookEvent]

class EventAnalysisResponse(BaseModel):
    event_id: str
    analysis_status: str
    summary: str  

API_key = "my_secret_key"

events = {}

def verify_api_key(x_api_key: str = Header(...)):

    if not compare_digest(x_api_key, API_key):
        raise HTTPException(
            status_code = 401,
            detail = "Invalid API key"
        )

    return x_api_key


def get_event_or_404(event_id: str) -> WebhookEvent:

    if event_id not in events:
        raise HTTPException(
            status_code = 404,
            detail = "Event not found"
        )

    return events[event_id]

@app.get("/")
def home():
    return{
        "message" : "Welcome to webhook intelligence API",
        "status" : "running"
    }


@app.post("/events", response_model= EventCreatedResponse, status_code= 201)
def receive_event(event : WebhookEvent, api_key: str = Depends(verify_api_key)):

    if event.event_id in events:
        raise HTTPException(
            status_code = 409,
            detail = "Event already exists"
        )

    events[event.event_id] = event

    return {
        "message" : "Webhhook recieved successfully",
        "event_id" : event.event_id,
        "status" : "accepted"
    }


@app.get("/events/{event_id}", response_model= WebhookEvent)
def get_event(event: WebhookEvent = Depends(get_event_or_404), api_key: str = Depends(verify_api_key)):
    return event


@app.get("/events", response_model = EventListResponse)
def get_events(
    event_type: Optional[str] = None,
    source: Optional[str] = None
):
    filtered_events = list(events.values())

    if event_type:
        filtered_events = [
            event for event in filtered_events
            if event.event_type ==  event_type
        ]

    if source:
        filtered_events = [
            event for event in filtered_events
            if event.source.lower() == source.lower()
        ]

    return {
        "total_events" : len(filtered_events),
        "events" : filtered_events
    }


@app.get("/events/{event_id}/analyze", response_model = EventAnalysisResponse)
async def analyze_event(event: WebhookEvent = Depends(get_event_or_404),
                        api_key: str = Depends(verify_api_key)):


    print(f"Starting analysis for {event.event_id}")

    await asyncio.sleep(2)

    print(f"Analysis completed for {event.event_id}")

    return{
        "event_id" : event.event_id,
        "analysis_status" : "completed",
        "summary" : f"Received {event.event_type} event from {event.source}"
    }


