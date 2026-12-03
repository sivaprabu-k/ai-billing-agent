import type { InvoiceItem, InvoiceItemCreate } from "./invoiceItem";

export type InvoiceStatus =
  | "Draft"
  | "Issued"
  | "Paid"
  | "Partially Paid"
  | "Overdue"
  | "Cancelled";

export interface Invoice {
  id: number;
  customer_id: number;
  customer_name: string;
  invoice_number: string;
  invoice_date: string;
  due_date: string | null;
  subtotal: string | number;
  tax_amount: string | number;
  total_amount: string | number;
  status: InvoiceStatus;
  notes: string | null;
  items: InvoiceItem[];
}

export interface InvoiceCreate {
  customer_id: number;
  invoice_date: string;
  due_date?: string | null;
  notes?: string | null;
  items: InvoiceItemCreate[];
}

export interface InvoiceUpdate {
  due_date?: string | null;
  notes?: string | null;
}

export interface InvoicePagination {
  page: number;
  limit: number;
  total_items: number;
  total_pages: number;
  has_next: boolean;
  has_previous: boolean;
}

export interface InvoiceListResponse {
  items: Invoice[];
  pagination: InvoicePagination;
}
