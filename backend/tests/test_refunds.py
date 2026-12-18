import pytest
from app.models import Invoice, Payment
from datetime import date, timedelta


def create_test_customer(client, headers):
    response = client.post(
        "/api/v1/customers/",
        json={
            "name": "Refund Test Customer",
            "email": "refund.customer@test.com",
            "plan": "Premium",
        },
        headers=headers,
    )

    assert response.status_code == 201
    return response.json()["data"]


def create_test_invoice(client, headers):
    customer = create_test_customer(client, headers)

    today = date.today()

    response = client.post(
        "/api/v1/invoices/",
        json={
            "customer_id": customer["id"],
            "invoice_date": today.isoformat(),
            "due_date": (today + timedelta(days=30)).isoformat(),
            "notes": "Refund API test",
            "items": [
                {
                    "description": "Refund Test Service",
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
    reference=None,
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


def create_successful_payment(
    client,
    headers,
    invoice_id,
    amount="500.00",
    reference=None,
):
    response = create_test_payment(
        client=client,
        headers=headers,
        invoice_id=invoice_id,
        amount=amount,
        reference=reference,
    )

    assert response.status_code == 201
    return response.json()["data"]


def create_test_refund(
    client,
    headers,
    payment_id,
    amount="200.00",
    reference=None,
):
    return client.post(
        "/api/v1/refunds/",
        json={
            "payment_id": payment_id,
            "amount": amount,
            "refund_reference": reference,
            "refund_reason": "Customer refund request",
            "notes": "Refund API test",
        },
        headers=headers,
    )


def update_test_refund_status(
    client,
    headers,
    refund_id,
    new_status="Successful",
):
    return client.patch(
        f"/api/v1/refunds/{refund_id}/status",
        json={"status": new_status},
        headers=headers,
    )



@pytest.mark.parametrize("role", ["admin", "billing"])
def test_create_refund_success(
    client,
    authenticated_users,
    role,
):
    headers = authenticated_users[role]["headers"]

    invoice = create_issued_invoice(client, headers)

    payment = create_successful_payment(
        client,
        headers,
        invoice["id"],
    )

    response = create_test_refund(
        client,
        headers,
        payment["id"],
    )

    assert response.status_code == 201

    data = response.json()["data"]

    assert data["payment_id"] == payment["id"]
    assert data["amount"] == "200.00"
    assert data["refund_reason"] == "Customer refund request"
    assert data["status"] == "Pending"


def test_create_refund_without_reference(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]

    invoice = create_issued_invoice(client, headers)

    payment = create_successful_payment(
        client,
        headers,
        invoice["id"],
    )

    response = create_test_refund(
        client,
        headers,
        payment["id"],
    )

    assert response.status_code == 201
    assert response.json()["data"]["refund_reference"] is None


@pytest.mark.parametrize("amount", ["0.00", "-100.00"])
def test_create_refund_with_invalid_amount(
    client,
    authenticated_users,
    amount,
):
    headers = authenticated_users["admin"]["headers"]

    invoice = create_issued_invoice(client, headers)

    payment = create_successful_payment(
        client,
        headers,
        invoice["id"],
    )

    response = create_test_refund(
        client,
        headers,
        payment["id"],
        amount=amount,
    )

    assert response.status_code == 422


def test_reject_refund_exceeding_payment_amount(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]

    invoice = create_issued_invoice(client, headers)

    payment = create_successful_payment(
        client,
        headers,
        invoice["id"],
        amount="500.00",
    )

    response = create_test_refund(
        client,
        headers,
        payment["id"],
        amount="600.00",
    )

    assert response.status_code == 400
    assert response.json()["message"] == (
        "Refund amount exceeds the remaining refundable balance "
        "of 500.00"
    )


def test_reject_refund_when_no_refundable_balance_remains(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]

    invoice = create_issued_invoice(client, headers)

    payment = create_successful_payment(
        client,
        headers,
        invoice["id"],
        amount="500.00",
    )

    first_refund = create_test_refund(
        client,
        headers,
        payment["id"],
        amount="500.00",
    )

    assert first_refund.status_code == 201

    second_refund = create_test_refund(
        client,
        headers,
        payment["id"],
        amount="1.00",
    )

    assert second_refund.status_code == 400
    assert second_refund.json()["message"] == (
        "This payment has no remaining refundable balance"
    )


def test_multiple_partial_refunds(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]

    invoice = create_issued_invoice(client, headers)

    payment = create_successful_payment(
        client,
        headers,
        invoice["id"],
        amount="500.00",
    )

    first_refund = create_test_refund(
        client,
        headers,
        payment["id"],
        amount="200.00",
    )

    second_refund = create_test_refund(
        client,
        headers,
        payment["id"],
        amount="300.00",
    )

    assert first_refund.status_code == 201
    assert second_refund.status_code == 201


def test_failed_refund_releases_reserved_balance(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]

    invoice = create_issued_invoice(client, headers)

    payment = create_successful_payment(
        client,
        headers,
        invoice["id"],
        amount="500.00",
    )

    first_refund = create_test_refund(
        client,
        headers,
        payment["id"],
        amount="300.00",
    )

    assert first_refund.status_code == 201

    refund_id = first_refund.json()["data"]["id"]

    failed_refund = update_test_refund_status(
        client,
        headers,
        refund_id,
        "Failed",
    )

    assert failed_refund.status_code == 200

    second_refund = create_test_refund(
        client,
        headers,
        payment["id"],
        amount="300.00",
    )

    assert second_refund.status_code == 201


def test_reject_refund_for_unsuccessful_payment(
    client,
    authenticated_users,
    db_session,
):
    headers = authenticated_users["admin"]["headers"]

    invoice = create_issued_invoice(client, headers)

    payment = create_successful_payment(
        client,
        headers,
        invoice["id"],
    )

    db_payment = (
        db_session.query(Payment)
        .filter(Payment.id == payment["id"])
        .first()
    )

    db_payment.status = "Failed"
    db_session.flush()

    response = create_test_refund(
        client,
        headers,
        payment["id"],
    )

    assert response.status_code == 400
    assert response.json()["message"] == (
        "Refunds can only be created for successful payments"
    )


def test_reject_duplicate_refund_reference(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]

    invoice = create_issued_invoice(client, headers)

    payment = create_successful_payment(
        client,
        headers,
        invoice["id"],
    )

    first_refund = create_test_refund(
        client,
        headers,
        payment["id"],
        amount="100.00",
        reference="REF-DUPLICATE-001",
    )

    assert first_refund.status_code == 201

    duplicate_refund = create_test_refund(
        client,
        headers,
        payment["id"],
        amount="100.00",
        reference="REF-DUPLICATE-001",
    )

    assert duplicate_refund.status_code == 409
    assert duplicate_refund.json()["message"] == (
        "Refund reference already exists"
    )


def test_create_refund_for_nonexistent_payment(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]

    response = create_test_refund(
        client,
        headers,
        payment_id=99999,
    )

    assert response.status_code == 404


def test_update_refund_to_successful(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]

    invoice = create_issued_invoice(client, headers)

    payment = create_successful_payment(
        client,
        headers,
        invoice["id"],
    )

    refund = create_test_refund(
        client,
        headers,
        payment["id"],
    )

    assert refund.status_code == 201

    refund_id = refund.json()["data"]["id"]

    response = update_test_refund_status(
        client,
        headers,
        refund_id,
        "Successful",
    )

    assert response.status_code == 200
    assert response.json()["data"]["status"] == "Successful"


def test_update_refund_to_failed(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]

    invoice = create_issued_invoice(client, headers)

    payment = create_successful_payment(
        client,
        headers,
        invoice["id"],
    )

    refund = create_test_refund(
        client,
        headers,
        payment["id"],
    )

    assert refund.status_code == 201

    refund_id = refund.json()["data"]["id"]

    response = update_test_refund_status(
        client,
        headers,
        refund_id,
        "Failed",
    )

    assert response.status_code == 200
    assert response.json()["data"]["status"] == "Failed"


def test_cannot_update_processed_refund(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]

    invoice = create_issued_invoice(client, headers)

    payment = create_successful_payment(
        client,
        headers,
        invoice["id"],
    )

    refund = create_test_refund(
        client,
        headers,
        payment["id"],
    )

    assert refund.status_code == 201

    refund_id = refund.json()["data"]["id"]

    first_update = update_test_refund_status(
        client,
        headers,
        refund_id,
        "Successful",
    )

    assert first_update.status_code == 200

    second_update = update_test_refund_status(
        client,
        headers,
        refund_id,
        "Failed",
    )

    assert second_update.status_code == 400
    assert second_update.json()["message"] == (
        "Only pending refunds can be updated"
    )


def test_reject_invalid_refund_status(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]

    response = client.patch(
        "/api/v1/refunds/1/status",
        json={"status": "Pending"},
        headers=headers,
    )

    assert response.status_code == 422


def test_update_nonexistent_refund(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]

    response = update_test_refund_status(
        client,
        headers,
        refund_id=99999,
        new_status="Successful",
    )

    assert response.status_code == 404


def test_successful_refund_reduces_invoice_net_paid(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]

    invoice = create_issued_invoice(client, headers)

    payment = create_successful_payment(
        client,
        headers,
        invoice["id"],
        amount="500.00",
    )

    refund = create_test_refund(
        client,
        headers,
        payment["id"],
        amount="200.00",
    )

    assert refund.status_code == 201

    refund_id = refund.json()["data"]["id"]

    update_response = update_test_refund_status(
        client,
        headers,
        refund_id,
        "Successful",
    )

    assert update_response.status_code == 200

    summary_response = client.get(
        f"/api/v1/payments/invoice/{invoice['id']}/summary",
        headers=headers,
    )

    assert summary_response.status_code == 200

    data = summary_response.json()["data"]

    assert data["total_paid"] == "300.00"
    assert data["outstanding_balance"] == "880.00"


def test_failed_refund_does_not_reduce_invoice_net_paid(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]

    invoice = create_issued_invoice(client, headers)

    payment = create_successful_payment(
        client,
        headers,
        invoice["id"],
        amount="500.00",
    )

    refund = create_test_refund(
        client,
        headers,
        payment["id"],
        amount="200.00",
    )

    assert refund.status_code == 201

    refund_id = refund.json()["data"]["id"]

    update_response = update_test_refund_status(
        client,
        headers,
        refund_id,
        "Failed",
    )

    assert update_response.status_code == 200

    summary_response = client.get(
        f"/api/v1/payments/invoice/{invoice['id']}/summary",
        headers=headers,
    )

    assert summary_response.status_code == 200

    data = summary_response.json()["data"]

    assert data["total_paid"] == "500.00"
    assert data["outstanding_balance"] == "680.00"


def test_pending_refund_does_not_reduce_invoice_net_paid(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]

    invoice = create_issued_invoice(client, headers)

    payment = create_successful_payment(
        client,
        headers,
        invoice["id"],
        amount="500.00",
    )

    refund = create_test_refund(
        client,
        headers,
        payment["id"],
        amount="200.00",
    )

    assert refund.status_code == 201

    summary_response = client.get(
        f"/api/v1/payments/invoice/{invoice['id']}/summary",
        headers=headers,
    )

    assert summary_response.status_code == 200

    data = summary_response.json()["data"]

    assert data["total_paid"] == "500.00"
    assert data["outstanding_balance"] == "680.00"


def test_successful_refund_updates_invoice_status(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]

    invoice = create_issued_invoice(client, headers)

    payment = create_successful_payment(
        client,
        headers,
        invoice["id"],
        amount="500.00",
    )

    refund = create_test_refund(
        client,
        headers,
        payment["id"],
        amount="200.00",
    )

    assert refund.status_code == 201

    refund_id = refund.json()["data"]["id"]

    update_response = update_test_refund_status(
        client,
        headers,
        refund_id,
        "Successful",
    )

    assert update_response.status_code == 200

    invoice_response = client.get(
        f"/api/v1/invoices/{invoice['id']}",
        headers=headers,
    )

    assert invoice_response.status_code == 200
    assert invoice_response.json()["data"]["status"] == "Partially Paid"


def test_full_successful_refund_resets_invoice_status(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]

    invoice = create_issued_invoice(client, headers)

    payment = create_successful_payment(
        client,
        headers,
        invoice["id"],
        amount="1180.00",
    )

    refund = create_test_refund(
        client,
        headers,
        payment["id"],
        amount="1180.00",
    )

    assert refund.status_code == 201

    refund_id = refund.json()["data"]["id"]

    update_response = update_test_refund_status(
        client,
        headers,
        refund_id,
        "Successful",
    )

    assert update_response.status_code == 200

    invoice_response = client.get(
        f"/api/v1/invoices/{invoice['id']}",
        headers=headers,
    )

    assert invoice_response.status_code == 200
    assert invoice_response.json()["data"]["status"] == "Issued"


def test_get_refund_by_id(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]

    invoice = create_issued_invoice(client, headers)

    payment = create_successful_payment(
        client,
        headers,
        invoice["id"],
    )

    refund = create_test_refund(
        client,
        headers,
        payment["id"],
    )

    assert refund.status_code == 201

    refund_id = refund.json()["data"]["id"]

    response = client.get(
        f"/api/v1/refunds/{refund_id}",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["data"]["id"] == refund_id


def test_get_nonexistent_refund(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]

    response = client.get(
        "/api/v1/refunds/99999",
        headers=headers,
    )

    assert response.status_code == 404


def test_list_refunds(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]

    invoice = create_issued_invoice(client, headers)

    payment = create_successful_payment(
        client,
        headers,
        invoice["id"],
    )

    refund = create_test_refund(
        client,
        headers,
        payment["id"],
    )

    assert refund.status_code == 201

    response = client.get(
        "/api/v1/refunds/",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()["data"]

    assert len(data["items"]) == 1
    assert "pagination" in data


def test_filter_refunds_by_status(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]

    invoice = create_issued_invoice(client, headers)

    payment = create_successful_payment(
        client,
        headers,
        invoice["id"],
    )

    refund = create_test_refund(
        client,
        headers,
        payment["id"],
    )

    assert refund.status_code == 201

    response = update_test_refund_status(
        client,
        headers,
        refund.json()["data"]["id"],
        "Successful",
    )

    assert response.status_code == 200

    list_response = client.get(
        "/api/v1/refunds/?status=Successful",
        headers=headers,
    )

    assert list_response.status_code == 200

    items = list_response.json()["data"]["items"]

    assert len(items) == 1
    assert items[0]["status"] == "Successful"


def test_get_payment_refund_history(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]

    invoice = create_issued_invoice(client, headers)

    payment = create_successful_payment(
        client,
        headers,
        invoice["id"],
    )

    refund = create_test_refund(
        client,
        headers,
        payment["id"],
    )

    assert refund.status_code == 201

    response = client.get(
        f"/api/v1/refunds/payment/{payment['id']}",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()["data"]

    assert len(data["items"]) == 1
    assert data["items"][0]["payment_id"] == payment["id"]


def test_get_refunds_for_nonexistent_payment(
    client,
    authenticated_users,
):
    headers = authenticated_users["admin"]["headers"]

    response = client.get(
        "/api/v1/refunds/payment/99999",
        headers=headers,
    )

    assert response.status_code == 404


def test_support_staff_cannot_create_refund(
    client,
    authenticated_users,
):
    admin_headers = authenticated_users["admin"]["headers"]
    support_headers = authenticated_users["support"]["headers"]

    invoice = create_issued_invoice(client, admin_headers)

    payment = create_successful_payment(
        client,
        admin_headers,
        invoice["id"],
    )

    response = create_test_refund(
        client,
        support_headers,
        payment["id"],
    )

    assert response.status_code == 403


def test_support_staff_cannot_update_refund(
    client,
    authenticated_users,
):
    admin_headers = authenticated_users["admin"]["headers"]
    support_headers = authenticated_users["support"]["headers"]

    invoice = create_issued_invoice(client, admin_headers)

    payment = create_successful_payment(
        client,
        admin_headers,
        invoice["id"],
    )

    refund = create_test_refund(
        client,
        admin_headers,
        payment["id"],
    )

    assert refund.status_code == 201

    response = update_test_refund_status(
        client,
        support_headers,
        refund.json()["data"]["id"],
        "Successful",
    )

    assert response.status_code == 403


@pytest.mark.parametrize("role", ["admin", "billing", "support"])
def test_all_roles_can_list_refunds(
    client,
    authenticated_users,
    role,
):
    headers = authenticated_users[role]["headers"]

    response = client.get(
        "/api/v1/refunds/",
        headers=headers,
    )

    assert response.status_code == 200


@pytest.mark.parametrize("role", ["admin", "billing", "support"])
def test_all_roles_can_get_refund(
    client,
    authenticated_users,
    role,
):
    admin_headers = authenticated_users["admin"]["headers"]
    role_headers = authenticated_users[role]["headers"]

    invoice = create_issued_invoice(client, admin_headers)

    payment = create_successful_payment(
        client,
        admin_headers,
        invoice["id"],
    )

    refund = create_test_refund(
        client,
        admin_headers,
        payment["id"],
    )

    assert refund.status_code == 201

    refund_id = refund.json()["data"]["id"]

    response = client.get(
        f"/api/v1/refunds/{refund_id}",
        headers=role_headers,
    )

    assert response.status_code == 200
    assert response.json()["data"]["id"] == refund_id
