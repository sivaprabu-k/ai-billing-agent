from decimal import Decimal
from datetime import date, datetime
from pydantic import BaseModel


class CustomerDashboardSummary(BaseModel):
    total_invoices: int
    paid_invoices: int
    pending_invoices: int
    total_amount_paid: Decimal
    outstanding_balance: Decimal
    total_disputes: int


class RecentInvoiceResponse(BaseModel):
    invoice_number: str
    invoice_date: date
    due_date: date
    total_amount: Decimal
    status: str


class RecentPaymentResponse(BaseModel):
    invoice_number: str
    amount: Decimal
    payment_method: str
    payment_date: datetime
    status: str


class CustomerDashboardResponse(BaseModel):
    summary: CustomerDashboardSummary
    recent_invoices: list[RecentInvoiceResponse]
    recent_payments: list[RecentPaymentResponse]