import axios from 'axios'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1'

const http = axios.create({ baseURL: `${API_BASE}/admin` })

// ─── Types (mapped to existing ecommerce schemas) ─────────────────────────────

export interface DashboardStats {
  product_count: number
  order_count: number
  customer_count: number
  total_revenue: number
}

export interface MonthlyRevenue { month: string; revenue: number; orders: number }
export interface OrderStatusCount { status: string; count: number }
export interface TopProduct { name: string; units_sold: number; revenue: number }
export interface CategoryRevenue { category: string; revenue: number }

export interface AnalyticsData {
  monthly_revenue: MonthlyRevenue[]
  order_status: OrderStatusCount[]
  top_products: TopProduct[]
  category_revenue: CategoryRevenue[]
}

export interface AdminProduct {
  product_id: string
  product_name: string
  product_slug: string
  product_code?: string
  sku?: string
  product_description?: string
  short_description?: string
  product_image?: string
  brand_name?: string
  brand_code?: string
  category_id?: string
  price_inr: number
  mrp_inr?: number
  currency_code: string
  stock_status: string
  stock_value?: number
  package_unit?: string
  package_value?: number
  unit_display_label?: string
  average_rating: number
  review_count: number
  is_active: boolean
  is_featured: boolean
  is_searchable?: boolean
  created_at?: string
}

export interface AdminProductCreate {
  product_name: string
  product_slug?: string
  product_code?: string
  sku?: string
  product_description?: string
  short_description?: string
  product_image?: string
  brand_name?: string
  brand_code?: string
  category_id?: string
  price_inr: number
  mrp_inr?: number
  stock_status?: string
  stock_value?: number
  package_unit?: string
  package_value?: number
  unit_display_label?: string
  is_active?: boolean
  is_featured?: boolean
}

export type AdminProductUpdate = Partial<AdminProductCreate>

export interface AdminOrder {
  order_id: string
  order_number: string
  customer_email?: string
  order_date?: string
  order_status: string
  payment_status: string
  payment_method_code?: string
  shipping_method_code?: string
  subtotal_amount: number
  tax_amount: number
  shipping_amount: number
  discount_amount: number
  grand_total: number
  created_at?: string
  items?: AdminOrderItem[]
  status_history?: AdminOrderStatusHistory[]
}

export interface AdminOrderItem {
  order_item_id: string
  product_name_snapshot: string
  product_image_snapshot?: string
  unit_price_inr: number
  quantity: number
  line_total_inr: number
}

export interface AdminOrderStatusHistory {
  order_status_history_id: string
  old_status?: string
  new_status: string
  changed_at?: string
  changed_by?: string
  remarks?: string
}

export interface AdminCustomer {
  app_user_id: string
  email: string
  first_name?: string
  last_name?: string
  phone_number?: string
  auth_provider: string
  is_active: boolean
  is_email_verified: boolean
  is_guest: boolean
  created_at?: string
  last_login_at?: string
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

// ─── API calls ────────────────────────────────────────────────────────────────

export const adminApi = {
  getDashboard: (): Promise<DashboardStats> =>
    http.get('/dashboard').then(r => r.data),
  getAnalytics: (): Promise<AnalyticsData> =>
    http.get('/analytics').then(r => r.data),

  // Products
  listProducts: (params?: { page?: number; page_size?: number; search?: string }): Promise<PaginatedResponse<AdminProduct>> =>
    http.get('/products', { params }).then(r => r.data),
  getProduct: (id: string): Promise<AdminProduct> =>
    http.get(`/products/${id}`).then(r => r.data),
  createProduct: (data: AdminProductCreate): Promise<AdminProduct> =>
    http.post('/products', data).then(r => r.data),
  updateProduct: (id: string, data: AdminProductUpdate): Promise<AdminProduct> =>
    http.put(`/products/${id}`, data).then(r => r.data),
  deleteProduct: (id: string): Promise<void> =>
    http.delete(`/products/${id}`).then(() => undefined),

  // Orders
  listOrders: (params?: { page?: number; page_size?: number; status?: string }): Promise<PaginatedResponse<AdminOrder>> =>
    http.get('/orders', { params }).then(r => r.data),
  getOrder: (id: string): Promise<AdminOrder> =>
    http.get(`/orders/${id}`).then(r => r.data),
  updateOrderStatus: (id: string, data: { new_status: string; remarks?: string }): Promise<AdminOrder> =>
    http.put(`/orders/${id}/status`, data).then(r => r.data),

  // Customers
  listCustomers: (params?: { page?: number; page_size?: number; search?: string }): Promise<PaginatedResponse<AdminCustomer>> =>
    http.get('/customers', { params }).then(r => r.data),
  getCustomer: (id: string): Promise<AdminCustomer> =>
    http.get(`/customers/${id}`).then(r => r.data),
  createCustomer: (data: { email: string; password: string; first_name?: string; last_name?: string; phone_number?: string }): Promise<AdminCustomer> =>
    http.post('/customers', data).then(r => r.data),
}
