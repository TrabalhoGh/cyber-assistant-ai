from app.schemas.ticket import (
    TicketCategory,
    TicketClassificationResponse,
    TicketPriority,
    TicketSentiment,
)


def classify_ticket(message: str) -> TicketClassificationResponse:
    normalized_message = message.casefold()

    if any(
        keyword in normalized_message
        for keyword in ["cobrado", "cobrança", "pagamento", "cartão", "reembolso"]
    ):
        category = TicketCategory.financial
        subject = "payment_or_billing_issue"
        priority = TicketPriority.high

    elif any(
        keyword in normalized_message
        for keyword in ["senha", "login", "entrar na conta", "acessar minha conta"]
    ):
        category = TicketCategory.account_access
        subject = "account_access_issue"
        priority = TicketPriority.high

    elif any(
        keyword in normalized_message
        for keyword in ["cancelar", "cancelamento", "encerrar assinatura"]
    ):
        category = TicketCategory.cancellation
        subject = "subscription_cancellation"
        priority = TicketPriority.medium

    elif any(
        keyword in normalized_message
        for keyword in ["erro", "falha", "travando", "não funciona"]
    ):
        category = TicketCategory.technical_support
        subject = "technical_problem"
        priority = TicketPriority.medium

    else:
        category = TicketCategory.general
        subject = "general_request"
        priority = TicketPriority.low

    negative_terms = [
        "erro",
        "falha",
        "problema",
        "cobrado",
        "não consigo",
        "não funciona",
        "cancelar",
    ]

    sentiment = (
        TicketSentiment.negative
        if any(term in normalized_message for term in negative_terms)
        else TicketSentiment.neutral
    )

    requires_human_review = (
        priority in {TicketPriority.high, TicketPriority.critical}
        or category == TicketCategory.financial
    )

    return TicketClassificationResponse(
        category=category,
        priority=priority,
        subject=subject,
        sentiment=sentiment,
        requires_human_review=requires_human_review,
        suggested_response=(
            "Recebemos sua solicitação e ela foi encaminhada para análise. "
            "Nossa equipe continuará o atendimento em breve."
        ),
        classifier="mock-v1",
    )