
import { useCallback, useEffect, useState } from "react";
import {
  AlertCircle,
  LoaderCircle,
  RefreshCw,
  Send,
  X,
} from "lucide-react";

import InvoiceStats from "../components/invoices/InvoiceStats";
import InvoiceToolbar from "../components/invoices/InvoiceToolbar";
import InvoiceTable from "../components/invoices/InvoiceTable";
import InvoiceForm from "../components/invoices/InvoiceForm";
import InvoiceDetails from "../components/invoices/InvoiceDetails";

import {
  getInvoices,
  getInvoiceById,
  createInvoice,
  updateInvoice,
  updateInvoiceItem,
  addInvoiceItem,
  deleteInvoiceItem,
  deleteInvoice,
  issueInvoice,
} from "../services/invoiceService";

import {
  getCustomers,
  getCustomerById,
} from "../services/customerService";

import type {
  Invoice,
  InvoiceCreate,
  InvoicePagination,
} from "../types/invoice";

import type {
  InvoiceItem,
  InvoiceItemCreate,
  InvoiceItemUpdate,
} from "../types/invoiceItem";

import type { Customer } from "../types/customer";
import { useAuth } from "../context/AuthContext";

export default function Invoices() {
  const { user } = useAuth();

  const [invoices, setInvoices] = useState<Invoice[]>([]);
  const [customers, setCustomers] = useState<Customer[]>([]);

  const [pagination, setPagination] = useState<InvoicePagination>({
    page: 1,
    limit: 10,
    total_items: 0,
    total_pages: 0,
    has_next: false,
    has_previous: false,
  });

  const [searchTerm, setSearchTerm] = useState("");
  const [statusFilter, setStatusFilter] = useState("All");

  const [loading, setLoading] = useState(true);
  const [customersLoading, setCustomersLoading] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [issuing, setIssuing] = useState(false);
  const [error, setError] = useState("");

  const [showCreateForm, setShowCreateForm] = useState(false);
  const [editingInvoice, setEditingInvoice] = useState<Invoice | null>(null);
  const [selectedInvoice, setSelectedInvoice] = useState<Invoice | null>(null);

  const [invoiceToIssue, setInvoiceToIssue] = useState<{
    id: number;
    invoiceNumber: string;
  } | null>(null);

  const userRole = user?.role?.name;

  const canCreateOrEdit =
    userRole === "Admin" || userRole === "Billing Staff";

  const canDelete = userRole === "Admin";

  const canIssue = canCreateOrEdit;

  // Fetch invoices with server-side pagination and filtering.
  const fetchInvoices = useCallback(async () => {
    try {
      setLoading(true);
      setError("");

      const response = await getInvoices({
        page: pagination.page,
        limit: pagination.limit,
        search: searchTerm.trim() || undefined,
        status: statusFilter === "All" ? undefined : statusFilter,
      });

      setInvoices(response.items);
      setPagination(response.pagination);
    } catch (err) {
      console.error("Failed to fetch invoices:", err);
      setError("Unable to load invoices. Please try again.");
    } finally {
      setLoading(false);
    }
  }, [pagination.page, pagination.limit, searchTerm, statusFilter]);

  // Fetch only 20 active customers per request.
  // Search is performed by the backend.
  const fetchCustomers = useCallback(
    async (search = "") => {
      try {
        setCustomersLoading(true);

        const response = await getCustomers({
          page: 1,
          limit: 20,
          search: search.trim() || undefined,
          status: "Active",
        });

        setCustomers(response.items);
      } catch (err) {
        console.error("Failed to fetch customers:", err);
        setError("Unable to load active customers.");
        throw err;
      } finally {
        setCustomersLoading(false);
      }
    },
    [],
  );

  useEffect(() => {
    const timeout = setTimeout(() => {
      fetchInvoices();
    }, 300);

    return () => clearTimeout(timeout);
  }, [fetchInvoices]);

  const handleSearchChange = (value: string) => {
    setSearchTerm(value);
    setPagination((previous) => ({
      ...previous,
      page: 1,
    }));
  };

  const handleStatusChange = (value: string) => {
    setStatusFilter(value);
    setPagination((previous) => ({
      ...previous,
      page: 1,
    }));
  };

  const handleCreateInvoice = async (invoiceData: InvoiceCreate) => {
    try {
      setSubmitting(true);
      setError("");

      await createInvoice(invoiceData);

      setShowCreateForm(false);
      setPagination((previous) => ({
        ...previous,
        page: 1,
      }));

      const response = await getInvoices({
        page: 1,
        limit: pagination.limit,
        search: searchTerm.trim() || undefined,
        status: statusFilter === "All" ? undefined : statusFilter,
      });

      setInvoices(response.items);
      setPagination(response.pagination);
    } catch (err) {
      console.error("Failed to create invoice:", err);

      setError(
        "Unable to create invoice. Please check your input and try again.",
      );

      throw err;
    } finally {
      setSubmitting(false);
    }
  };

  const handleDeleteInvoice = async (invoiceId: number) => {
    const confirmed = window.confirm(
      "Are you sure you want to delete this draft invoice?",
    );

    if (!confirmed) return;

    try {
      setError("");

      await deleteInvoice(invoiceId);
      await fetchInvoices();
    } catch (err) {
      console.error("Failed to delete invoice:", err);
      setError("Unable to delete invoice. Please try again.");
    }
  };

  const handleIssueInvoice = (invoiceId: number) => {
    const invoice = invoices.find((item) => item.id === invoiceId);

    if (!invoice || invoice.status !== "Draft") return;

    setError("");

    setInvoiceToIssue({
      id: invoice.id,
      invoiceNumber: invoice.invoice_number,
    });
  };

  const confirmIssueInvoice = async () => {
    if (!invoiceToIssue || issuing) return;

    try {
      setIssuing(true);
      setError("");

      const updatedInvoice = await issueInvoice(invoiceToIssue.id);

      setInvoices((previous) =>
        previous.map((invoice) =>
          invoice.id === updatedInvoice.id ? updatedInvoice : invoice,
        ),
      );

      setSelectedInvoice((previous) =>
        previous?.id === updatedInvoice.id ? updatedInvoice : previous,
      );

      setInvoiceToIssue(null);

      // Refresh the list so pagination and status filters remain accurate.
      await fetchInvoices();
    } catch (err) {
      console.error("Failed to issue invoice:", err);
      setError("Unable to issue invoice. Please try again.");
    } finally {
      setIssuing(false);
    }
  };

  const handleViewInvoice = async (invoiceId: number) => {
    try {
      setError("");

      const invoice = await getInvoiceById(invoiceId);

      setSelectedInvoice(invoice);
    } catch (err) {
      console.error("Failed to fetch invoice details:", err);
      setError("Unable to load invoice details.");
    }
  };

  const handleEditInvoice = async (invoiceId: number) => {
    try {
      setError("");

      const invoice = await getInvoiceById(invoiceId);
      const customer = await getCustomerById(invoice.customer_id);

      setCustomers([customer]);
      setEditingInvoice(invoice);
    } catch (err) {
      console.error("Failed to load invoice for editing:", err);
      setError("Unable to load invoice for editing.");
    }
  };

  const handleUpdateInvoice = async (
    invoiceData: Invoice,
    updatedItems: InvoiceItem[],
    newItems: InvoiceItemCreate[],
    deletedItemIds: number[],
  ) => {
    try {
      setSubmitting(true);
      setError("");

      const invoiceId = invoiceData.id;

      await updateInvoice(invoiceId, {
        due_date: invoiceData.due_date,
        notes: invoiceData.notes,
      });

      for (const item of updatedItems) {
        const itemData: InvoiceItemUpdate = {
          description: item.description,
          quantity: Number(item.quantity),
          unit_price: Number(item.unit_price),
          tax_rate: Number(item.tax_rate),
        };

        await updateInvoiceItem(invoiceId, item.id, itemData);
      }

      for (const item of newItems) {
        await addInvoiceItem(invoiceId, item);
      }

      for (const itemId of deletedItemIds) {
        await deleteInvoiceItem(invoiceId, itemId);
      }

      setEditingInvoice(null);

      await fetchInvoices();
    } catch (err) {
      console.error("Failed to update invoice:", err);

      setError(
        "Unable to complete invoice update. Please reopen the invoice and check its latest details before trying again.",
      );

      await fetchInvoices();
    } finally {
      setSubmitting(false);
    }
  };

  const loadCreateForm = () => {
    setError("");
    setCustomers([]);
    setShowCreateForm(true);
  };

  const paidInvoices = invoices.filter(
    (invoice) => invoice.status === "Paid",
  ).length;

  const pendingInvoices = invoices.filter(
    (invoice) =>
      invoice.status === "Issued" ||
      invoice.status === "Partially Paid" ||
      invoice.status === "Overdue",
  ).length;

  const pageRevenue = invoices.reduce(
    (total, invoice) => total + Number(invoice.total_amount),
    0,
  );

  return (
    <div className="space-y-6 p-4 md:p-6 lg:p-8">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-white">
            Invoices
          </h1>

          <p className="mt-1 text-sm text-gray-400">
            Manage customer invoices and billing records.
          </p>
        </div>

        <button
          type="button"
          onClick={fetchInvoices}
          disabled={loading}
          className="inline-flex items-center justify-center gap-2 rounded-lg border border-[#343044] bg-[#181824] px-4 py-2.5 text-sm text-gray-300 transition hover:bg-[#242235] disabled:cursor-not-allowed disabled:opacity-50"
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </div>

      {error && (
        <div className="flex items-center justify-between gap-3 rounded-lg border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-300">
          <div className="flex items-center gap-2">
            <AlertCircle size={18} />
            <span>{error}</span>
          </div>

          <button
            type="button"
            onClick={() => setError("")}
            className="text-red-300 hover:text-white"
          >
            Dismiss
          </button>
        </div>
      )}

      <div>
        <InvoiceStats
          totalInvoices={invoices.length}
          paidInvoices={paidInvoices}
          pendingInvoices={pendingInvoices}
          totalRevenue={pageRevenue}
        />

        <p className="mt-2 text-xs text-gray-500">
          Statistics reflect the currently loaded invoice page.
        </p>
      </div>

      <InvoiceToolbar
        searchTerm={searchTerm}
        onSearchChange={handleSearchChange}
        statusFilter={statusFilter}
        onStatusChange={handleStatusChange}
        onCreateInvoice={loadCreateForm}
        canCreate={canCreateOrEdit}
      />

      {!canCreateOrEdit && (
        <p className="text-xs text-gray-500">
          You have view-only access to invoices.
        </p>
      )}

      <div className="overflow-hidden rounded-xl border border-[#292638] bg-[#181824]">
        {loading ? (
          <div className="flex min-h-64 items-center justify-center gap-3 text-gray-400">
            <LoaderCircle className="animate-spin" size={22} />
            Loading invoices...
          </div>
        ) : invoices.length === 0 ? (
          <div className="flex min-h-64 flex-col items-center justify-center px-4 text-center">
            <p className="text-base font-medium text-gray-300">
              No invoices found
            </p>

            <p className="mt-1 text-sm text-gray-500">
              Try changing your search or status filter.
            </p>
          </div>
        ) : (
          <InvoiceTable
            invoices={invoices}
            onViewInvoice={handleViewInvoice}
            onEditInvoice={(invoice) => handleEditInvoice(invoice.id)}
            onDeleteInvoice={
              canDelete ? handleDeleteInvoice : undefined
            }
            onIssueInvoice={handleIssueInvoice}
            canIssueInvoices={canIssue}
          />
        )}
      </div>

      {!loading && pagination.total_pages > 0 && (
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <p className="text-sm text-gray-400">
            Page {pagination.page} of {pagination.total_pages} (
            {pagination.total_items} invoices)
          </p>

          <div className="flex items-center gap-2">
            <button
              type="button"
              disabled={!pagination.has_previous || loading}
              onClick={() =>
                setPagination((previous) => ({
                  ...previous,
                  page: previous.page - 1,
                }))
              }
              className="rounded-lg border border-[#343044] px-4 py-2 text-sm text-gray-300 transition hover:bg-[#242235] disabled:cursor-not-allowed disabled:opacity-40"
            >
              Previous
            </button>

            <button
              type="button"
              disabled={!pagination.has_next || loading}
              onClick={() =>
                setPagination((previous) => ({
                  ...previous,
                  page: previous.page + 1,
                }))
              }
              className="rounded-lg border border-[#343044] px-4 py-2 text-sm text-gray-300 transition hover:bg-[#242235] disabled:cursor-not-allowed disabled:opacity-40"
            >
              Next
            </button>
          </div>
        </div>
      )}

      {showCreateForm && canCreateOrEdit && (
        <InvoiceForm
          customers={customers}
          loading={customersLoading || submitting}
          onCustomerSearch={fetchCustomers}
          onSubmit={handleCreateInvoice}
          onClose={() => setShowCreateForm(false)}
        />
      )}

      {editingInvoice && canCreateOrEdit && (
        <InvoiceForm
          customers={customers}
          loading={customersLoading || submitting}
          initialInvoice={editingInvoice}
          onCustomerSearch={fetchCustomers}
          onSubmit={handleCreateInvoice}
          onUpdate={handleUpdateInvoice}
          onClose={() => setEditingInvoice(null)}
        />
      )}

      {selectedInvoice && (
        <InvoiceDetails
          invoice={selectedInvoice}
          onClose={() => setSelectedInvoice(null)}
        />
      )}

      {/* Issue Invoice Confirmation Dialog */}
      {invoiceToIssue && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4 backdrop-blur-sm">
          <div className="w-full max-w-md rounded-2xl border border-white/10 bg-[#181824] p-6 shadow-2xl">
            <div className="flex items-start justify-between">
              <div className="flex items-center gap-3">
                <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-green-500/10 text-green-400">
                  <Send size={20} />
                </div>

                <div>
                  <h2 className="text-lg font-semibold text-white">
                    Issue Invoice
                  </h2>

                  <p className="mt-1 text-xs text-gray-400">
                    Confirm invoice issuance
                  </p>
                </div>
              </div>

              <button
                type="button"
                disabled={issuing}
                onClick={() => setInvoiceToIssue(null)}
                className="rounded-lg p-2 text-gray-400 transition hover:bg-white/5 hover:text-white disabled:opacity-50"
                aria-label="Close dialog"
              >
                <X size={18} />
              </button>
            </div>

            <div className="mt-6 space-y-3">
              <p className="text-sm leading-6 text-gray-300">
                Are you sure you want to issue invoice{" "}
                <span className="font-semibold text-white">
                  {invoiceToIssue.invoiceNumber}
                </span>
                ?
              </p>

              <div className="rounded-lg border border-yellow-500/20 bg-yellow-500/5 p-3">
                <p className="text-xs leading-5 text-yellow-300">
                  Once issued, this invoice cannot be edited or deleted.
                  Please verify the invoice details before continuing.
                </p>
              </div>
            </div>

            <div className="mt-7 flex justify-end gap-3">
              <button
                type="button"
                disabled={issuing}
                onClick={() => setInvoiceToIssue(null)}
                className="rounded-lg border border-[#343044] px-4 py-2.5 text-sm text-gray-300 transition hover:bg-[#242235] disabled:cursor-not-allowed disabled:opacity-50"
              >
                Cancel
              </button>

              <button
                type="button"
                disabled={issuing}
                onClick={confirmIssueInvoice}
                className="inline-flex items-center justify-center gap-2 rounded-lg bg-green-600 px-4 py-2.5 text-sm font-medium text-white transition hover:bg-green-500 disabled:cursor-not-allowed disabled:opacity-50"
              >
                {issuing ? (
                  <>
                    <LoaderCircle size={16} className="animate-spin" />
                    Issuing...
                  </>
                ) : (
                  <>
                    <Send size={16} />
                    Confirm Issue
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
