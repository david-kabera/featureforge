"""
Pydantic event schema for FeatureForge

These are the cannonical data contracts for all events flowing through the platform.
Every producer must serialize to these schemas; every consumer deserializes from them.
"""

from datetime import datetime
from enum import Enum
from uuid import UUID, uuid4

from pydantic import BaseModel, Field

class EventType(str, Enum):
    PAGE_VIEW = "page_view"
    PRODUCT_VIEW = "product_view"
    ADD_TO_CART = "add_to_cart"
    REMOVE_FROM_CART = "remove_from_cart"
    CHECKOUT_START = "checkout_start"
    PURCHASE = "purchase"
    SEARCH = "search"


class BaseEvent(BaseModel):
    """Common fields shared by all events"""

    event_id: UUID = Field(default_factory=uuid4)
    event_type: EventType
    user_id: str
    session_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    properties: dict[str, str | int | float | bool] = Field(default_factory=dict)


class PageViewEvent(BaseEvent):
    event_type: EventType = EventType.PAGE_VIEW
    page_url: str
    referrer: str | None = None


class ProductViewEvent(BaseEvent):
    event_type: EventType = EventType.PRODUCT_VIEW
    product_id: str
    product_name: str
    category: str
    price: float


class CartEvent(BaseEvent):
    """Covers both add and remove from cart."""

    product_id: str
    product_name: str
    quantity: int = Field(ge=1)
    price: float = Field(ge=0.0)


class PurchaseEvent(BaseEvent):
    event_type: EventType = EventType.PURCHASE
    order_id: str
    total_amount: float = Field(ge=0.0)
    item_count: int = Field(ge=1)
    currency: str = "USD"


class SearchEvent(BaseEvent):
    event_type: EventType = EventType.SEARCH
    query: str
    result_count: int = Field(ge=0)


# Union type used by the Kafka consumer to deserialize any inbound event
AnyEvent = (
    PageViewEvent
    | ProductViewEvent
    | CartEvent
    | PurchaseEvent
    | SearchEvent
    | BaseEvent
)