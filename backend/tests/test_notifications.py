import pytest
from datetime import date, datetime, timezone
from decimal import Decimal
from app.models import (
    Customer,
    Notification,
    Invoice,
    Payment,
    Dispute,
)
from app.services.notification_service import (
    create_notification,
    retry_notification,
)


def create_test_customer(db_session):
    """Create and return a customer for notification tests."""
    customer = Customer(
        customer_code="CUS-1001",
        name="Test Customer",
        email="customer@test.com",
        plan="Premium",
    )

    db_session.add(customer)
    db_session.flush()

    return customer


def create_test_notification(db_session, customer, notification_status="Sent"):
    """Create a notification directly for API integration tests."""
    notification = Notification(
        customer_id=customer.id,
        notification_type="Invoice Issued",
        channel="Email",
        recipient=customer.email,
        subject="Invoice notification",
        message="Your invoice is ready.",
        status=notification_status,
        retry_count=0,
    )

    db_session.add(notification)
    db_session.flush()

    return notification



def create_second_test_customer(db_session):
    """Create a second customer for ownership validation tests."""
    customer = Customer(
        customer_code="CUS-1002",
        name="Second Test Customer",
        email="second@test.com",
        plan="Basic",
    )
    db_session.add(customer)
    db_session.flush()
    return customer


def create_test_invoice(db_session, customer, invoice_number):
    """Create an invoice for the supplied customer."""
    invoice = Invoice(
        customer_id=customer.id,
        invoice_number=invoice_number,
        invoice_date=date.today(),
        due_date=date.today(),
        subtotal=Decimal("100.00"),
        tax_amount=Decimal("0.00"),
        total_amount=Decimal("100.00"),
        status="Issued",
    )
    db_session.add(invoice)
    db_session.flush()
    return invoice


def create_test_payment(db_session, invoice, payment_reference):
    """Create a payment for the supplied invoice."""
    payment = Payment(
        invoice_id=invoice.id,
        amount=Decimal("100.00"),
        payment_method="Card",
        payment_reference=payment_reference,
        payment_date=datetime.now(timezone.utc),
        status="Successful",
    )
    db_session.add(payment)
    db_session.flush()
    return payment


def create_test_dispute(db_session, invoice):
    """Create a dispute associated with the supplied invoice."""
    dispute = Dispute(
        invoice_id=invoice.id,
        dispute_type="Incorrect Amount",
        description="The invoice amount is incorrect.",
        disputed_amount=Decimal("50.00"),
        status="Open",
    )
    db_session.add(dispute)
    db_session.flush()
    return dispute



def test_create_notification_success(db_session, monkeypatch):
    """A notification should be saved and marked Sent when email succeeds."""
    customer = create_test_customer(db_session)

    def mock_send_email(**kwargs):
        return True

    monkeypatch.setattr(
        "app.services.notification_service.send_email",
        mock_send_email,
    )

    notification = create_notification(
        db=db_session,
        customer_id=customer.id,
        notification_type="Invoice Issued",
        subject="Your invoice has been issued",
        message="Your invoice is ready.",
    )

    assert notification.id is not None
    assert notification.customer_id == customer.id
    assert notification.recipient == customer.email
    assert notification.channel == "Email"
    assert notification.status == "Sent"
    assert notification.sent_at is not None
    assert notification.error_message is None

    saved_notification = db_session.query(Notification).filter(
        Notification.id == notification.id
    ).first()

    assert saved_notification is not None
    assert saved_notification.status == "Sent"


def test_create_notification_email_failure(db_session, monkeypatch):
    """A notification should remain saved with Failed status when email fails."""
    customer = create_test_customer(db_session)

    def mock_send_email(**kwargs):
        raise RuntimeError("SMTP connection failed")

    monkeypatch.setattr(
        "app.services.notification_service.send_email",
        mock_send_email,
    )

    notification = create_notification(
        db=db_session,
        customer_id=customer.id,
        notification_type="Payment Successful",
        subject="Payment confirmation",
        message="Your payment was successful.",
    )

    assert notification.id is not None
    assert notification.status == "Failed"
    assert notification.sent_at is None
    assert notification.error_message == "SMTP connection failed"

    saved_notification = db_session.query(Notification).filter(
        Notification.id == notification.id
    ).first()

    assert saved_notification is not None
    assert saved_notification.status == "Failed"


def test_create_notification_invalid_customer(db_session, monkeypatch):
    """Creating a notification for a nonexistent customer should fail."""

    def mock_send_email(**kwargs):
        return True

    monkeypatch.setattr(
        "app.services.notification_service.send_email",
        mock_send_email,
    )

    with pytest.raises(ValueError, match="Customer not found"):
        create_notification(
            db=db_session,
            customer_id=99999,
            notification_type="Invoice Issued",
            subject="Invoice notification",
            message="Your invoice is ready.",
        )


def test_retry_notification_success(db_session, monkeypatch):
    """A failed notification should become Sent after a successful retry."""
    customer = create_test_customer(db_session)

    def mock_send_email_failure(**kwargs):
        raise RuntimeError("SMTP connection failed")

    monkeypatch.setattr(
        "app.services.notification_service.send_email",
        mock_send_email_failure,
    )

    notification = create_notification(
        db=db_session,
        customer_id=customer.id,
        notification_type="Invoice Issued",
        subject="Invoice notification",
        message="Your invoice is ready.",
    )

    assert notification.status == "Failed"
    assert notification.retry_count == 0

    def mock_send_email_success(**kwargs):
        return True

    monkeypatch.setattr(
        "app.services.notification_service.send_email",
        mock_send_email_success,
    )

    retried_notification = retry_notification(
        db=db_session,
        notification_id=notification.id,
    )

    assert retried_notification.status == "Sent"
    assert retried_notification.retry_count == 1
    assert retried_notification.sent_at is not None
    assert retried_notification.error_message is None


def test_retry_notification_max_retries_exceeded(db_session):
    """Retrying should fail when the maximum retry count is reached."""
    customer = create_test_customer(db_session)

    notification = Notification(
        customer_id=customer.id,
        notification_type="Invoice Issued",
        channel="Email",
        recipient=customer.email,
        subject="Invoice notification",
        message="Your invoice is ready.",
        status="Failed",
        retry_count=3,
    )

    db_session.add(notification)
    db_session.flush()

    with pytest.raises(
        ValueError,
        match="Maximum notification retries exceeded",
    ):
        retry_notification(
            db=db_session,
            notification_id=notification.id,
            max_retries=3,
        )



@pytest.mark.parametrize("role", ["admin", "billing"])
def test_create_notification_api_success(
    client,
    db_session,
    authenticated_users,
    monkeypatch,
    role,
):
    """Admin and Billing Staff can create notifications."""
    customer = create_test_customer(db_session)

    monkeypatch.setattr(
        "app.services.notification_service.send_email",
        lambda **kwargs: True,
    )

    response = client.post(
        "/api/v1/notifications/",
        json={
            "customer_id": customer.id,
            "notification_type": "Invoice Issued",
            "subject": "Your invoice has been issued",
            "message": "Your invoice is ready.",
        },
        headers=authenticated_users[role]["headers"],
    )

    assert response.status_code == 201

    data = response.json()["data"]

    assert data["customer_id"] == customer.id
    assert data["notification_type"] == "Invoice Issued"
    assert data["status"] == "Sent"


def test_support_staff_cannot_create_notification(
    client,
    db_session,
    authenticated_users,
):
    """Support Staff cannot create notifications."""
    customer = create_test_customer(db_session)

    response = client.post(
        "/api/v1/notifications/",
        json={
            "customer_id": customer.id,
            "notification_type": "Invoice Issued",
            "subject": "Invoice notification",
            "message": "Your invoice is ready.",
        },
        headers=authenticated_users["support"]["headers"],
    )

    assert response.status_code == 403


@pytest.mark.parametrize(
    "role",
    ["admin", "billing", "support"],
)
def test_notification_read_access_for_all_roles(
    client,
    db_session,
    authenticated_users,
    role,
):
    """All three roles can list and retrieve notifications."""
    customer = create_test_customer(db_session)

    notification = create_test_notification(
        db_session=db_session,
        customer=customer,
    )

    headers = authenticated_users[role]["headers"]

    list_response = client.get(
        "/api/v1/notifications/",
        headers=headers,
    )

    assert list_response.status_code == 200

    items = list_response.json()["data"]["items"]

    assert any(
        item["id"] == notification.id
        for item in items
    )

    detail_response = client.get(
        f"/api/v1/notifications/{notification.id}",
        headers=headers,
    )

    assert detail_response.status_code == 200

    detail_data = detail_response.json()["data"]

    assert detail_data["id"] == notification.id
    assert detail_data["customer_id"] == customer.id


@pytest.mark.parametrize("role", ["admin", "billing"])
def test_retry_notification_api_success(
    client,
    db_session,
    authenticated_users,
    monkeypatch,
    role,
):
    """Admin and Billing Staff can retry failed notifications."""
    customer = create_test_customer(db_session)

    notification = create_test_notification(
        db_session=db_session,
        customer=customer,
        notification_status="Failed",
    )

    monkeypatch.setattr(
        "app.services.notification_service.send_email",
        lambda **kwargs: True,
    )

    response = client.post(
        f"/api/v1/notifications/{notification.id}/retry",
        headers=authenticated_users[role]["headers"],
    )

    assert response.status_code == 200

    data = response.json()["data"]

    assert data["id"] == notification.id
    assert data["status"] == "Sent"
    assert data["retry_count"] == 1


def test_support_staff_cannot_retry_notification(
    client,
    db_session,
    authenticated_users,
):
    """Support Staff cannot retry failed notifications."""
    customer = create_test_customer(db_session)

    notification = create_test_notification(
        db_session=db_session,
        customer=customer,
        notification_status="Failed",
    )

    response = client.post(
        f"/api/v1/notifications/{notification.id}/retry",
        headers=authenticated_users["support"]["headers"],
    )

    assert response.status_code == 403



def test_notification_rejects_invoice_from_another_customer(
    db_session,
    monkeypatch,
):
    customer_a = create_test_customer(db_session)
    customer_b = create_second_test_customer(db_session)

    invoice_b = create_test_invoice(
        db_session,
        customer_b,
        "INV-TEST-1002",
    )

    monkeypatch.setattr(
        "app.services.notification_service.send_email",
        lambda **kwargs: pytest.fail("Email should not be sent"),
    )

    with pytest.raises(
        ValueError,
        match="Invoice does not belong to this customer",
    ):
        create_notification(
            db=db_session,
            customer_id=customer_a.id,
            notification_type="Invoice Issued",
            subject="Invoice notification",
            message="Your invoice is ready.",
            invoice_id=invoice_b.id,
        )

    assert db_session.query(Notification).count() == 0


def test_notification_rejects_payment_from_another_customer(
    db_session,
    monkeypatch,
):
    customer_a = create_test_customer(db_session)
    customer_b = create_second_test_customer(db_session)

    invoice_b = create_test_invoice(
        db_session,
        customer_b,
        "INV-TEST-1003",
    )

    payment_b = create_test_payment(
        db_session,
        invoice_b,
        "PAY-TEST-1003",
    )

    monkeypatch.setattr(
        "app.services.notification_service.send_email",
        lambda **kwargs: pytest.fail("Email should not be sent"),
    )

    with pytest.raises(
        ValueError,
        match="Payment does not belong to this customer",
    ):
        create_notification(
            db=db_session,
            customer_id=customer_a.id,
            notification_type="Payment Successful",
            subject="Payment notification",
            message="Your payment was successful.",
            payment_id=payment_b.id,
        )

    assert db_session.query(Notification).count() == 0


def test_notification_rejects_payment_from_different_invoice(
    db_session,
    monkeypatch,
):
    customer = create_test_customer(db_session)

    invoice_a = create_test_invoice(
        db_session,
        customer,
        "INV-TEST-1004",
    )

    invoice_b = create_test_invoice(
        db_session,
        customer,
        "INV-TEST-1005",
    )

    payment_b = create_test_payment(
        db_session,
        invoice_b,
        "PAY-TEST-1005",
    )

    monkeypatch.setattr(
        "app.services.notification_service.send_email",
        lambda **kwargs: pytest.fail("Email should not be sent"),
    )

    with pytest.raises(
        ValueError,
        match="Payment does not belong to the specified invoice",
    ):
        create_notification(
            db=db_session,
            customer_id=customer.id,
            notification_type="Payment Successful",
            subject="Payment notification",
            message="Your payment was successful.",
            invoice_id=invoice_a.id,
            payment_id=payment_b.id,
        )

    assert db_session.query(Notification).count() == 0


def test_notification_rejects_dispute_from_another_customer(
    db_session,
    monkeypatch,
):
    customer_a = create_test_customer(db_session)
    customer_b = create_second_test_customer(db_session)

    invoice_b = create_test_invoice(
        db_session,
        customer_b,
        "INV-TEST-1006",
    )

    dispute_b = create_test_dispute(
        db_session,
        invoice_b,
    )

    monkeypatch.setattr(
        "app.services.notification_service.send_email",
        lambda **kwargs: pytest.fail("Email should not be sent"),
    )

    with pytest.raises(
        ValueError,
        match="Invoice does not belong to this customer",
    ):
        create_notification(
            db=db_session,
            customer_id=customer_a.id,
            notification_type="Dispute Created",
            subject="Dispute notification",
            message="Your dispute has been created.",
            dispute_id=dispute_b.id,
        )

    assert db_session.query(Notification).count() == 0


@pytest.mark.parametrize(
    ("reference_field", "expected_error"),
    [
        ("invoice_id", "Invoice not found"),
        ("payment_id", "Payment not found"),
        ("dispute_id", "Dispute not found"),
    ],
)
def test_notification_rejects_nonexistent_references(
    db_session,
    monkeypatch,
    reference_field,
    expected_error,
):
    customer = create_test_customer(db_session)

    monkeypatch.setattr(
        "app.services.notification_service.send_email",
        lambda **kwargs: pytest.fail("Email should not be sent"),
    )

    with pytest.raises(ValueError, match=expected_error):
        create_notification(
            db=db_session,
            customer_id=customer.id,
            notification_type="Test Notification",
            subject="Test notification",
            message="Testing invalid references.",
            **{reference_field: 99999},
        )

    assert db_session.query(Notification).count() == 0
