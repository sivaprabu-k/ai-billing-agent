export interface CustomerDashboardSummary {
  total_invoices: number;
  paid_invoices: number;
  pending_invoices: number;
  total_amount_paid: number | string;
  outstanding_balance: number | string;
  total_disputes: number;
}

export interface RecentInvoice {
  invoice_number: string;
  invoice_date: string;
  due_date: string;
  total_amount: number | string;
  status: string;
}

export interface RecentPayment {
  invoice_number: string;
  amount: number | string;
  payment_method: string;
  payment_date: string;
  status: string;
}

export interface CustomerDashboardResponse {
  summary: CustomerDashboardSummary;
  recent_invoices: RecentInvoice[];
  recent_payments: RecentPayment[];
}
