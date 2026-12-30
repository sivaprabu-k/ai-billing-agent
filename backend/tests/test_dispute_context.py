from datetime import date, datetime, timezone
from decimal import Decimal
from app.agents.dispute_context import dispute_context_node
from app.models import Customer, Invoice, Payment
from app.models.dispute import Dispute
from app.models.dispute_history import DisputeHistory
from app.models import Role, User


def create_dispute_test_records(
    db_session,
    include_payment=True,
):
    customer = Customer(
        customer_code="CUS-9002",
        name="Dispute Test Customer",
        email="dispute@test.com",
        plan="Premium",
        status="Active",
    )

    db_session.add(customer)
    db_session.flush()

    invoice = Invoice(
        customer_id=customer.id,
        invoice_number="INV-2026-DISP01",
        invoice_date=date(2026, 12, 1),
        total_amount=Decimal("1180.00"),
        subtotal=Decimal("1180.00"),
        tax_amount=Decimal("0.00"),
        status="Issued",
    )

    db_session.add(invoice)
    db_session.flush()

    payment = None

    if include_payment:
        payment = Payment(
            invoice_id=invoice.id,
            amount=Decimal("500.00"),
            payment_method="UPI",
            payment_reference="PAY-DISP-001",
            payment_date=datetime.now(timezone.utc),
            status="Successful",
        )

        db_session.add(payment)
        db_session.flush()

    dispute = Dispute(
        invoice_id=invoice.id,
        payment_id=payment.id if payment else None,
        dispute_type="Incorrect Charge",
        description="Customer disputes the charged amount.",
        disputed_amount=Decimal("200.00"),
        status="Open",
    )

    db_session.add(dispute)
    db_session.flush()

    return customer, invoice, payment, dispute


def test_staff_can_retrieve_dispute_context(db_session):
    customer, invoice, payment, dispute = (
        create_dispute_test_records(db_session)
    )

    result = dispute_context_node(
        state={
            "principal_type": "staff",
            "user_role": "Admin",
            "dispute_id": dispute.id,
        },
        db=db_session,
    )

    data = result["agent_results"][0]["data"]

    assert result["workflow_status"] == "completed"
    assert data["dispute_id"] == dispute.id
    assert data["invoice_id"] == invoice.id
    assert data["payment_id"] == payment.id
    assert data["dispute_status"] == "Open"
    assert len(result["evidence"]) == 3


def test_customer_can_access_own_dispute(db_session):
    customer, invoice, payment, dispute = (
        create_dispute_test_records(db_session)
    )

    result = dispute_context_node(
        state={
            "principal_type": "customer",
            "customer_id": customer.id,
            "dispute_id": dispute.id,
        },
        db=db_session,
    )

    assert result["workflow_status"] == "completed"
    assert result["agent_results"][0]["data"]["dispute_id"] == dispute.id


def test_customer_cannot_access_another_customer_dispute(db_session):
    customer, invoice, payment, dispute = (
        create_dispute_test_records(db_session)
    )

    result = dispute_context_node(
        state={
            "principal_type": "customer",
            "customer_id": customer.id + 999,
            "dispute_id": dispute.id,
        },
        db=db_session,
    )

    assert result["workflow_status"] == "blocked"
    assert "not found or access denied" in result["final_response"].lower()


def test_reject_unauthorized_staff_role(db_session):
    customer, invoice, payment, dispute = (
        create_dispute_test_records(db_session)
    )

    result = dispute_context_node(
        state={
            "principal_type": "staff",
            "user_role": "Unknown",
            "dispute_id": dispute.id,
        },
        db=db_session,
    )

    assert result["workflow_status"] == "blocked"
    assert "not authorized" in result["final_response"].lower()


def test_reject_missing_dispute_id(db_session):
    result = dispute_context_node(
        state={
            "principal_type": "staff",
            "user_role": "Admin",
        },
        db=db_session,
    )

    assert result["workflow_status"] == "blocked"
    assert "dispute ID is required" in result["final_response"]


def test_reject_nonexistent_dispute(db_session):
    result = dispute_context_node(
        state={
            "principal_type": "staff",
            "user_role": "Admin",
            "dispute_id": 999999,
        },
        db=db_session,
    )

    # Current implementation catches the service ValueError as failed.
    assert result["workflow_status"] == "failed"
    assert "not found" in result["final_response"].lower()


def test_payment_only_dispute_resolves_invoice_context(db_session):
    customer, invoice, payment, dispute = (
        create_dispute_test_records(db_session)
    )

    # Make this a payment-only dispute.
    dispute.invoice_id = None
    db_session.flush()

    result = dispute_context_node(
        state={
            "principal_type": "staff",
            "user_role": "Billing Staff",
            "dispute_id": dispute.id,
        },
        db=db_session,
    )

    data = result["agent_results"][0]["data"]

    assert result["workflow_status"] == "completed"
    assert data["invoice_id"] == invoice.id
    assert data["payment_id"] == payment.id



def test_dispute_history_is_included_in_evidence(db_session):
    customer, invoice, payment, dispute = (
        create_dispute_test_records(db_session)
    )

    role = Role(
        name="Admin",
        description="Administrator",
    )

    db_session.add(role)
    db_session.flush()

    user = User(
        role_id=role.id,
        name="Dispute Test Admin",
        email="dispute-admin@test.com",
        hashed_password="test-password",
        is_active=True,
    )

    db_session.add(user)
    db_session.flush()

    history = DisputeHistory(
        dispute_id=dispute.id,
        action="Created",
        previous_status=None,
        new_status="Open",
        changed_by=user.id,
        comment="Initial dispute created.",
    )

    db_session.add(history)
    db_session.flush()

    result = dispute_context_node(
        state={
            "principal_type": "staff",
            "user_role": "Admin",
            "dispute_id": dispute.id,
        },
        db=db_session,
    )

    data = result["agent_results"][0]["data"]

    assert result["workflow_status"] == "completed"
    assert len(data["history"]) == 1
    assert data["history"][0]["action"] == "Created"

    assert any(
        item["source"] == "dispute_history"
        for item in result["evidence"]
    )


def test_reject_inconsistent_invoice_and_payment_references(db_session):
    customer, invoice, payment, dispute = (
        create_dispute_test_records(db_session)
    )

    another_invoice = Invoice(
        customer_id=customer.id,
        invoice_number="INV-2026-DISP02",
        invoice_date=date(2026, 12, 2),
        total_amount=Decimal("500.00"),
        subtotal=Decimal("500.00"),
        tax_amount=Decimal("0.00"),
        status="Issued",
    )

    db_session.add(another_invoice)
    db_session.flush()

    dispute.invoice_id = another_invoice.id
    db_session.flush()

    result = dispute_context_node(
        state={
            "principal_type": "staff",
            "user_role": "Admin",
            "dispute_id": dispute.id,
        },
        db=db_session,
    )

    assert result["workflow_status"] == "blocked"
    assert "inconsistent" in result["final_response"].lower()


def test_dispute_context_does_not_modify_records(db_session):
    customer, invoice, payment, dispute = (
        create_dispute_test_records(db_session)
    )

    original_status = dispute.status
    original_amount = dispute.disputed_amount
    original_description = dispute.description

    dispute_context_node(
        state={
            "principal_type": "staff",
            "user_role": "Admin",
            "dispute_id": dispute.id,
        },
        db=db_session,
    )

    db_session.refresh(dispute)

    assert dispute.status == original_status
    assert dispute.disputed_amount == original_amount
    assert dispute.description == original_description
