export interface InvoiceItem {
  id: number;
  invoice_id: number;
  description: string;
  quantity: string | number;
  unit_price: string | number;
  tax_rate: string | number;
  line_subtotal: string | number;
  tax_amount: string | number;
  line_total: string | number;
}

export interface InvoiceItemCreate {
  description: string;
  quantity: number;
  unit_price: number;
  tax_rate: number;
}

export interface InvoiceItemUpdate {
  description?: string;
  quantity?: number;
  unit_price?: number;
  tax_rate?: number;
}
