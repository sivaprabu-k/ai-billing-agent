import { useEffect, useState } from "react";
import CustomerToolbar from "../components/dashboard/CustomerToolbar";
import CustomerTable from "../components/dashboard/CustomerTable";
import AddCustomerModal from "../components/dashboard/AddCustomerModal";
import {
  getCustomers,
  createCustomer,
  updateCustomer,
  deactivateCustomer,
} from "../services/customerService";
import type { Customer } from "../types/customer";

function Customers() {
  const [customers, setCustomers] = useState<Customer[]>([]);

  const [searchTerm, setSearchTerm] = useState("");
  const [statusFilter, setStatusFilter] = useState("All");

  const [isModalOpen, setIsModalOpen] = useState(false);
  const [selectedCustomer, setSelectedCustomer] = useState<Customer | null>(
    null,
  );

  const [formError, setFormError] = useState("");
  const [pageError, setPageError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isActive = true;

    const fetchCustomers = async () => {
      try {
        setIsLoading(true);
        setPageError("");

        const response = await getCustomers({
          page: 1,
          limit: 100,
          search: searchTerm.trim() || undefined,
          status:
            statusFilter === "All"
              ? undefined
              : (statusFilter as "Active" | "Inactive"),
        });

        if (isActive) {
          setCustomers(response.items);
        }
      } catch (error: unknown) {
        if (isActive) {
          console.error("Failed to fetch customers:", error);
          setPageError(
            "Unable to load customers. Please check your backend connection and try again.",
          );
        }
      } finally {
        if (isActive) {
          setIsLoading(false);
        }
      }
    };

    const timeoutId = window.setTimeout(() => {
      void fetchCustomers();
    }, 300);

    return () => {
      isActive = false;
      window.clearTimeout(timeoutId);
    };
  }, [searchTerm, statusFilter]);

  const handleOpenAddModal = () => {
    setSelectedCustomer(null);
    setFormError("");
    setIsModalOpen(true);
  };

  const handleEditCustomer = (customer: Customer) => {
    setSelectedCustomer(customer);
    setFormError("");
    setIsModalOpen(true);
  };

  const handleCloseModal = () => {
    setIsModalOpen(false);
    setSelectedCustomer(null);
    setFormError("");
  };

  const handleDeleteCustomer = async (customerId: number) => {
    try {
      setPageError("");

      await deactivateCustomer(customerId);

      setCustomers((prev) =>
        prev.filter((customer) => customer.id !== customerId),
      );
    } catch (error: unknown) {
      console.error("Failed to deactivate customer:", error);
      setPageError("Unable to deactivate customer. Please try again.");
    }
  };

  const handleCustomerSubmit = async (customerData: {
    name: string;
    email: string;
    plan: string;
  }) => {
    try {
      setFormError("");

      if (selectedCustomer) {
        await updateCustomer(selectedCustomer.id, customerData);
      } else {
        await createCustomer(customerData);
      }

      handleCloseModal();

      // Reload customers after creating or updating.
      const response = await getCustomers({
        page: 1,
        limit: 100,
        search: searchTerm.trim() || undefined,
        status:
          statusFilter === "All"
            ? undefined
            : (statusFilter as "Active" | "Inactive"),
      });

      setCustomers(response.items);
    } catch (error: unknown) {
      console.error("Failed to save customer:", error);

      if (
        typeof error === "object" &&
        error !== null &&
        "response" in error
      ) {
        const apiError = error as {
          response?: {
            data?: {
              message?: string;
              detail?: string;
            };
          };
        };

        setFormError(
          apiError.response?.data?.message ||
            apiError.response?.data?.detail ||
            "Unable to save customer. Please try again.",
        );
      } else {
        setFormError("Unable to save customer. Please try again.");
      }
    }
  };

  return (
    <div className="space-y-8">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold text-white">Customers</h1>
          <p className="mt-1 text-sm text-gray-400">
            Manage your customers and subscription details.
          </p>
        </div>

        <button
          type="button"
          onClick={handleOpenAddModal}
          className="rounded-lg bg-purple-600 px-5 py-3 text-sm font-semibold text-white transition hover:bg-purple-500"
        >
          Add Customer
        </button>
      </div>

      <CustomerToolbar
        searchTerm={searchTerm}
        onSearchChange={setSearchTerm}
        statusFilter={statusFilter}
        onStatusChange={setStatusFilter}
      />

      {pageError && (
        <div className="rounded-lg border border-red-500/30 bg-red-500/10 px-4 py-3 text-sm text-red-400">
          {pageError}
        </div>
      )}

      {isLoading ? (
        <div className="rounded-xl border border-white/10 bg-[#110D1D] px-6 py-12 text-center">
          <p className="text-sm text-gray-400">Loading customers...</p>
        </div>
      ) : (
        <CustomerTable
          customers={customers}
          searchTerm=""
          statusFilter="All"
          onEditCustomer={handleEditCustomer}
          onDeleteCustomer={handleDeleteCustomer}
        />
      )}

      {isModalOpen && (
        <AddCustomerModal
          onClose={handleCloseModal}
          onSubmit={handleCustomerSubmit}
          error={formError}
          customer={selectedCustomer}
        />
      )}
    </div>
  );
}

export default Customers;
