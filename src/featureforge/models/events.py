"""
Pydantic event schema for FeatureForge

These are the canonical data contracts for all events flowing through the platform.
Every producer must serialize to these schemas; every consumer deserializes from them.
"""

from datetime import datetime
from enum import Enum
from uuid import UUID, uuid4
from typing import Any

from pydantic import BaseModel, Field, field_validator

class EventType(str, Enum):
    PAGE_VIEW = "page_view"
    PRODUCT_VIEW = "product_view"
    ADD_TO_CART = "add_to_cart"
    REMOVE_FROM_CART = "remove_from_cart"
    CHECKOUT_START = "checkout_start"
    PURCHASE = "purchase"
    SEARCH = "search"
    LLM_REQUEST = "llm_request"
    LLM_RESPONSE = "llm_response"
    EVAL = "eval"
    RAG_QUERY = "rag_query"
    EMBEDDING = "embedding"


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


class LLMRequestEvent(BaseEvent):
    event_type: EventType = EventType.LLM_REQUEST
    model: str
    prompt_tokens: int = Field(ge=0)
    temperature: float = Field(ge=0.0, le=2.0)
    system_prompt_hash: str | None = None
    request_id: str


class LLMResponseEvent(BaseEvent):
    event_type: EventType = EventType.LLM_RESPONSE
    request_id: str
    completion_tokens: int = Field(ge=0)
    finish_reason: str
    latency_ms: float = Field(ge=0.0)
    cost_usd: float = Field(ge=0.0)
    model: str


class EvalEvent(BaseEvent):
    event_type: EventType = EventType.EVAL
    request_id: str
    eval_type: str
    score: float = Field(ge=0.0, le=1.0)
    eval_model: str
    criteria: str
    passed: bool


class RAGQueryEvent(BaseEvent):
    event_type: EventType = EventType.RAG_QUERY
    query_text: str
    retrieved_doc_ids: list[str]
    relevance_scores: list[float]
    answer: str
    retrieval_latency_ms: float = Field(ge=0.0)

    @field_validator("relevance_scores")
    @classmethod
    def scores_match_docs(
        cls, v: list[float], info: Any
    ) -> list[float]:
        doc_ids = info.data.get("retrieved_doc_ids", [])
        if len(v) != len(doc_ids):
            raise ValueError(
                "relevance_scores length must match retrieved_doc_ids length"
            )
        return v
    

class EmbeddingEvent(BaseEvent):
    event_type: EventType = EventType.EMBEDDING
    source_text: str
    model_id: str
    vector_dim: int = Field(ge=1)
    content_hash: str


# Union type used by the Kafka consumer to deserialize any inbound event
AnyEvent = (
    PageViewEvent
    | ProductViewEvent
    | CartEvent
    | PurchaseEvent
    | SearchEvent
    | LLMRequestEvent
    | LLMResponseEvent
    | EvalEvent
    | RAGQueryEvent
    | EmbeddingEvent
    | BaseEvent
)