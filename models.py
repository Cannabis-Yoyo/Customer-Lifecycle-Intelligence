from dataclasses import dataclass
from datetime import datetime


@dataclass
class CustomerEvent:
    customer_id: int
    event_type: str
    event_time: datetime


STATUS_TRANSITIONS = {
    "signup": "registered",
    "activation": "active",
    "churn": "churned"
}