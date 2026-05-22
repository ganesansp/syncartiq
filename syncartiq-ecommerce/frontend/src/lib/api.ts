import axios, { AxiosInstance, AxiosResponse } from 'axios'
import {
  AuthResponse,
  LoginPayload,
  RegisterPayload,
  User,
  Category,
  Product,
  ProductsResponse,
  ProductFiltersParams,
  ReviewsResponse,
  Cart,
  CheckoutSession,
  ShippingMethod,
  PaymentMethod,
  Order,
  OrdersResponse,
  CustomerProfile,
  CustomerProfilePayload,
  CheckoutDefaults,
  CheckoutDefaultsPayload,
  Address,
  AddressPayload,
} from '@/types'

const BASE_URL =
  process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1'

const apiClient: AxiosInstance = axios.create({
  baseURL: BASE_URL,
  headers: { 'Content-Type': 'application/json' },
})

// ─── Request Interceptor ─────────────────────────────────────────────────────
apiClient.interceptors.request.use(
  (config) => {
    if (typeof window !== 'undefined') {
      const token = localStorage.getItem('access_token')
      if (token) config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// ─── Response Interceptor ────────────────────────────────────────────────────
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      if (typeof window !== 'undefined') {
        localStorage.removeItem('access_token')
        if (!window.location.pathname.startsWith('/login')) {
          window.location.href = '/login'
        }
      }
    }
    return Promise.reject(error)
  }
)

function data<T>(res: AxiosResponse<T>): T {
  return res.data
}

// ─── Auth ─────────────────────────────────────────────────────────────────────
export const auth = {
  register: (payload: RegisterPayload): Promise<AuthResponse> =>
    apiClient.post('/auth/register', payload).then(data),

  login: (payload: LoginPayload): Promise<AuthResponse> =>
    apiClient.post('/auth/login', payload).then(data),

  loginWithGoogle: (idToken: string): Promise<AuthResponse> =>
    apiClient.post('/auth/google', { id_token: idToken }).then(data),

  me: (): Promise<User> =>
    apiClient.get('/auth/me').then(data),

  forgotPassword: (email: string): Promise<{ message: string }> =>
    apiClient.post('/auth/forgot-password', { email }).then(data),

  resetPassword: (token: string, new_password: string): Promise<{ message: string }> =>
    apiClient.post('/auth/reset-password', { token, new_password }).then(data),
}

// ─── Categories ───────────────────────────────────────────────────────────────
export const categories = {
  list: (): Promise<Category[]> =>
    apiClient.get('/categories').then(data),

  getBySlug: (slug: string): Promise<Category> =>
    apiClient.get(`/categories/${slug}`).then(data),
}

// ─── Products ─────────────────────────────────────────────────────────────────
export const products = {
  list: (filters?: ProductFiltersParams & { q?: string; category_id?: string; category_slug?: string }): Promise<ProductsResponse> =>
    apiClient.get('/products', { params: filters }).then(data),

  getBySlug: (slug: string): Promise<Product> =>
    apiClient.get(`/products/${slug}`).then(data),

  getReviews: (
    productId: string,
    params?: { page?: number; page_size?: number }
  ): Promise<ReviewsResponse> =>
    apiClient.get(`/products/${productId}/reviews`, { params }).then(data),
}

// ─── Search ───────────────────────────────────────────────────────────────────
export const search = {
  search: (params: Record<string, any>): Promise<ProductsResponse> =>
    apiClient.get('/search', { params }).then(data),
}

// ─── Cart ─────────────────────────────────────────────────────────────────────
export const cart = {
  get: (): Promise<Cart> =>
    apiClient.get('/cart').then(data),

  addItem: (payload: { product_id: string; quantity: number; sku?: string }): Promise<Cart> =>
    apiClient.post('/cart/items', payload).then(data),

  updateItem: (cartItemId: string, quantity: number): Promise<Cart> =>
    apiClient.put(`/cart/items/${cartItemId}`, { quantity }).then(data),

  removeItem: (cartItemId: string): Promise<Cart> =>
    apiClient.delete(`/cart/items/${cartItemId}`).then(data),

  clear: (): Promise<Cart> =>
    apiClient.delete('/cart').then(data),
}

// ─── Checkout ─────────────────────────────────────────────────────────────────
// Backend routes: POST /checkout/session, GET /checkout/session/{id},
//   PUT /checkout/session/{id}/shipping-address, etc.
export const checkout = {
  createSession: (): Promise<CheckoutSession> =>
    apiClient.post('/checkout/session').then(data),

  getSession: (sessionId: string): Promise<CheckoutSession> =>
    apiClient.get(`/checkout/session/${sessionId}`).then(data),

  updateShippingAddress: (sessionId: string, addressId: string): Promise<CheckoutSession> =>
    apiClient.put(`/checkout/session/${sessionId}/shipping-address`, { address_id: addressId }).then(data),

  updateBillingAddress: (sessionId: string, addressId: string): Promise<CheckoutSession> =>
    apiClient.put(`/checkout/session/${sessionId}/billing-address`, { address_id: addressId }).then(data),

  updateShippingMethod: (sessionId: string, methodCode: string): Promise<CheckoutSession> =>
    apiClient.put(`/checkout/session/${sessionId}/shipping-method`, { shipping_method_code: methodCode }).then(data),

  updatePaymentMethod: (sessionId: string, methodCode: string): Promise<CheckoutSession> =>
    apiClient.put(`/checkout/session/${sessionId}/payment-method`, { payment_method_code: methodCode }).then(data),

  placeOrder: (sessionId: string, notes?: string): Promise<Order> =>
    apiClient.post(`/checkout/session/${sessionId}/place-order`, { notes }).then(data),
}

// ─── Orders ───────────────────────────────────────────────────────────────────
export const orders = {
  list: (params?: { page?: number; page_size?: number }): Promise<OrdersResponse> =>
    apiClient.get('/orders', { params }).then(data),

  getById: (orderId: string): Promise<Order> =>
    apiClient.get(`/orders/${orderId}`).then(data),
}

// ─── Account ──────────────────────────────────────────────────────────────────
export const account = {
  getProfile: (): Promise<CustomerProfile> =>
    apiClient.get('/account/profile').then(data),

  updateProfile: (payload: CustomerProfilePayload): Promise<CustomerProfile> =>
    apiClient.put('/account/profile', payload).then(data),

  getAddresses: (): Promise<Address[]> =>
    apiClient.get('/account/addresses').then(data),

  addAddress: (payload: AddressPayload): Promise<Address> =>
    apiClient.post('/account/addresses', payload).then(data),

  updateAddress: (addressId: string, payload: Partial<AddressPayload>): Promise<Address> =>
    apiClient.put(`/account/addresses/${addressId}`, payload).then(data),

  deleteAddress: (addressId: string): Promise<void> =>
    apiClient.delete(`/account/addresses/${addressId}`).then(data),

  getCheckoutDefaults: (): Promise<CheckoutDefaults> =>
    apiClient.get('/account/checkout-defaults').then(data),

  updateCheckoutDefaults: (payload: CheckoutDefaultsPayload): Promise<CheckoutDefaults> =>
    apiClient.put('/account/checkout-defaults', payload).then(data),
}

// ─── Reference ────────────────────────────────────────────────────────────────
export const reference = {
  getShippingMethods: (): Promise<ShippingMethod[]> =>
    apiClient.get('/shipping-methods').then(data),

  getPaymentMethods: (): Promise<PaymentMethod[]> =>
    apiClient.get('/payment-methods').then(data),
}

export default apiClient
