export type DisputeStatus =
  | "Open"
  | "Under Review"
  | "Resolved"
  | "Rejected";

export interface DisputeCustomer {
  id: number;
  customer_code: string;
  name: string;
  email: string;
}

export interface Dispute {
  id: number;
  invoice_id: number | null;
  payment_id: number | null;
  dispute_type: string;
  description: string;
  disputed_amount: string | number;
  status: DisputeStatus;
  resolution: string | null;
  resolved_by: number | null;
  resolved_at: string | null;
  created_at: string;
  updated_at: string;
  customer: DisputeCustomer | null;
}

export interface DisputeCreate {
  invoice_id?: number | null;
  payment_id?: number | null;
  dispute_type: string;
  description: string;
  disputed_amount: number;
}

export interface DisputeStatusUpdate {
  status: "Under Review";
  comment?: string | null;
}

export interface DisputeResolution {
  resolution: string;
}

export interface DisputeRejection {
  reason: string;
}

export interface DisputeCommentCreate {
  comment: string;
}

export interface DisputeUser {
  id: number;
  name: string;
  email: string;
  role: {
    id: number;
    name: string;
  };
}

export interface DisputeHistory {
  id: number;
  dispute_id: number;
  action: string;
  previous_status: DisputeStatus | null;
  new_status: DisputeStatus | null;
  changed_by: number;
  user: DisputeUser | null;
  comment: string | null;
  created_at: string;
  updated_at: string;
}

export interface DisputePagination {
  page: number;
  limit: number;
  total_items: number;
  total_pages: number;
  has_next: boolean;
  has_previous: boolean;
}

export interface DisputeListResponse {
  items: Dispute[];
  pagination: DisputePagination;
}

export interface DisputeHistoryListResponse {
  items: DisputeHistory[];
  pagination: DisputePagination;
}

export interface DisputeQueryParams {
  page?: number;
  limit?: number;
  search?: string;
  status?: DisputeStatus;
  invoice_id?: number;
  payment_id?: number;
}
