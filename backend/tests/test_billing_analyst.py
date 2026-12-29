from datetime import date, datetime, timezone
from decimal import Decimal
from app.agents.billing_analyst import billing_analyst_node
from app.models import Customer, Invoice, Payment, Refund


def create_billing_records(db_session):
    customer = Customer(
        customer_code="CUS-9201",
        name="Analyst Test Customer",
        email="analyst@test.com",
        plan="Premium",
        status="Active",
    )
    db_session.add(customer)
    db_session.flush()

    invoice = Invoice(
        customer_id=customer.id,
        invoice_number="INV-2026-ANALYST01",
        invoice_date=date(2026, 12, 1),
        total_amount=Decimal("1000.00"),
        subtotal=Decimal("1000.00"),
        tax_amount=Decimal("0.00"),
        status="Partially Paid",
    )
    db_session.add(invoice)
    db_session.flush()

    payment = Payment(
        invoice_id=invoice.id,
        amount=Decimal("600.00"),
        payment_method="UPI",
        payment_reference="PAY-ANALYST-001",
        payment_date=datetime.now(timezone.utc),
        status="Successful",
    )
    db_session.add(payment)
    db_session.flush()

    refund = Refund(
        payment_id=payment.id,
        amount=Decimal("100.00"),
        refund_reference="REF-ANALYST-001",
        refund_reason="Partial refund",
        refund_date=datetime.now(timezone.utc),
        status="Successful",
    )
    db_session.add(refund)
    db_session.flush()

    return customer, invoice, payment, refund


def test_billing_analyst_success(db_session):
    customer, invoice, payment, refund = create_billing_records(
        db_session
    )

    result = billing_analyst_node(
        state={
            "principal_type": "staff",
            "user_role": "Admin",
            "invoice_id": invoice.id,
        },
        db=db_session,
    )

    data = result["agent_results"][0]["data"]

    assert result["workflow_status"] == "completed"
    assert data["invoice_id"] == invoice.id
    assert data["summary"]["net_paid"] == "500.00"
    assert data["summary"]["outstanding_balance"] == "500.00"
    assert len(data["payments"]) == 1
    assert len(data["refunds"]) == 1
    assert len(result["evidence"]) == 3


def test_billing_analyst_customer_own_invoice(db_session):
    customer, invoice, payment, refund = create_billing_records(
        db_session
    )

    result = billing_analyst_node(
        state={
            "principal_type": "customer",
            "customer_id": customer.id,
            "invoice_id": invoice.id,
        },
        db=db_session,
    )

    assert result["workflow_status"] == "completed"


def test_billing_analyst_blocks_another_customer(db_session):
    customer, invoice, payment, refund = create_billing_records(
        db_session
    )

    result = billing_analyst_node(
        state={
            "principal_type": "customer",
            "customer_id": customer.id + 999,
            "invoice_id": invoice.id,
        },
        db=db_session,
    )

    assert result["workflow_status"] == "blocked"
    assert "not authorized" in result["final_response"].lower()


def test_billing_analyst_rejects_unauthorized_role(db_session):
    customer, invoice, payment, refund = create_billing_records(
        db_session
    )

    result = billing_analyst_node(
        state={
            "principal_type": "staff",
            "user_role": "Unknown",
            "invoice_id": invoice.id,
        },
        db=db_session,
    )

    assert result["workflow_status"] == "blocked"


def test_billing_analyst_requires_invoice_id(db_session):
    result = billing_analyst_node(
        state={
            "principal_type": "staff",
            "user_role": "Admin",
        },
        db=db_session,
    )

    assert result["workflow_status"] == "blocked"
    assert "invoice ID is required" in result["final_response"]


def test_billing_analyst_does_not_modify_records(db_session):
    customer, invoice, payment, refund = create_billing_records(
        db_session
    )

    original_invoice_status = invoice.status
    original_payment_status = payment.status
    original_refund_status = refund.status

    billing_analyst_node(
        state={
            "principal_type": "staff",
            "user_role": "Billing Staff",
            "invoice_id": invoice.id,
        },
        db=db_session,
    )

    db_session.refresh(invoice)
    db_session.refresh(payment)
    db_session.refresh(refund)

    assert invoice.status == original_invoice_status
    assert payment.status == original_payment_status
    assert refund.status == original_refund_status
