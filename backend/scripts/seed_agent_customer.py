
from datetime import date, datetime, timezone
from decimal import Decimal
from uuid import uuid4

from sqlalchemy.exc import SQLAlchemyError

from app.db.database import SessionLocal
from app.models import Customer, Invoice, Payment
from app.utils.security import hash_password


# Local development test credentials.
# Change these before running.
TEST_EMAIL = "agent.test.customer@example.com"
TEST_PASSWORD = "AgentTest@2026"

db = SessionLocal()

try:
    existing = (
        db.query(Customer)
        .filter(Customer.email == TEST_EMAIL)
        .first()
    )

    if existing:
        raise ValueError(
            f"Test customer already exists: ID {existing.id}. "
            "No existing records were modified."
        )

    customer = Customer(
        customer_code=f"AGT-{uuid4().hex[:10].upper()}",
        name="Agent Test Customer",
        email=TEST_EMAIL,
        hashed_password=hash_password(TEST_PASSWORD),
        is_email_verified=True,
        plan="Standard",
        total_spent=Decimal("0.00"),
        status="Active",
    )

    db.add(customer)
    db.flush()

    invoice = Invoice(
        customer_id=customer.id,
        invoice_number=f"INV-AGENT-{uuid4().hex[:8].upper()}",
        invoice_date=date.today(),
        due_date=date.today(),
        subtotal=Decimal("500.00"),
        tax_amount=Decimal("90.00"),
        total_amount=Decimal("590.00"),
        status="Issued",
        notes="Local agent authorization test invoice",
    )

    db.add(invoice)
    db.flush()

    payment = Payment(
        invoice_id=invoice.id,
        amount=Decimal("200.00"),
        payment_method="UPI",
        payment_reference=f"AGENT-TEST-{uuid4().hex[:12].upper()}",
        payment_date=datetime.now(timezone.utc),
        status="Successful",
        notes="Local agent authorization test payment",
    )

    db.add(payment)
    db.commit()

    print("\nTest data created successfully!")
    print("--------------------------------")
    print(f"Customer ID : {customer.id}")
    print(f"Email       : {customer.email}")
    print(f"Invoice ID  : {invoice.id}")
    print(f"Payment ID  : {payment.id}")
    print(f"Password    : {TEST_PASSWORD}")
    print("--------------------------------")

except Exception:
    db.rollback()
    raise

finally:
    db.close()
