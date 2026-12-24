from datetime import date, datetime, timezone
from decimal import Decimal
import pytest
from app.agents.payment_verification import payment_verification_node
from app.models import Customer, Invoice, Payment


def create_test_records(
    db_session,
    invoice_total=Decimal("1180.00"),
    payment_amount=Decimal("500.00"),
    payment_status="Successful",
):
    customer = Customer(
        customer_code="CUS-9001",
        name="Verification Customer",
        email="verification@test.com",
        plan="Premium",
        status="Active",
    )

    db_session.add(customer)
    db_session.flush()

    invoice = Invoice(
        customer_id=customer.id,
        invoice_number="INV-2026-VERIFY01",
        invoice_date=date(2026, 12, 1),
        total_amount=invoice_total,
        subtotal=invoice_total,
        tax_amount=Decimal("0.00"),
        status="Issued",
    )

    db_session.add(invoice)
    db_session.flush()

    payment = Payment(
        invoice_id=invoice.id,
        amount=payment_amount,
        payment_method="UPI",
        payment_reference="PAY-VERIFY-001",
        payment_date=datetime.now(timezone.utc),
        status=payment_status,
    )

    db_session.add(payment)
    db_session.flush()

    return customer, invoice, payment


def test_verify_successful_payment(db_session):
    customer, invoice, payment = create_test_records(db_session)

    result = payment_verification_node(
        state={
            "principal_type": "staff",
            "user_role": "Admin",
            "payment_id": payment.id,
        },
        db=db_session,
    )

    assert result["workflow_status"] == "completed"
    assert result["agent_results"][0]["status"] == "completed"
    assert result["agent_results"][0]["data"]["invoice_id"] == invoice.id
    assert result["agent_results"][0]["data"]["total_paid"] == "500.00"
    assert result["agent_results"][0]["data"]["outstanding_balance"] == "680.00"
    assert len(result["evidence"]) == 2


def test_verify_invoice_payment_history(db_session):
    customer, invoice, payment = create_test_records(db_session)

    second_payment = Payment(
        invoice_id=invoice.id,
        amount=Decimal("200.00"),
        payment_method="Card",
        payment_reference="PAY-VERIFY-002",
        payment_date=datetime.now(timezone.utc),
        status="Successful",
    )

    db_session.add(second_payment)
    db_session.flush()

    result = payment_verification_node(
        state={
            "principal_type": "staff",
            "user_role": "Admin",
            "invoice_id": invoice.id,
        },
        db=db_session,
    )

    data = result["agent_results"][0]["data"]

    assert result["workflow_status"] == "completed"
    assert len(data["payments"]) == 2
    assert data["total_paid"] == "700.00"
    assert data["outstanding_balance"] == "480.00"


def test_verify_pending_payment(db_session):
    customer, invoice, payment = create_test_records(
        db_session,
        payment_status="Pending",
    )

    result = payment_verification_node(
        state={
            "principal_type": "staff",
            "user_role": "Admin",
            "payment_id": payment.id,
        },
        db=db_session,
    )

    assert result["workflow_status"] == "completed"
    assert "pending" in result["final_response"].lower()
    assert result["agent_results"][0]["data"]["total_paid"] == "0.00"


def test_verify_failed_payment(db_session):
    customer, invoice, payment = create_test_records(
        db_session,
        payment_status="Failed",
    )

    result = payment_verification_node(
        state={
            "principal_type": "staff",
            "user_role": "Admin",
            "payment_id": payment.id,
        },
        db=db_session,
    )

    assert result["workflow_status"] == "completed"
    assert "failed" in result["final_response"].lower()
    assert result["agent_results"][0]["data"]["total_paid"] == "0.00"


def test_reject_mismatched_payment_and_invoice(db_session):
    customer, invoice, payment = create_test_records(db_session)

    another_invoice = Invoice(
        customer_id=customer.id,
        invoice_number="INV-2026-VERIFY02",
        invoice_date=date(2026, 12, 2),
        total_amount=Decimal("500.00"),
        subtotal=Decimal("500.00"),
        tax_amount=Decimal("0.00"),
        status="Issued",
    )

    db_session.add(another_invoice)
    db_session.flush()

    result = payment_verification_node(
        state={
            "principal_type": "staff",
            "user_role": "Admin",
            "payment_id": payment.id,
            "invoice_id": another_invoice.id,
        },
        db=db_session,
    )

    assert result["workflow_status"] == "blocked"
    assert "does not belong" in result["final_response"]


def test_customer_cannot_access_another_customer_payment(db_session):
    customer, invoice, payment = create_test_records(db_session)

    result = payment_verification_node(
        state={
            "principal_type": "customer",
            "customer_id": customer.id + 999,
            "payment_id": payment.id,
        },
        db=db_session,
    )

    assert result["workflow_status"] == "blocked"
    assert "not authorized" in result["final_response"]


def test_reject_unauthorized_role(db_session):
    customer, invoice, payment = create_test_records(db_session)

    result = payment_verification_node(
        state={
            "principal_type": "staff",
            "user_role": "Unknown",
            "payment_id": payment.id,
        },
        db=db_session,
    )

    assert result["workflow_status"] == "blocked"


def test_reject_missing_payment_and_invoice_ids(db_session):
    result = payment_verification_node(
        state={
            "principal_type": "staff",
            "user_role": "Admin",
        },
        db=db_session,
    )

    assert result["workflow_status"] == "blocked"
    assert "required" in result["final_response"]


def test_payment_verification_does_not_modify_records(db_session):
    customer, invoice, payment = create_test_records(db_session)

    original_amount = payment.amount
    original_status = payment.status
    original_invoice_status = invoice.status

    payment_verification_node(
        state={
            "principal_type": "staff",
            "user_role": "Admin",
            "payment_id": payment.id,
        },
        db=db_session,
    )

    db_session.refresh(payment)
    db_session.refresh(invoice)

    assert payment.amount == original_amount
    assert payment.status == original_status
    assert invoice.status == original_invoice_status
