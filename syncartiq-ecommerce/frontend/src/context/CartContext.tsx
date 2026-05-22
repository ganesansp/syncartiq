'use client'

import React, {
  createContext,
  useContext,
  useEffect,
  useState,
  useCallback,
  ReactNode,
} from 'react'
import { cart as cartApi } from '@/lib/api'
import { Cart } from '@/types'
import { useAuth } from './AuthContext'

interface CartContextValue {
  cart: Cart | null
  itemCount: number
  isLoading: boolean
  miniCartOpen: boolean
  openMiniCart: () => void
  closeMiniCart: () => void
  addItem: (productId: string, quantity: number, sku?: string) => Promise<void>
  updateItem: (cartItemId: string, quantity: number) => Promise<void>
  removeItem: (cartItemId: string) => Promise<void>
  refreshCart: () => Promise<void>
  clearCart: () => Promise<void>
}

const CartContext = createContext<CartContextValue | undefined>(undefined)

export function CartProvider({ children }: { children: ReactNode }) {
  const { isAuthenticated } = useAuth()
  const [cart, setCart] = useState<Cart | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [miniCartOpen, setMiniCartOpen] = useState(false)

  const openMiniCart = useCallback(() => setMiniCartOpen(true), [])
  const closeMiniCart = useCallback(() => setMiniCartOpen(false), [])

  const refreshCart = useCallback(async () => {
    if (!isAuthenticated) {
      setCart(null)
      return
    }
    setIsLoading(true)
    try {
      const c = await cartApi.get()
      setCart(c)
    } catch {
      setCart(null)
    } finally {
      setIsLoading(false)
    }
  }, [isAuthenticated])

  // Fetch cart when auth state changes
  useEffect(() => {
    refreshCart()
  }, [refreshCart])

  const addItem = useCallback(
    async (productId: string, quantity: number, sku?: string) => {
      setIsLoading(true)
      try {
        const updated = await cartApi.addItem({ product_id: productId, quantity, sku })
        setCart(updated)
        setMiniCartOpen(true)
      } finally {
        setIsLoading(false)
      }
    },
    []
  )

  const updateItem = useCallback(
    async (cartItemId: string, quantity: number) => {
      setIsLoading(true)
      try {
        const updated = await cartApi.updateItem(cartItemId, quantity)
        setCart(updated)
      } finally {
        setIsLoading(false)
      }
    },
    []
  )

  const removeItem = useCallback(async (cartItemId: string) => {
    setIsLoading(true)
    try {
      const updated = await cartApi.removeItem(cartItemId)
      setCart(updated)
    } finally {
      setIsLoading(false)
    }
  }, [])

  const clearCart = useCallback(async () => {
    setIsLoading(true)
    try {
      await cartApi.clear()
      setCart(null)
    } finally {
      setIsLoading(false)
    }
  }, [])

  const itemCount = cart?.item_count ?? 0

  return (
    <CartContext.Provider
      value={{
        cart,
        itemCount,
        isLoading,
        miniCartOpen,
        openMiniCart,
        closeMiniCart,
        addItem,
        updateItem,
        removeItem,
        refreshCart,
        clearCart,
      }}
    >
      {children}
    </CartContext.Provider>
  )
}

export function useCart(): CartContextValue {
  const ctx = useContext(CartContext)
  if (!ctx) throw new Error('useCart must be used within CartProvider')
  return ctx
}
