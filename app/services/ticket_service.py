from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.models.ticket import Ticket
from app.schemas.ticket import TicketStatus
from app.services.classifier import classify_ticket


def create_ticket(
    database_session: Session,
    message: str,
) -> Ticket:
    classification = classify_ticket(message)

    ticket_status = (
        TicketStatus.pending_review
        if classification.requires_human_review
        else TicketStatus.classified
    )

    ticket = Ticket(
        message=message,
        category=classification.category.value,
        priority=classification.priority.value,
        subject=classification.subject,
        sentiment=classification.sentiment.value,
        requires_human_review=classification.requires_human_review,
        suggested_response=classification.suggested_response,
        classifier=classification.classifier,
        status=ticket_status.value,
    )

    try:
        database_session.add(ticket)
        database_session.commit()
        database_session.refresh(ticket)
    except SQLAlchemyError:
        database_session.rollback()
        raise

    return ticket


def list_tickets(
    database_session: Session,
    offset: int = 0,
    limit: int = 20,
) -> list[Ticket]:
    statement = (
        select(Ticket)
        .order_by(Ticket.created_at.desc(), Ticket.id.desc())
        .offset(offset)
        .limit(limit)
    )

    return list(database_session.scalars(statement).all())


def get_ticket_by_id(
    database_session: Session,
    ticket_id: UUID,
) -> Ticket | None:
    return database_session.get(Ticket, ticket_id)

def update_ticket_status(
    database_session: Session,
    ticket_id: UUID,
    new_status: TicketStatus,
) -> Ticket | None:
    ticket = get_ticket_by_id(database_session, ticket_id)
    if ticket is None:
        return None

    ticket.status = new_status.value
    try:
        database_session.commit()
    except SQLAlchemyError:
        database_session.rollback()
        raise

    return ticket


