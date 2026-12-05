from datetime import datetime
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class TicketCategory(str, Enum):
    financial = "financial"
    technical_support = "technical_support"
    cancellation = "cancellation"
    account_access = "account_access"
    general = "general"


class TicketPriority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class TicketSentiment(str, Enum):
    positive = "positive"
    neutral = "neutral"
    negative = "negative"


class TicketStatus(str, Enum):
    classified = "classified"
    pending_review = "pending_review"
    in_progress = "in_progress"
    resolved = "resolved"
    failed = "failed"


class TicketClassificationRequest(BaseModel):
    message: str = Field(
        min_length=5,
        max_length=5000,
        examples=["Fui cobrado duas vezes no cartão e preciso de ajuda."],
    )


class TicketClassificationResponse(BaseModel):
    category: TicketCategory
    priority: TicketPriority
    subject: str = Field(min_length=3, max_length=100)
    sentiment: TicketSentiment
    requires_human_review: bool
    suggested_response: str = Field(min_length=5, max_length=1000)
    classifier: str


class TicketCreate(BaseModel):
    message: str = Field(
        min_length=5,
        max_length=5000,
        examples=["Não consigo entrar na minha conta."],
    )


class TicketRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    message: str
    category: TicketCategory
    priority: TicketPriority
    subject: str
    sentiment: TicketSentiment
    requires_human_review: bool
    suggested_response: str
    classifier: str
    status: TicketStatus
    created_at: datetime
    updated_at: datetime

class TicketStatusUpdate(BaseModel):
    status: TicketStatus
