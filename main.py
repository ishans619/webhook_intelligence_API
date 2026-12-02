from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

class Customer(BaseModel):
    id: str
    email : str

class WebhookEvent(BaseModel):
    event_id : str
    event_type : str
    source : str
    amount : float = Field(gt = 0)
    currency : str
    customer : Customer

events = {}

app = FastAPI(
    title = "Webhook Intelligence API",
    description = "A webhook event inspection platform",
    version = "1.0.0"
)

@app.get("/")
def home():
    return{
        "message" : "Welcome to webhook intelligence API",
        "status" : "running"
    }


@app.post("/events")
def receive_event(event : WebhookEvent):

    events[event.event_id] = event

    return {
        "message" : "Webhook received successfully",
        "event_id" : event.event_id,
        "event_type" : event.event_type,
        "source" : event.source,
        "amount" : event.amount,
        "currency" : event.currency,
        "customer" : event.customer
    }


@app.get("/events/{event_id}")
def get_event(event_id: str):

    if event_id not in events:
        raise HTTPException(
            status_code = 404,
            detail = "Event not found"
        )

    return events[event_id]


@app.get("/events")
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
            if event.source == source
        ]

    return {
        "total events" : len(filtered_events),
        "events" : filtered_events
    }
