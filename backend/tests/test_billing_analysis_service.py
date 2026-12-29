from datetime import date, datetime, timezone
from decimal import Decimal
import pytest
from app.models import Customer, Invoice, Payment, Refund
from app.services.billing_analysis_service import (
    get_billing_analysis_data,
)


def create_billing_records(db_session):
    customer = Customer(
        customer_code="CUS-9101",
        name="Billing Analysis Customer",
        email="billing.analysis@test.com",
        plan="Premium",
        status="Active",
    )

    db_session.add(customer)
    db_session.flush()

    invoice = Invoice(
        customer_id=customer.id,
        invoice_number="INV-2026-BILL001",
        invoice_date=date(2026, 12, 1),
        total_amount=Decimal("1500.00"),
        subtotal=Decimal("1500.00"),
        tax_amount=Decimal("0.00"),
        status="Partially Paid",
    )

    db_session.add(invoice)
    db_session.flush()

    payment1 = Payment(
        invoice_id=invoice.id,
        amount=Decimal("500.00"),
        payment_method="UPI",
        payment_reference="PAY-BILL-001",
        payment_date=datetime.now(timezone.utc),
        status="Successful",
    )

    payment2 = Payment(
        invoice_id=invoice.id,
        amount=Decimal("300.00"),
        payment_method="Card",
        payment_reference="PAY-BILL-002",
        payment_date=datetime.now(timezone.utc),
        status="Successful",
    )

    payment3 = Payment(
        invoice_id=invoice.id,
        amount=Decimal("200.00"),
        payment_method="UPI",
        payment_reference="PAY-BILL-003",
        payment_date=datetime.now(timezone.utc),
        status="Pending",
    )

    payment4 = Payment(
        invoice_id=invoice.id,
        amount=Decimal("100.00"),
        payment_method="Card",
        payment_reference="PAY-BILL-004",
        payment_date=datetime.now(timezone.utc),
        status="Failed",
    )

    db_session.add_all([
        payment1,
        payment2,
        payment3,
        payment4,
    ])
    db_session.flush()

    refund1 = Refund(
        payment_id=payment1.id,
        amount=Decimal("100.00"),
        refund_reference="REF-BILL-001",
        refund_reason="Partial refund",
        refund_date=datetime.now(timezone.utc),
        status="Successful",
    )

    refund2 = Refund(
        payment_id=payment2.id,
        amount=Decimal("50.00"),
        refund_reference="REF-BILL-002",
        refund_reason="Pending refund",
        refund_date=datetime.now(timezone.utc),
        status="Pending",
    )

    refund3 = Refund(
        payment_id=payment2.id,
        amount=Decimal("25.00"),
        refund_reference="REF-BILL-003",
        refund_reason="Failed refund",
        refund_date=datetime.now(timezone.utc),
        status="Failed",
    )

    db_session.add_all([
        refund1,
        refund2,
        refund3,
    ])
    db_session.flush()

    return customer, invoice, [
        payment1,
        payment2,
        payment3,
        payment4,
    ], [
        refund1,
        refund2,
        refund3,
    ]


def test_billing_analysis_calculates_financial_summary(db_session):
    customer, invoice, payments, refunds = create_billing_records(
        db_session
    )

    result = get_billing_analysis_data(
        db=db_session,
        invoice_id=invoice.id,
    )

    summary = result["summary"]

    # Successful payments: 500 + 300 = 800
    # Successful refunds: 100
    # Net paid: 800 - 100 = 700
    # Outstanding: 1500 - 700 = 800

    assert summary["invoice_total"] == Decimal("1500.00")
    assert summary["gross_successful_payments"] == Decimal("800.00")
    assert summary["successful_refunds"] == Decimal("100.00")
    assert summary["pending_refunds"] == Decimal("50.00")
    assert summary["net_paid"] == Decimal("700.00")
    assert summary["outstanding_balance"] == Decimal("800.00")


def test_billing_analysis_returns_complete_payment_and_refund_history(
    db_session,
):
    customer, invoice, payments, refunds = create_billing_records(
        db_session
    )

    result = get_billing_analysis_data(
        db=db_session,
        invoice_id=invoice.id,
    )

    assert len(result["payments"]) == 4
    assert len(result["refunds"]) == 3

    assert result["payment_breakdown"]["Successful"]["count"] == 2
    assert result["payment_breakdown"]["Pending"]["count"] == 1
    assert result["payment_breakdown"]["Failed"]["count"] == 1

    assert result["refund_breakdown"]["Successful"]["count"] == 1
    assert result["refund_breakdown"]["Pending"]["count"] == 1
    assert result["refund_breakdown"]["Failed"]["count"] == 1


def test_billing_analysis_rejects_another_customer(db_session):
    customer, invoice, payments, refunds = create_billing_records(
        db_session
    )

    with pytest.raises(PermissionError):
        get_billing_analysis_data(
            db=db_session,
            invoice_id=invoice.id,
            customer_id=customer.id + 999,
        )


def test_billing_analysis_rejects_missing_invoice(db_session):
    with pytest.raises(ValueError, match="Invoice not found"):
        get_billing_analysis_data(
            db=db_session,
            invoice_id=999999,
        )


def test_billing_analysis_does_not_modify_records(db_session):
    customer, invoice, payments, refunds = create_billing_records(
        db_session
    )

    original_invoice_status = invoice.status
    original_payment_statuses = [
        payment.status for payment in payments
    ]
    original_refund_statuses = [
        refund.status for refund in refunds
    ]

    get_billing_analysis_data(
        db=db_session,
        invoice_id=invoice.id,
    )

    db_session.refresh(invoice)

    for payment in payments:
        db_session.refresh(payment)

    for refund in refunds:
        db_session.refresh(refund)

    assert invoice.status == original_invoice_status

    assert [
        payment.status for payment in payments
    ] == original_payment_statuses

    assert [
        refund.status for refund in refunds
    ] == original_refund_statuses
