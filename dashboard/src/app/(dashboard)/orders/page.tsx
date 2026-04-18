"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import api from "@/lib/api";
import { Order, OrderStatus } from "@/types";

const STATUS_COLORS: Record<OrderStatus, string> = {
  pending: "bg-amber-100 text-amber-700",
  confirmed: "bg-blue-100 text-blue-700",
  delivered: "bg-green-100 text-green-700",
  cancelled: "bg-red-100 text-red-700",
};

const STATUS_OPTIONS: OrderStatus[] = [
  "pending",
  "confirmed",
  "delivered",
  "cancelled",
];

function formatNaira(amount: number) {
  return `N${Number(amount).toLocaleString("en-NG", { minimumFractionDigits: 0 })}`;
}

function formatDate(dateStr: string) {
  return new Date(dateStr).toLocaleString("en-NG", {
    day: "numeric",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export default function OrdersPage() {
  const queryClient = useQueryClient();
  const [statusFilter, setStatusFilter] = useState<OrderStatus | "all">("all");
  const [selected, setSelected] = useState<Order | null>(null);

  const { data: orders = [], isLoading } = useQuery<Order[]>({
    queryKey: ["orders", statusFilter],
    queryFn: async () => {
      const params = statusFilter !== "all" ? { status: statusFilter } : {};
      const res = await api.get("/orders", { params });
      return res.data;
    },
  });

  const updateStatus = useMutation({
    mutationFn: ({ id, status }: { id: string; status: OrderStatus }) =>
      api.put(`/orders/${id}/status`, { status }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["orders"] });
      setSelected(null);
    },
  });

  return (
    <div className="p-8">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-xl font-semibold text-slate-900">Orders</h1>
          <p className="text-sm text-slate-500 mt-0.5">
            {orders.length} orders
          </p>
        </div>

        <div className="flex gap-2">
          {(["all", ...STATUS_OPTIONS] as const).map((s) => (
            <button
              key={s}
              onClick={() => setStatusFilter(s)}
              className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-colors ${
                statusFilter === s
                  ? "bg-slate-900 text-white"
                  : "bg-white border border-slate-200 text-slate-600 hover:border-slate-300"
              }`}
            >
              {s.charAt(0).toUpperCase() + s.slice(1)}
            </button>
          ))}
        </div>
      </div>

      {isLoading ? (
        <div className="text-sm text-slate-400">Loading orders...</div>
      ) : orders.length === 0 ? (
        <div className="text-center py-16 text-slate-400 text-sm">
          No orders yet.
        </div>
      ) : (
        <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-slate-100">
                <th className="text-left px-4 py-3 font-medium text-slate-500">
                  Order ID
                </th>
                <th className="text-left px-4 py-3 font-medium text-slate-500">
                  Status
                </th>
                <th className="text-left px-4 py-3 font-medium text-slate-500">
                  Type
                </th>
                <th className="text-left px-4 py-3 font-medium text-slate-500">
                  Total
                </th>
                <th className="text-left px-4 py-3 font-medium text-slate-500">
                  Date
                </th>
                <th className="px-4 py-3" />
              </tr>
            </thead>
            <tbody>
              {orders.map((order) => (
                <tr
                  key={order.id}
                  className="border-b border-slate-50 hover:bg-slate-50 transition-colors"
                >
                  <td className="px-4 py-3 font-mono text-xs text-slate-600">
                    #{order.id.slice(0, 8).toUpperCase()}
                  </td>
                  <td className="px-4 py-3">
                    <span
                      className={`px-2 py-0.5 rounded-full text-xs font-medium ${STATUS_COLORS[order.status]}`}
                    >
                      {order.status}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-slate-600 capitalize">
                    {order.delivery_type}
                  </td>
                  <td className="px-4 py-3 font-medium text-slate-900">
                    {formatNaira(order.total_amount)}
                  </td>
                  <td className="px-4 py-3 text-slate-500">
                    {formatDate(order.created_at)}
                  </td>
                  <td className="px-4 py-3">
                    <button
                      onClick={() => setSelected(order)}
                      className="text-indigo-600 hover:text-indigo-700 font-medium text-xs"
                    >
                      Manage
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {selected && (
        <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl w-full max-w-md shadow-xl">
            <div className="px-6 py-5 border-b border-slate-100">
              <div className="flex items-center justify-between">
                <h2 className="font-semibold text-slate-900">
                  Order #{selected.id.slice(0, 8).toUpperCase()}
                </h2>
                <button
                  onClick={() => setSelected(null)}
                  className="text-slate-400 hover:text-slate-600 text-xl leading-none"
                >
                  &times;
                </button>
              </div>
            </div>

            <div className="px-6 py-5 space-y-4">
              <div className="flex gap-3 text-sm">
                <div className="flex-1">
                  <p className="text-slate-500 text-xs mb-1">Type</p>
                  <p className="font-medium capitalize">
                    {selected.delivery_type}
                  </p>
                </div>
                <div className="flex-1">
                  <p className="text-slate-500 text-xs mb-1">Total</p>
                  <p className="font-medium">
                    {formatNaira(selected.total_amount)}
                  </p>
                </div>
                <div className="flex-1">
                  <p className="text-slate-500 text-xs mb-1">Status</p>
                  <span
                    className={`px-2 py-0.5 rounded-full text-xs font-medium ${STATUS_COLORS[selected.status]}`}
                  >
                    {selected.status}
                  </span>
                </div>
              </div>

              {selected.delivery_address && (
                <div>
                  <p className="text-slate-500 text-xs mb-1">Address</p>
                  <p className="text-sm text-slate-700">
                    {selected.delivery_address}
                  </p>
                </div>
              )}

              <div>
                <p className="text-slate-500 text-xs mb-2">Update status</p>
                <div className="grid grid-cols-2 gap-2">
                  {STATUS_OPTIONS.filter((s) => s !== selected.status).map(
                    (s) => (
                      <button
                        key={s}
                        onClick={() =>
                          updateStatus.mutate({ id: selected.id, status: s })
                        }
                        disabled={updateStatus.isPending}
                        className="py-2 px-3 border border-slate-200 rounded-lg text-sm font-medium text-slate-700 hover:border-indigo-300 hover:text-indigo-600 disabled:opacity-50 transition-colors"
                      >
                        Mark {s}
                      </button>
                    ),
                  )}
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
