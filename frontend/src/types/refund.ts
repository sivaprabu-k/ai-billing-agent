export type RefundStatus = "Pending" | "Successful" | "Failed";

export interface Refund {
  id: number;
  payment_id: number;
  amount: string | number;
  refund_reference: string | null;
  refund_reason: string;
  refund_date: string;
  status: RefundStatus;
  notes: string | null;
}

export interface RefundCreate {
  payment_id: number;
  amount: number;
  refund_reference?: string | null;
  refund_reason: string;
  refund_date?: string;
  notes?: string | null;
}

export interface RefundStatusUpdate {
  status: "Successful" | "Failed";
}

export interface RefundPagination {
  page: number;
  limit: number;
  total_items: number;
  total_pages: number;
  has_next: boolean;
  has_previous: boolean;
}

export interface RefundListResponse {
  items: Refund[];
  pagination: RefundPagination;
}

export interface RefundQueryParams {
  page?: number;
  limit?: number;
  search?: string;
  status?: string;
}
