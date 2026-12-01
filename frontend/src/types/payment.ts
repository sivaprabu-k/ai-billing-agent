export type PaymentStatus = "Successful" | "Failed" | "Pending";

export interface Payment {
  id: number;
  invoice_id: number;
  amount: string | number;
  payment_method: string;
  payment_reference: string | null;
  payment_date: string;
  status: PaymentStatus;
  notes: string | null;
}

export interface PaymentCreate {
  invoice_id: number;
  amount: number;
  payment_method: string;
  payment_reference?: string | null;
  payment_date?: string;
  notes?: string | null;
}

export interface PaymentSummary {
  invoice_id: number;
  total_paid: string | number;
  outstanding_balance: string | number;
}

export interface PaymentPagination {
  page: number;
  limit: number;
  total_items: number;
  total_pages: number;
  has_next: boolean;
  has_previous: boolean;
}

export interface PaymentListResponse {
  items: Payment[];
  pagination: PaymentPagination;
}
