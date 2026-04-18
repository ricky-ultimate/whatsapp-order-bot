"use client";

import { useQuery } from "@tanstack/react-query";
import api from "@/lib/api";
import { Customer } from "@/types";

function formatDate(dateStr: string) {
  return new Date(dateStr).toLocaleDateString("en-NG", {
    day: "numeric",
    month: "short",
    year: "numeric",
  });
}

export default function CustomersPage() {
  const { data: customers = [], isLoading } = useQuery<Customer[]>({
    queryKey: ["customers"],
    queryFn: async () => (await api.get("/customers")).data,
  });

  return (
    <div className="p-8">
      <div className="mb-6">
        <h1 className="text-xl font-semibold text-slate-900">Customers</h1>
        <p className="text-sm text-slate-500 mt-0.5">
          {customers.length} total
        </p>
      </div>

      {isLoading ? (
        <div className="text-sm text-slate-400">Loading...</div>
      ) : customers.length === 0 ? (
        <div className="text-center py-16 text-slate-400 text-sm">
          No customers yet.
        </div>
      ) : (
        <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-slate-100">
                <th className="text-left px-4 py-3 font-medium text-slate-500">
                  Phone
                </th>
                <th className="text-left px-4 py-3 font-medium text-slate-500">
                  Name
                </th>
                <th className="text-left px-4 py-3 font-medium text-slate-500">
                  Joined
                </th>
              </tr>
            </thead>
            <tbody>
              {customers.map((customer) => (
                <tr
                  key={customer.id}
                  className="border-b border-slate-50 hover:bg-slate-50 transition-colors"
                >
                  <td className="px-4 py-3 font-mono text-xs text-slate-700">
                    {customer.phone}
                  </td>
                  <td className="px-4 py-3 text-slate-600">
                    {customer.name ?? "—"}
                  </td>
                  <td className="px-4 py-3 text-slate-500">
                    {formatDate(customer.created_at)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
