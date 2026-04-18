export type OrderStatus = "pending" | "confirmed" | "delivered" | "cancelled";
export type DeliveryType = "delivery" | "pickup";

export interface Product {
  id: string;
  business_id: string;
  name: string;
  description: string | null;
  price: number;
  category: string | null;
  image_url: string | null;
  is_available: boolean;
  created_at: string;
  updated_at: string;
}

export interface OrderItem {
  id: string;
  product_id: string | null;
  quantity: number;
  unit_price: number;
  subtotal: number;
}

export interface Order {
  id: string;
  business_id: string;
  customer_id: string;
  status: OrderStatus;
  delivery_type: DeliveryType;
  delivery_address: string | null;
  total_amount: number;
  created_at: string;
  updated_at: string;
  items: OrderItem[];
}

export interface Customer {
  id: string;
  business_id: string;
  phone: string;
  name: string | null;
  created_at: string;
}
