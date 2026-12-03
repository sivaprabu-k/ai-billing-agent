import pytest
from uuid import uuid4
from pydantic import ValidationError
from app.models import DisputeHistory
from app.schemas import DisputeCreate
from app.services.dispute_service import (
    create_dispute,
    get_disputes,
    get_dispute_by_id,
    update_dispute_status,
    resolve_dispute,
    reject_dispute,
    add_dispute_comment,
    get_dispute_history,
)


def create_test_customer(client, headers):
    response = client.post(
        "/api/v1/customers/",
        json={
            "name": "Dispute Test Customer",
            "email": f"dispute.{uuid4().hex}@test.com",
            "plan": "Premium",
        },
        headers=headers,
    )

    assert response.status_code == 201
    return response.json()["data"]


def create_test_invoice(client, headers):
    customer = create_test_customer(client, headers)

    response = client.post(
        "/api/v1/invoices/",
        json={
            "customer_id": customer["id"],
            "invoice_date": "2026-11-27",
            "due_date": "2026-12-15",
            "notes": "Dispute API test",
            "items": [
                {
                    "description": "Development Service",
                    "quantity": "1.00",
                    "unit_price": "1000.00",
                    "tax_rate": "18.00",
                }
            ],
        },
        headers=headers,
    )

    assert response.status_code == 201
    return response.json()["data"]


def create_issued_invoice(client, headers):
    invoice = create_test_invoice(client, headers)

    response = client.post(
        f"/api/v1/invoices/{invoice['id']}/issue",
        headers=headers,
    )

    assert response.status_code == 200
    return response.json()["data"]


def create_test_payment(client, headers, invoice_id):
    response = client.post(
        "/api/v1/payments/",
        json={
            "invoice_id": invoice_id,
            "amount": "500.00",
            "payment_method": "UPI",
            "payment_reference": f"DISPUTE-PAY-{uuid4().hex[:12]}",
        },
        headers=headers,
    )

    assert response.status_code == 201
    return response.json()["data"]


def create_test_dispute(
    db_session,
    created_by,
    invoice_id=None,
    payment_id=None,
    dispute_type="Incorrect Amount",
    description="The disputed amount is incorrect.",
    disputed_amount="500.00",
):
    dispute_data = DisputeCreate(
        invoice_id=invoice_id,
        payment_id=payment_id,
        dispute_type=dispute_type,
        description=description,
        disputed_amount=disputed_amount,
    )

    return create_dispute(
        db=db_session,
        dispute_data=dispute_data,
        created_by=created_by,
    )


def get_dispute_history_records(db_session, dispute_id):
    return (
        db_session.query(DisputeHistory)
        .filter(DisputeHistory.dispute_id == dispute_id)
        .order_by(DisputeHistory.id.asc())
        .all()
    )


def create_under_review_dispute(
    client,
    authenticated_users,
    db_session,
):
    headers = authenticated_users["admin"]["headers"]
    created_by = authenticated_users["admin"]["user"].id

    invoice = create_issued_invoice(client, headers)

    dispute = create_test_dispute(
        db_session,
        created_by,
        invoice_id=invoice["id"],
    )

    updated_dispute = update_dispute_status(
        db_session,
        dispute.id,
        "Under Review",
        created_by,
    )

    return updated_dispute, created_by


def test_create_dispute_against_invoice(
    client,
    authenticated_users,
    db_session,
):
    headers = authenticated_users["admin"]["headers"]
    created_by = authenticated_users["admin"]["user"].id

    invoice = create_issued_invoice(client, headers)
    dispute = create_test_dispute(
        db_session,
        created_by,
        invoice_id=invoice["id"],
    )

    assert dispute.id is not None
    assert dispute.invoice_id == invoice["id"]
    assert dispute.payment_id is None
    assert dispute.status == "Open"
    assert dispute.disputed_amount == 500.00


def test_create_dispute_against_payment(
    client,
    authenticated_users,
    db_session,
):
    headers = authenticated_users["admin"]["headers"]
    created_by = authenticated_users["admin"]["user"].id

    invoice = create_issued_invoice(client, headers)
    payment = create_test_payment(client, headers, invoice["id"])
    dispute = create_test_dispute(
        db_session,
        created_by,
        payment_id=payment["id"],
    )

    assert dispute.id is not None
    assert dispute.payment_id == payment["id"]
    assert dispute.invoice_id is None
    assert dispute.status == "Open"


def test_create_dispute_against_invoice_and_payment(
    client,
    authenticated_users,
    db_session,
):
    headers = authenticated_users["admin"]["headers"]
    created_by = authenticated_users["admin"]["user"].id

    invoice = create_issued_invoice(client, headers)
    payment = create_test_payment(client, headers, invoice["id"])
    dispute = create_test_dispute(
        db_session,
        created_by,
        invoice_id=invoice["id"],
        payment_id=payment["id"],
    )

    assert dispute.invoice_id == invoice["id"]
    assert dispute.payment_id == payment["id"]


def test_create_dispute_creates_initial_history(
    client,
    authenticated_users,
    db_session,
):
    headers = authenticated_users["admin"]["headers"]
    created_by = authenticated_users["admin"]["user"].id

    invoice = create_issued_invoice(client, headers)
    dispute = create_test_dispute(
        db_session,
        created_by,
        invoice_id=invoice["id"],
    )

    history = (
        db_session.query(DisputeHistory)
        .filter(DisputeHistory.dispute_id == dispute.id)
        .first()
    )

    assert history is not None
    assert history.action == "Created"
    assert history.previous_status is None
    assert history.new_status == "Open"
    assert history.changed_by == created_by


def test_create_dispute_without_invoice_or_payment():
    with pytest.raises(ValidationError):
        DisputeCreate(
            dispute_type="Incorrect Amount",
            description="The disputed amount is incorrect.",
            disputed_amount="500.00",
        )


def test_create_dispute_with_nonexistent_invoice(
    authenticated_users,
    db_session,
):
    created_by = authenticated_users["admin"]["user"].id

    with pytest.raises(ValueError, match="Invoice not found"):
        create_test_dispute(
            db_session,
            created_by,
            invoice_id=99999,
        )


def test_create_dispute_with_nonexistent_payment(
    authenticated_users,
    db_session,
):
    created_by = authenticated_users["admin"]["user"].id

    with pytest.raises(ValueError, match="Payment not found"):
        create_test_dispute(
            db_session,
            created_by,
            payment_id=99999,
        )


def test_reject_payment_that_belongs_to_another_invoice(
    client,
    authenticated_users,
    db_session,
):
    headers = authenticated_users["admin"]["headers"]
    created_by = authenticated_users["admin"]["user"].id

    first_invoice = create_issued_invoice(client, headers)
    second_invoice = create_issued_invoice(client, headers)

    payment = create_test_payment(
        client,
        headers,
        first_invoice["id"],
    )

    with pytest.raises(
        ValueError,
        match="Payment does not belong to the specified invoice",
    ):
        create_test_dispute(
            db_session,
            created_by,
            invoice_id=second_invoice["id"],
            payment_id=payment["id"],
        )


def test_get_dispute_by_id(
    client,
    authenticated_users,
    db_session,
):
    headers = authenticated_users["admin"]["headers"]
    created_by = authenticated_users["admin"]["user"].id

    invoice = create_issued_invoice(client, headers)
    created_dispute = create_test_dispute(
        db_session,
        created_by,
        invoice_id=invoice["id"],
    )
    dispute = get_dispute_by_id(
        db_session,
        created_dispute.id,
    )

    assert dispute.id == created_dispute.id
    assert dispute.invoice_id == invoice["id"]


def test_get_nonexistent_dispute(db_session):
    with pytest.raises(ValueError, match="Dispute not found"):
        get_dispute_by_id(db_session, 99999)


def test_get_disputes_list(
    client,
    authenticated_users,
    db_session,
):
    headers = authenticated_users["admin"]["headers"]
    created_by = authenticated_users["admin"]["user"].id
    invoice = create_issued_invoice(client, headers)

    create_test_dispute(
        db_session,
        created_by,
        invoice_id=invoice["id"],
    )

    result = get_disputes(db_session)

    assert len(result["items"]) >= 1
    assert result["pagination"]["total_items"] >= 1


def test_search_disputes(
    client,
    authenticated_users,
    db_session,
):
    headers = authenticated_users["admin"]["headers"]
    created_by = authenticated_users["admin"]["user"].id
    invoice = create_issued_invoice(client, headers)

    create_test_dispute(
        db_session,
        created_by,
        invoice_id=invoice["id"],
        description="Unique billing calculation issue",
    )

    result = get_disputes(
        db_session,
        search="Unique billing calculation",
    )

    assert len(result["items"]) == 1
    assert (
        result["items"][0].description
        == "Unique billing calculation issue"
    )


def test_filter_disputes_by_status(
    client,
    authenticated_users,
    db_session,
):
    headers = authenticated_users["admin"]["headers"]
    created_by = authenticated_users["admin"]["user"].id
    invoice = create_issued_invoice(client, headers)

    create_test_dispute(
        db_session,
        created_by,
        invoice_id=invoice["id"],
    )

    result = get_disputes(
        db_session,
        status="Open",
    )

    assert len(result["items"]) >= 1
    assert all(
        dispute.status == "Open"
        for dispute in result["items"]
    )


def test_filter_disputes_by_invoice_id(
    client,
    authenticated_users,
    db_session,
):
    headers = authenticated_users["admin"]["headers"]
    created_by = authenticated_users["admin"]["user"].id

    invoice = create_issued_invoice(client, headers)

    create_test_dispute(
        db_session,
        created_by,
        invoice_id=invoice["id"],
    )

    result = get_disputes(
        db_session,
        invoice_id=invoice["id"],
    )

    assert len(result["items"]) == 1
    assert result["items"][0].invoice_id == invoice["id"]


def test_filter_disputes_by_payment_id(
    client,
    authenticated_users,
    db_session,
):
    headers = authenticated_users["admin"]["headers"]
    created_by = authenticated_users["admin"]["user"].id

    invoice = create_issued_invoice(client, headers)
    payment = create_test_payment(client, headers, invoice["id"])

    create_test_dispute(
        db_session,
        created_by,
        payment_id=payment["id"],
    )

    result = get_disputes(
        db_session,
        payment_id=payment["id"],
    )

    assert len(result["items"]) == 1
    assert result["items"][0].payment_id == payment["id"]


def test_disputes_pagination(
    client,
    authenticated_users,
    db_session,
):
    headers = authenticated_users["admin"]["headers"]
    created_by = authenticated_users["admin"]["user"].id

    invoice = create_issued_invoice(client, headers)

    for index in range(3):
        create_test_dispute(
            db_session,
            created_by,
            invoice_id=invoice["id"],
            description=f"Pagination test dispute {index}",
        )

    first_page = get_disputes(
        db_session,
        page=1,
        limit=2,
    )

    assert len(first_page["items"]) == 2
    assert first_page["pagination"]["total_items"] == 3
    assert first_page["pagination"]["total_pages"] == 2
    assert first_page["pagination"]["has_next"] is True

    second_page = get_disputes(
        db_session,
        page=2,
        limit=2,
    )

    assert len(second_page["items"]) == 1
    assert second_page["pagination"]["has_previous"] is True


def test_update_dispute_status_to_under_review(
    client,
    authenticated_users,
    db_session,
):
    dispute, changed_by = create_under_review_dispute(
        client,
        authenticated_users,
        db_session,
    )

    assert dispute.status == "Under Review"

    history = get_dispute_history_records(
        db_session,
        dispute.id,
    )

    status_history = [
        item for item in history
        if item.action == "Status Updated"
    ]

    assert len(status_history) == 1
    assert status_history[0].previous_status == "Open"
    assert status_history[0].new_status == "Under Review"
    assert status_history[0].changed_by == changed_by


def test_update_dispute_status_with_comment(
    client,
    authenticated_users,
    db_session,
):
    headers = authenticated_users["admin"]["headers"]
    created_by = authenticated_users["admin"]["user"].id

    invoice = create_issued_invoice(client, headers)
    dispute = create_test_dispute(
        db_session,
        created_by,
        invoice_id=invoice["id"],
    )

    updated = update_dispute_status(
        db_session,
        dispute.id,
        "Under Review",
        created_by,
        comment="Investigating the billing issue",
    )

    assert updated.status == "Under Review"

    history = get_dispute_history_records(
        db_session,
        dispute.id,
    )

    status_history = [
        item for item in history
        if item.action == "Status Updated"
    ][0]

    assert status_history.comment == "Investigating the billing issue"


def test_update_nonexistent_dispute_status(db_session):
    with pytest.raises(ValueError, match="Dispute not found"):
        update_dispute_status(
            db_session,
            99999,
            "Under Review",
            1,
        )


@pytest.mark.parametrize(
    "current_status,new_status",
    [
        ("Open", "Resolved"),
        ("Open", "Rejected"),
        ("Under Review", "Open"),
        ("Resolved", "Under Review"),
        ("Rejected", "Under Review"),
    ],
)
def test_reject_invalid_dispute_status_transition(
    client,
    authenticated_users,
    db_session,
    current_status,
    new_status,
):
    headers = authenticated_users["admin"]["headers"]
    created_by = authenticated_users["admin"]["user"].id

    invoice = create_issued_invoice(client, headers)
    dispute = create_test_dispute(
        db_session,
        created_by,
        invoice_id=invoice["id"],
    )

    if current_status == "Under Review":
        dispute = update_dispute_status(
            db_session,
            dispute.id,
            "Under Review",
            created_by,
        )

    elif current_status == "Resolved":
        dispute = update_dispute_status(
            db_session,
            dispute.id,
            "Under Review",
            created_by,
        )
        dispute = resolve_dispute(
            db_session,
            dispute.id,
            "Issue resolved",
            created_by,
        )

    elif current_status == "Rejected":
        dispute = update_dispute_status(
            db_session,
            dispute.id,
            "Under Review",
            created_by,
        )
        dispute = reject_dispute(
            db_session,
            dispute.id,
            "Invalid dispute",
            created_by,
        )

    with pytest.raises(ValueError, match="Cannot change dispute status"):
        update_dispute_status(
            db_session,
            dispute.id,
            new_status,
            created_by,
        )


def test_update_dispute_status_with_empty_comment(
    client,
    authenticated_users,
    db_session,
):
    headers = authenticated_users["admin"]["headers"]
    created_by = authenticated_users["admin"]["user"].id

    invoice = create_issued_invoice(client, headers)
    dispute = create_test_dispute(
        db_session,
        created_by,
        invoice_id=invoice["id"],
    )

    with pytest.raises(ValueError, match="Comment cannot be empty"):
        update_dispute_status(
            db_session,
            dispute.id,
            "Under Review",
            created_by,
            comment="   ",
        )


def test_resolve_dispute(
    client,
    authenticated_users,
    db_session,
):
    dispute, resolved_by = create_under_review_dispute(
        client,
        authenticated_users,
        db_session,
    )

    resolved = resolve_dispute(
        db_session,
        dispute.id,
        "Refund approved after investigation",
        resolved_by,
    )

    assert resolved.status == "Resolved"
    assert resolved.resolution == "Refund approved after investigation"
    assert resolved.resolved_by == resolved_by
    assert resolved.resolved_at is not None

    history = get_dispute_history_records(
        db_session,
        dispute.id,
    )

    resolution_history = [
        item for item in history
        if item.action == "Resolved"
    ][0]

    assert resolution_history.previous_status == "Under Review"
    assert resolution_history.new_status == "Resolved"
    assert resolution_history.changed_by == resolved_by
    assert resolution_history.comment == "Refund approved after investigation"


def test_resolve_dispute_that_is_not_under_review(
    client,
    authenticated_users,
    db_session,
):
    headers = authenticated_users["admin"]["headers"]
    created_by = authenticated_users["admin"]["user"].id

    invoice = create_issued_invoice(client, headers)
    dispute = create_test_dispute(
        db_session,
        created_by,
        invoice_id=invoice["id"],
    )

    with pytest.raises(
        ValueError,
        match="Only disputes under review can be resolved",
    ):
        resolve_dispute(
            db_session,
            dispute.id,
            "Issue resolved",
            created_by,
        )


def test_resolve_nonexistent_dispute(db_session):
    with pytest.raises(ValueError, match="Dispute not found"):
        resolve_dispute(
            db_session,
            99999,
            "Issue resolved",
            1,
        )


def test_resolve_dispute_with_empty_resolution(
    client,
    authenticated_users,
    db_session,
):
    dispute, resolved_by = create_under_review_dispute(
        client,
        authenticated_users,
        db_session,
    )

    with pytest.raises(
        ValueError,
        match="Resolution details cannot be empty",
    ):
        resolve_dispute(
            db_session,
            dispute.id,
            "   ",
            resolved_by,
        )


def test_reject_dispute(
    client,
    authenticated_users,
    db_session,
):
    dispute, rejected_by = create_under_review_dispute(
        client,
        authenticated_users,
        db_session,
    )

    rejected = reject_dispute(
        db_session,
        dispute.id,
        "The customer provided invalid evidence",
        rejected_by,
    )

    assert rejected.status == "Rejected"

    history = get_dispute_history_records(
        db_session,
        dispute.id,
    )
    rejection_history = [
        item for item in history
        if item.action == "Rejected"
    ][0]

    assert rejection_history.previous_status == "Under Review"
    assert rejection_history.new_status == "Rejected"
    assert rejection_history.changed_by == rejected_by
    assert rejection_history.comment == ("The customer provided invalid evidence")


def test_reject_dispute_that_is_not_under_review(
    client,
    authenticated_users,
    db_session,
):
    headers = authenticated_users["admin"]["headers"]
    created_by = authenticated_users["admin"]["user"].id

    invoice = create_issued_invoice(client, headers)
    dispute = create_test_dispute(
        db_session,
        created_by,
        invoice_id=invoice["id"],
    )

    with pytest.raises(
        ValueError,
        match="Only disputes under review can be rejected",
    ):
        reject_dispute(
            db_session,
            dispute.id,
            "Invalid dispute",
            created_by,
        )


def test_reject_nonexistent_dispute(db_session):
    with pytest.raises(ValueError, match="Dispute not found"):
        reject_dispute(
            db_session,
            99999,
            "Invalid dispute",
            1,
        )


def test_add_dispute_comment(
    client,
    authenticated_users,
    db_session,
):
    headers = authenticated_users["admin"]["headers"]
    created_by = authenticated_users["admin"]["user"].id

    invoice = create_issued_invoice(client, headers)
    dispute = create_test_dispute(
        db_session,
        created_by,
        invoice_id=invoice["id"],
    )

    history = add_dispute_comment(
        db_session,
        dispute.id,
        "We are reviewing the submitted documents",
        created_by,
    )

    assert history.dispute_id == dispute.id
    assert history.action == "Comment Added"
    assert history.previous_status is None
    assert history.new_status is None
    assert history.changed_by == created_by
    assert history.comment == ("We are reviewing the submitted documents")


def test_add_comment_to_nonexistent_dispute(db_session):
    with pytest.raises(ValueError, match="Dispute not found"):
        add_dispute_comment(
            db_session,
            99999,
            "Test comment",
            1,
        )


def test_add_dispute_comment_with_empty_comment(
    client,
    authenticated_users,
    db_session,
):
    headers = authenticated_users["admin"]["headers"]
    created_by = authenticated_users["admin"]["user"].id

    invoice = create_issued_invoice(client, headers)
    dispute = create_test_dispute(
        db_session,
        created_by,
        invoice_id=invoice["id"],
    )

    with pytest.raises(ValueError, match="Comment cannot be empty"):
        add_dispute_comment(
            db_session,
            dispute.id,
            "   ",
            created_by,
        )


def test_get_dispute_history(
    client,
    authenticated_users,
    db_session,
):
    dispute, created_by = create_under_review_dispute(
        client,
        authenticated_users,
        db_session,
    )

    add_dispute_comment(
        db_session,
        dispute.id,
        "Additional investigation notes",
        created_by,
    )

    result = get_dispute_history(
        db_session,
        dispute.id,
    )

    assert len(result["items"]) == 3
    assert result["pagination"]["total_items"] == 3

    actions = {item.action for item in result["items"]}

    assert "Created" in actions
    assert "Status Updated" in actions
    assert "Comment Added" in actions


def test_get_history_for_nonexistent_dispute(db_session):
    with pytest.raises(ValueError, match="Dispute not found"):
        get_dispute_history(
            db_session,
            99999,
        )


