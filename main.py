# main text 

from fastapi import FastAPI, Request, HTTPException, status
from datetime import datetime
from typing import List

from models import WebhookEvent
from storage import events, event_ids

app = FastAPI(title="Webhook Receiver")


@app.get("/")
def root():
    return {"message": "Webhook Receiver is running"}
@app.post("/webhooks/{source}", status_code=status.HTTP_201_CREATED)
async def receive_webhook(source: str, request: Request):
    headers = request.headers

    event_id = headers.get("X-Event-Id")
    signature = headers.get("X-Signature")


    if not event_id or not signature:
        raise HTTPException(status_code=400, detail="Missing required headers")


    if event_id in event_ids:
        raise HTTPException(status_code=409, detail="Duplicate event")


    payload = await request.json()


    event = WebhookEvent(
        event_id=event_id,
        source=source,
        headers=dict(headers),
        payload=payload,
        received_at=datetime.utcnow()
    )

    events.append(event)
    event_ids.add(event_id)

    return {"message": "Event received successfully"}

@app.get("/webhooks", response_model=List[WebhookEvent])
def get_all_webhooks(limit: int = 10, offset: int = 0):
    ordered_events = list(reversed(events))
    return ordered_events[offset: offset + limit]


@app.get("/webhooks/{source}", response_model=List[WebhookEvent])
def get_webhooks_by_source(source: str, limit: int = 10, offset: int = 0):
    filtered_events = [e for e in events if e.source == source]

    if not filtered_events:
        raise HTTPException(status_code=404, detail="Source not found")

    ordered_events = list(reversed(filtered_events))
    return ordered_events[offset: offset + limit]



@app.get("/webhooks/{source}/{event_id}", response_model=WebhookEvent)
def get_single_event(source: str, event_id: str):
    for event in events:
        if event.source == source and event.event_id == event_id:
            return event

    raise HTTPException(status_code=404, detail="Event not found")
