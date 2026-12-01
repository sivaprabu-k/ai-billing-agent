import pytest
from app.models import Invoice

def create_test_customer(client, headers):
    response = client.post(
        "/api/v1/customers/",
        json={
            "name": "Payment Test Customer",
            "email": "payment.customer@test.com",
            "plan": "Premium",
        },
        headers=headers,
    )

    assert response.status_code == 201
    return response.json()["data"]


def create_test_invoice(client, headers, customer_id=None):
    if customer_id is None:
        customer = create_test_customer(client, headers)
        customer_id = customer["id"]

    response = client.post(
        "/api/v1/invoices/",
        json={
            "customer_id": customer_id,
            "invoice_date": "2026-11-27",
            "due_date": "2026-12-15",
            "notes": "Payment API test",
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


def create_test_payment(
    client,
    headers,
    invoice_id,
    amount="500.00",
    reference="PAY-TEST-001",
):
    return client.post(
        "/api/v1/payments/",
        json={
            "invoice_id": invoice_id,
            "amount": amount,
            "payment_method": "UPI",
            "payment_reference": reference,
        },
        headers=headers,
    )


@pytest.mark.parametrize("role", ["admin", "billing"])
def test_record_payment_success(client, authenticated_users, role):
    headers = authenticated_users[role]["headers"]

    invoice = create_issued_invoice(client, headers)

    response = create_test_payment(
        client,
        headers,
        invoice["id"],
    )

    assert response.status_code == 201
    data = response.json()["data"]
    assert data["invoice_id"] == invoice["id"]
    assert data["amount"] == "500.00"
    assert data["payment_method"] == "UPI"
    assert data["payment_reference"] == "PAY-TEST-001"
    assert data["status"] == "Successful"


def test_record_partial_payment_updates_invoice_status(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]
    invoice = create_issued_invoice(client, headers)
    response = create_test_payment(
        client,
        headers,
        invoice["id"],
        amount="500.00",
    )

    assert response.status_code == 201
    invoice_response = client.get(
        f"/api/v1/invoices/{invoice['id']}",
        headers=headers,
    )
    assert invoice_response.status_code == 200
    assert invoice_response.json()["data"]["status"] == "Partially Paid"


def test_multiple_partial_payments_complete_invoice(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]
    invoice = create_issued_invoice(client, headers)
    first_payment = create_test_payment(
        client,
        headers,
        invoice["id"],
        amount="500.00",
        reference="PAY-PARTIAL-001",
    )
    assert first_payment.status_code == 201
    second_payment = create_test_payment(
        client,
        headers,
        invoice["id"],
        amount="680.00",
        reference="PAY-PARTIAL-002",
    )

    assert second_payment.status_code == 201
    invoice_response = client.get(
        f"/api/v1/invoices/{invoice['id']}",
        headers=headers,
    )
    assert invoice_response.status_code == 200
    assert invoice_response.json()["data"]["status"] == "Paid"


def test_full_payment_updates_invoice_status(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]
    invoice = create_issued_invoice(client, headers)
    response = create_test_payment(
        client,
        headers,
        invoice["id"],
        amount="1180.00",
    )
    assert response.status_code == 201
    invoice_response = client.get(
        f"/api/v1/invoices/{invoice['id']}",
        headers=headers,
    )

    assert invoice_response.status_code == 200
    assert invoice_response.json()["data"]["status"] == "Paid"


@pytest.mark.parametrize("amount", ["0.00", "-100.00"])
def test_record_payment_with_invalid_amount(
    client,
    authenticated_users,
    amount,
):
    headers = authenticated_users["admin"]["headers"]
    invoice = create_issued_invoice(client, headers)
    response = create_test_payment(
        client,
        headers,
        invoice["id"],
        amount=amount,
    )
    assert response.status_code == 422


def test_reject_payment_exceeding_outstanding_balance(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]
    invoice = create_issued_invoice(client, headers)
    response = create_test_payment(
        client,
        headers,
        invoice["id"],
        amount="1200.00",
    )

    assert response.status_code == 400
    assert response.json()["message"] == (
        "Payment amount exceeds the outstanding balance of 1180.00"
    )


def test_reject_duplicate_payment_reference(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]
    invoice = create_issued_invoice(client, headers)
    first_payment = create_test_payment(
        client,
        headers,
        invoice["id"],
        amount="500.00",
        reference="PAY-DUPLICATE-001",
    )
    assert first_payment.status_code == 201
    duplicate_payment = create_test_payment(
        client,
        headers,
        invoice["id"],
        amount="100.00",
        reference="PAY-DUPLICATE-001",
    )
    assert duplicate_payment.status_code == 409
    assert duplicate_payment.json()["message"] == (
        "Payment reference already exists"
    )


@pytest.mark.parametrize(
    "invoice_status",
    ["Draft", "Paid", "Cancelled"],
)
def test_cannot_record_payment_for_invalid_invoice_status(
    client,
    authenticated_users,
    db_session,
    invoice_status,
):
    headers = authenticated_users["admin"]["headers"]
    invoice = create_test_invoice(client, headers)
    db_invoice = db_session.query(Invoice).filter(
        Invoice.id == invoice["id"]
    ).first()

    db_invoice.status = invoice_status
    db_session.flush()

    response = create_test_payment(
        client,
        headers,
        invoice["id"],
    )

    assert response.status_code == 400


def test_record_payment_for_nonexistent_invoice(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]
    response = create_test_payment(
        client,
        headers,
        invoice_id=99999,
    )
    assert response.status_code == 404


def test_get_payment_by_id(client, authenticated_users):
    headers = authenticated_users["admin"]["headers"]

    invoice = create_issued_invoice(client, headers)

    payment_response = create_test_payment(
        client,
        headers,
        invoice["id"],
    )
    assert payment_response.status_code == 201
    payment_id = payment_response.json()["data"]["id"]
    response = client.get(
        f"/api/v1/payments/{payment_id}",
        headers=headers,
    )
    assert response.status_code == 200
    assert response.json()["data"]["id"] == payment_id


def test_get_nonexistent_payment(client, authenticated_users):
    headers = authenticated_users["admin"]["headers"]
    response = client.get(
        "/api/v1/payments/99999",
        headers=headers,
    )

    assert response.status_code == 404


def test_list_payments_success(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]
    invoice = create_issued_invoice(client, headers)
    payment_response = create_test_payment(
        client,
        headers,
        invoice["id"],
    )

    assert payment_response.status_code == 201
    response = client.get(
        "/api/v1/payments/",
        headers=headers,
    )

    assert response.status_code == 200
    data = response.json()["data"]
    assert "items" in data
    assert "pagination" in data
    assert len(data["items"]) >= 1


def test_get_invoice_payment_history(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]
    invoice = create_issued_invoice(client, headers)
    payment_response = create_test_payment(
        client,
        headers,
        invoice["id"],
    )

    assert payment_response.status_code == 201
    response = client.get(
        f"/api/v1/payments/invoice/{invoice['id']}",
        headers=headers,
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert len(data["items"]) == 1
    assert data["items"][0]["invoice_id"] == invoice["id"]


def test_get_invoice_payment_summary(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]
    invoice = create_issued_invoice(client, headers)
    payment_response = create_test_payment(
        client,
        headers,
        invoice["id"],
        amount="500.00",
    )
    assert payment_response.status_code == 201
    response = client.get(
        f"/api/v1/payments/invoice/{invoice['id']}/summary",
        headers=headers,
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["invoice_id"] == invoice["id"]
    assert data["total_paid"] == "500.00"
    assert data["outstanding_balance"] == "680.00"


def test_get_payment_summary_for_nonexistent_invoice(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]
    response = client.get(
        "/api/v1/payments/invoice/99999/summary",
        headers=headers,
    )
    assert response.status_code == 404


def test_support_staff_cannot_record_payment(
    client,
    authenticated_users,
):
    admin_headers = authenticated_users["admin"]["headers"]
    support_headers = authenticated_users["support"]["headers"]
    invoice = create_issued_invoice(client, admin_headers)
    response = create_test_payment(
        client,
        support_headers,
        invoice["id"],
    )
    assert response.status_code == 403


@pytest.mark.parametrize("role", ["admin", "billing", "support"])
def test_all_roles_can_list_payments(
    client,
    authenticated_users,
    role,
):
    headers = authenticated_users[role]["headers"]
    response = client.get(
        "/api/v1/payments/",
        headers=headers,
    )
    assert response.status_code == 200
