# models text 
from pydantic import BaseModel
from typing import Dict, Any
from datetime import datetime

class WebhookEvent(BaseModel):
    event_id: str
    source: str
    headers: Dict[str, Any]
    payload: Dict[str, Any]
    received_at: datetime
