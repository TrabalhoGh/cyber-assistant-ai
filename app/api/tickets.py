from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.ticket import (
    TicketClassificationRequest,
    TicketClassificationResponse,
    TicketCreate,
    TicketRead,
    TicketStatusUpdate,
)
from app.services.classifier import classify_ticket
from app.services.ticket_service import (
    create_ticket,
    get_ticket_by_id,
    list_tickets,
    update_ticket_status,
)

router = APIRouter(
    prefix="/tickets",
    tags=["Tickets"],
)

DatabaseSession = Annotated[Session, Depends(get_db)]


@router.post(
    "/classify",
    response_model=TicketClassificationResponse,
)
def classify_support_ticket(
    ticket: TicketClassificationRequest,
) -> TicketClassificationResponse:
    return classify_ticket(ticket.message)


@router.post(
    "",
    response_model=TicketRead,
    status_code=status.HTTP_201_CREATED,
)
def create_support_ticket(
    ticket: TicketCreate,
    database_session: DatabaseSession,
) -> TicketRead:
    created_ticket = create_ticket(
        database_session=database_session,
        message=ticket.message,
    )

    return TicketRead.model_validate(created_ticket)


@router.get(
    "",
    response_model=list[TicketRead],
)
def get_tickets(
    database_session: DatabaseSession,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> list[TicketRead]:
    tickets = list_tickets(
        database_session=database_session,
        offset=offset,
        limit=limit,
    )

    return [
        TicketRead.model_validate(ticket)
        for ticket in tickets
    ]


@router.get(
    "/{ticket_id}",
    response_model=TicketRead,
)
def get_ticket(
    ticket_id: UUID,
    database_session: DatabaseSession,
) -> TicketRead:
    ticket = get_ticket_by_id(
        database_session=database_session,
        ticket_id=ticket_id,
    )

    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found.",
        )

    return TicketRead.model_validate(ticket)


@router.patch("/{ticket_id}/status", response_model=TicketRead)
def change_ticket_status(
    ticket_id: UUID,
    update: TicketStatusUpdate,
    database_session: DatabaseSession,
) -> TicketRead:
    ticket = update_ticket_status(database_session, ticket_id, update.status)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found.")
    return TicketRead.model_validate(ticket)

