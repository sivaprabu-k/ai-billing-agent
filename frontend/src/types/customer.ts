export interface Customer {
  id: number;
  customer_code: string;
  name: string;
  email: string;
  plan: string;
  total_spent: string | number;
  status: "Active" | "Inactive";
  created_at: string;
}

export interface CustomerCreate {
  name: string;
  email: string;
  plan: string;
}

export interface CustomerUpdate {
  name?: string;
  email?: string;
  plan?: string;
  status?: "Active" | "Inactive";
}

export interface CustomerPagination {
  page: number;
  limit: number;
  total_items: number;
  total_pages: number;
  has_next: boolean;
  has_previous: boolean;
}

export interface CustomerListResponse {
  items: Customer[];
  pagination: CustomerPagination;
}
