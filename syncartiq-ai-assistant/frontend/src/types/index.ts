export interface User {
  app_user_id: string
  email: string
  first_name: string
  last_name: string
  display_name?: string
}

export interface Message {
  role: 'user' | 'assistant'
  content: string
  timestamp: number
}

export interface ChatSession {
  id: string           // session_id returned by AI backend
  title: string        // first user message (truncated to 40 chars)
  createdAt: number
  updatedAt: number
  messages: Message[]
}

export interface ReplenishmentItem {
  product_id: string
  product_name: string
  sku: string
  brand_name: string
  price_inr: number
  avg_usage_days: number
  days_since_purchase: number
  urgency_score: number
  status: 'overdue' | 'upcoming'
}

export interface LoginPayload {
  email: string
  password: string
}

export interface AuthResponse {
  access_token: string
  token_type: string
  user: User
}
