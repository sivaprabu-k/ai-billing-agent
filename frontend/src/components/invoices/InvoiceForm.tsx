import { useEffect, useState } from "react";
import { Plus, Trash2, X, Search, LoaderCircle } from "lucide-react";
import type { Customer } from "../../types/customer";
import type { Invoice, InvoiceCreate } from "../../types/invoice";
import type {
  InvoiceItem,
  InvoiceItemCreate,
} from "../../types/invoiceItem";

interface InvoiceFormProps {
  customers: Customer[];
  loading: boolean;
  initialInvoice?: Invoice;
  onCustomerSearch: (search: string) => Promise<void>;
  onSubmit: (invoiceData: InvoiceCreate) => Promise<void>;
  onUpdate?: (
    invoiceData: Invoice,
    updatedItems: InvoiceItem[],
    newItems: InvoiceItemCreate[],
    deletedItemIds: number[],
  ) => Promise<void>;
  onClose: () => void;
}

interface InvoiceFormItem {
  id?: number;
  description: string;
  quantity: number;
  unit_price: number;
  tax_rate: number;
}

const createEmptyItem = (): InvoiceFormItem => ({
  description: "",
  quantity: 1,
  unit_price: 0,
  tax_rate: 0,
});

function InvoiceForm({
  customers,
  loading,
  initialInvoice,
  onSubmit,
  onUpdate,
  onCustomerSearch,
  onClose,
}: InvoiceFormProps) {
  const isEditMode = Boolean(initialInvoice);

  const [customerId, setCustomerId] = useState(
    initialInvoice ? String(initialInvoice.customer_id) : "",
  );

  const [customerSearch, setCustomerSearch] = useState("");
  const [showCustomerDropdown, setShowCustomerDropdown] = useState(false);

  const [selectedCustomer, setSelectedCustomer] =
    useState<Customer | null>(
      customers.find(
        (customer) => String(customer.id) === String(
          initialInvoice?.customer_id,
        ),
      ) ?? null,
    );

  const [invoiceDate, setInvoiceDate] = useState(
    initialInvoice
      ? initialInvoice.invoice_date
      : new Date().toISOString().split("T")[0],
  );

  const [dueDate, setDueDate] = useState(
    initialInvoice?.due_date ?? "",
  );

  const [notes, setNotes] = useState(
    initialInvoice?.notes ?? "",
  );

  const [items, setItems] = useState<InvoiceFormItem[]>(
    initialInvoice
      ? initialInvoice.items.map((item) => ({
          id: item.id,
          description: item.description,
          quantity: Number(item.quantity),
          unit_price: Number(item.unit_price),
          tax_rate: Number(item.tax_rate),
        }))
      : [createEmptyItem()],
  );

  const [error, setError] = useState("");
  const [deletedItemIds, setDeletedItemIds] = useState<number[]>([]);

  useEffect(() => {
    if (!showCustomerDropdown || isEditMode) return;

    const timeout = setTimeout(() => {
      onCustomerSearch(customerSearch).catch(() => {
      });
    }, 300);

    return () => clearTimeout(timeout);
  }, [
    customerSearch,
    showCustomerDropdown,
    isEditMode,
    onCustomerSearch,
  ]);

  useEffect(() => {
    if (!customerId) return;

    const matchingCustomer = customers.find(
      (customer) => String(customer.id) === String(customerId),
    );

    if (matchingCustomer) {
      setSelectedCustomer(matchingCustomer);
    }
  }, [customers, customerId]);

  const updateItem = (
    index: number,
    field: keyof InvoiceFormItem,
    value: string,
  ) => {
    setItems((currentItems) =>
      currentItems.map((item, itemIndex) =>
        itemIndex === index
          ? {
              ...item,
              [field]:
                field === "description" ? value : Number(value),
            }
          : item,
      ),
    );
  };

  const addItem = () => {
    setItems((currentItems) => [
      ...currentItems,
      createEmptyItem(),
    ]);
  };

  const removeItem = (index: number) => {
    const itemToRemove = items[index];

    if (itemToRemove.id) {
      setDeletedItemIds((currentIds) => [
        ...currentIds,
        itemToRemove.id!,
      ]);
    }

    setItems((currentItems) =>
      currentItems.filter((_, itemIndex) => itemIndex !== index),
    );
  };

  const subtotal = items.reduce(
    (total, item) => total + item.quantity * item.unit_price,
    0,
  );

  const taxAmount = items.reduce(
    (total, item) =>
      total +
      (item.quantity * item.unit_price * item.tax_rate) / 100,
    0,
  );

  const totalAmount = subtotal + taxAmount;

  const formatCurrency = (amount: number) =>
    amount.toLocaleString("en-IN", {
      style: "currency",
      currency: "INR",
      minimumFractionDigits: 2,
    });

  const handleSubmit = async (
    event: React.FormEvent<HTMLFormElement>,
  ) => {
    event.preventDefault();
    setError("");

    if (!customerId) {
      setError("Please select a customer.");
      return;
    }

    if (dueDate && dueDate < invoiceDate) {
      setError("Due date cannot be earlier than invoice date.");
      return;
    }

    if (
      items.length === 0 ||
      items.some(
        (item) =>
          !item.description.trim() ||
          item.quantity <= 0 ||
          item.unit_price < 0 ||
          item.tax_rate < 0 ||
          item.tax_rate > 100 ||
          !Number.isFinite(item.quantity) ||
          !Number.isFinite(item.unit_price) ||
          !Number.isFinite(item.tax_rate),
      )
    ) {
      setError("Please enter valid details for all invoice items.");
      return;
    }

    try {
      if (isEditMode && initialInvoice) {
        if (!onUpdate) {
          setError("Invoice update handler is not configured.");
          return;
        }

        const originalItems = initialInvoice.items;

        const updatedItems: InvoiceItem[] = [];
        const newItems: InvoiceItemCreate[] = [];

        items.forEach((item) => {
          const itemData = {
            description: item.description.trim(),
            quantity: item.quantity,
            unit_price: item.unit_price,
            tax_rate: item.tax_rate,
          };

          if (item.id) {
            const originalItem = originalItems.find(
              (original) => original.id === item.id,
            );

            if (
              originalItem &&
              (
                originalItem.description !== itemData.description ||
                Number(originalItem.quantity) !== itemData.quantity ||
                Number(originalItem.unit_price) !== itemData.unit_price ||
                Number(originalItem.tax_rate) !== itemData.tax_rate
              )
            ) {
              updatedItems.push({
                ...originalItem,
                ...itemData,
              });
            }
          } else {
            newItems.push(itemData);
          }
        });

        const invoiceData: Invoice = {
          ...initialInvoice,
          due_date: dueDate || null,
          notes: notes.trim() || null,
        };

        await onUpdate(
          invoiceData,
          updatedItems,
          newItems,
          deletedItemIds,
        );
      } else {
        const invoiceItems: InvoiceItemCreate[] = items.map((item) => ({
          description: item.description.trim(),
          quantity: item.quantity,
          unit_price: item.unit_price,
          tax_rate: item.tax_rate,
        }));

        const invoiceData: InvoiceCreate = {
          customer_id: Number(customerId),
          invoice_date: invoiceDate,
          due_date: dueDate || null,
          notes: notes.trim() || null,
          items: invoiceItems,
        };

        await onSubmit(invoiceData);
      }
    } catch {
      setError(
        isEditMode
          ? "Failed to update invoice. Please try again."
          : "Failed to create invoice. Please try again.",
      );
    }
  };

  const inputClass =
    "w-full rounded-lg border border-white/10 bg-[#0d0d14] px-4 py-3 text-sm text-white outline-none placeholder:text-gray-500 focus:border-purple-500";

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4">
      <div className="max-h-[90vh] w-full max-w-4xl overflow-y-auto rounded-xl border border-white/10 bg-[#181824]">
        <div className="sticky top-0 z-10 flex items-center justify-between border-b border-white/10 bg-[#181824] px-6 py-5">
          <div>
            <h2 className="text-xl font-semibold text-white">
              {isEditMode ? "Edit Invoice" : "Create Invoice"}
            </h2>

            <p className="mt-1 text-sm text-gray-400">
              {isEditMode
                ? "Update invoice details and items."
                : "Add customer details and invoice items."}
            </p>
          </div>

          <button
            type="button"
            onClick={onClose}
            className="rounded-lg p-2 text-gray-400 hover:bg-white/5 hover:text-white"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-7 p-6">
          <div className="grid grid-cols-1 gap-5 md:grid-cols-3">
            {/* Searchable Customer Selection */}
            <div className="relative md:col-span-3">
              <label className="mb-2 block text-sm text-gray-300">
                Customer *
              </label>

              <div className="relative">
                <input
                  type="text"
                  required={!customerId}
                  disabled={isEditMode}
                  value={
                    showCustomerDropdown && !isEditMode
                      ? customerSearch
                      : selectedCustomer
                        ? `${selectedCustomer.name} (${selectedCustomer.customer_code})`
                        : ""
                  }
                  onFocus={() => {
                    if (isEditMode) return;

                    setCustomerSearch("");
                    setShowCustomerDropdown(true);
                  }}
                  onChange={(event) => {
                    setCustomerSearch(event.target.value);
                    setCustomerId("");
                    setSelectedCustomer(null);
                    setShowCustomerDropdown(true);
                  }}
                  onKeyDown={(event) => {
                    if (event.key === "Escape") {
                      setShowCustomerDropdown(false);
                    }
                  }}
                  placeholder="Search customer by name, email or customer code..."
                  className={`${inputClass} pr-10 disabled:cursor-not-allowed disabled:opacity-60`}
                />

                <Search
                  size={17}
                  className="absolute right-4 top-1/2 -translate-y-1/2 text-gray-500"
                />
              </div>

              {showCustomerDropdown && !isEditMode && (
                <div className="absolute z-30 mt-2 max-h-60 w-full overflow-y-auto rounded-lg border border-[#343044] bg-[#181824] shadow-xl">
                  {loading ? (
                    <div className="flex items-center justify-center gap-2 p-4 text-sm text-gray-400">
                      <LoaderCircle
                        size={16}
                        className="animate-spin"
                      />
                      Searching customers...
                    </div>
                  ) : customers.length === 0 ? (
                    <div className="p-4 text-center text-sm text-gray-400">
                      No customers found.
                    </div>
                  ) : (
                    customers.map((customer) => (
                      <button
                        key={customer.id}
                        type="button"
                        onClick={() => {
                          setCustomerId(String(customer.id));
                          setSelectedCustomer(customer);
                          setCustomerSearch("");
                          setShowCustomerDropdown(false);
                        }}
                        className="w-full px-4 py-3 text-left transition hover:bg-purple-500/10"
                      >
                        <p className="text-sm font-medium text-white">
                          {customer.name}
                        </p>

                        <p className="mt-1 text-xs text-gray-400">
                          {customer.customer_code} · {customer.email}
                        </p>
                      </button>
                    ))
                  )}
                </div>
              )}

              {!isEditMode && (
                <p className="mt-2 text-xs text-gray-500">
                  Search and select an active customer.
                </p>
              )}
            </div>

            <div>
              <label className="mb-2 block text-sm text-gray-300">
                Invoice Date *
              </label>

              <input
                required
                type="date"
                readOnly={isEditMode}
                value={invoiceDate}
                onChange={(event) => setInvoiceDate(event.target.value)}
                className={`${inputClass} read-only:cursor-not-allowed read-only:opacity-60`}
              />
            </div>

            <div>
              <label className="mb-2 block text-sm text-gray-300">
                Due Date
              </label>

              <input
                type="date"
                min={invoiceDate}
                value={dueDate}
                onChange={(event) => setDueDate(event.target.value)}
                className={inputClass}
              />
            </div>
          </div>

          {/* Invoice Items */}
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-base font-semibold text-white">
                Invoice Items
              </h3>

              <button
                type="button"
                onClick={addItem}
                className="flex items-center gap-2 rounded-lg border border-purple-500/30 px-3 py-2 text-sm text-purple-400 hover:bg-purple-500/10"
              >
                <Plus className="h-4 w-4" />
                Add Item
              </button>
            </div>

            {items.map((item, index) => (
              <div
                key={item.id ?? `new-${index}`}
                className="space-y-4 rounded-lg border border-white/10 bg-[#0d0d14] p-5"
              >
                <div className="flex items-center justify-between">
                  <p className="text-sm font-medium text-gray-300">
                    Item {index + 1}
                  </p>

                  {items.length > 1 && (
                    <button
                      type="button"
                      onClick={() => removeItem(index)}
                      className="rounded-lg p-2 text-red-400 hover:bg-red-500/10"
                      title="Remove item"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  )}
                </div>

                <div>
                  <label className="mb-2 block text-sm text-gray-400">
                    Description *
                  </label>

                  <input
                    required
                    maxLength={255}
                    value={item.description}
                    onChange={(event) =>
                      updateItem(index, "description", event.target.value)
                    }
                    placeholder="Enter item description"
                    className={inputClass}
                  />
                </div>

                <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
                  <div>
                    <label className="mb-2 block text-sm text-gray-400">
                      Quantity *
                    </label>

                    <input
                      required
                      type="number"
                      min="0.01"
                      step="0.01"
                      value={item.quantity}
                      onChange={(event) =>
                        updateItem(index, "quantity", event.target.value)
                      }
                      className={inputClass}
                    />
                  </div>

                  <div>
                    <label className="mb-2 block text-sm text-gray-400">
                      Unit Price (₹) *
                    </label>

                    <input
                      required
                      type="number"
                      min="0"
                      step="0.01"
                      value={item.unit_price}
                      onChange={(event) =>
                        updateItem(index, "unit_price", event.target.value)
                      }
                      className={inputClass}
                    />
                  </div>

                  <div>
                    <label className="mb-2 block text-sm text-gray-400">
                      Tax Rate (%) *
                    </label>

                    <input
                      required
                      type="number"
                      min="0"
                      max="100"
                      step="0.01"
                      value={item.tax_rate}
                      onChange={(event) =>
                        updateItem(index, "tax_rate", event.target.value)
                      }
                      className={inputClass}
                    />
                  </div>
                </div>
              </div>
            ))}
          </div>

          {/* Notes */}
          <div>
            <label className="mb-2 block text-sm text-gray-300">
              Notes
            </label>

            <textarea
              rows={3}
              value={notes}
              onChange={(event) => setNotes(event.target.value)}
              placeholder="Additional invoice notes..."
              className={inputClass}
            />
          </div>

          {/* Invoice Totals */}
          <div className="ml-auto max-w-sm space-y-3 rounded-lg border border-white/10 bg-[#0d0d14] p-5">
            <div className="flex justify-between text-sm text-gray-400">
              <span>Subtotal</span>
              <span>{formatCurrency(subtotal)}</span>
            </div>

            <div className="flex justify-between text-sm text-gray-400">
              <span>Tax</span>
              <span>{formatCurrency(taxAmount)}</span>
            </div>

            <div className="flex justify-between border-t border-white/10 pt-3 text-base font-semibold text-white">
              <span>Total Amount</span>
              <span>{formatCurrency(totalAmount)}</span>
            </div>
          </div>

          {error && (
            <p className="rounded-lg border border-red-500/20 bg-red-500/10 p-3 text-sm text-red-400">
              {error}
            </p>
          )}

          {/* Form Actions */}
          <div className="flex flex-col-reverse justify-end gap-3 border-t border-white/10 pt-5 sm:flex-row">
            <button
              type="button"
              onClick={onClose}
              className="rounded-lg border border-white/10 px-5 py-3 text-sm text-gray-300 hover:bg-white/5"
            >
              Cancel
            </button>

            <button
              type="submit"
              disabled={loading}
              className="rounded-lg bg-purple-600 px-6 py-3 text-sm font-medium text-white hover:bg-purple-700 disabled:cursor-not-allowed disabled:opacity-50"
            >
              {loading
                ? isEditMode
                  ? "Updating..."
                  : "Creating..."
                : isEditMode
                  ? "Update Invoice"
                  : "Create Invoice"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}

export default InvoiceForm;
