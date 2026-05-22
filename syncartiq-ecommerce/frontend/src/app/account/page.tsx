'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'
import { orders as ordersApi } from '@/lib/api'
import { useAuth } from '@/context/AuthContext'
import { Order } from '@/types'
import { formatPrice, formatDate, orderStatusColor } from '@/lib/utils'

export default function AccountOverviewPage() {
  const { user } = useAuth()
  const [recentOrders, setRecentOrders] = useState<Order[]>([])

  useEffect(() => {
    ordersApi.list({ page: 1, page_size: 3 }).then(data => setRecentOrders(data.items)).catch(() => {})
  }, [])

  return (
    <div className="space-y-6">
      {/* Welcome */}
      <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-6">
        <h1 className="text-xl font-bold text-gray-900">
          Welcome back{user?.first_name ? `, ${user.first_name}` : ''}! 👋
        </h1>
        <p className="text-gray-500 text-sm mt-1">Manage your orders, addresses, and account settings.</p>
      </div>

      {/* Quick links */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        {[
          { href: '/account/orders', label: 'My Orders', icon: '📦', desc: 'Track and view orders' },
          { href: '/account/addresses', label: 'Addresses', icon: '📍', desc: 'Manage saved addresses' },
          { href: '/account/profile', label: 'Profile', icon: '👤', desc: 'Update your details' },
        ].map(item => (
          <Link key={item.href} href={item.href} className="bg-white rounded-xl border border-gray-100 shadow-sm p-5 hover:border-emerald-200 hover:shadow-md transition-all group">
            <span className="text-2xl mb-2 block">{item.icon}</span>
            <p className="font-semibold text-gray-900 text-sm group-hover:text-emerald-700 transition-colors">{item.label}</p>
            <p className="text-xs text-gray-400 mt-0.5">{item.desc}</p>
          </Link>
        ))}
      </div>

      {/* Recent orders */}
      {recentOrders.length > 0 && (
        <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-6">
          <div className="flex items-center justify-between mb-5">
            <h2 className="font-bold text-gray-900">Recent Orders</h2>
            <Link href="/account/orders" className="text-sm text-emerald-600 hover:text-emerald-700 font-medium">View all →</Link>
          </div>
          <div className="space-y-3">
            {recentOrders.map(order => (
              <Link key={order.order_id} href={`/account/orders/${order.order_id}`} className="flex items-center justify-between p-4 bg-gray-50 rounded-xl hover:bg-gray-100 transition-colors">
                <div>
                  <p className="font-medium text-sm text-gray-900">{order.order_number}</p>
                  <p className="text-xs text-gray-400">{order.order_date ? formatDate(order.order_date) : '—'}</p>
                </div>
                <div className="text-right">
                  <span className={`text-xs font-medium px-2 py-0.5 rounded-full ${orderStatusColor(order.order_status)}`}>
                    {order.order_status}
                  </span>
                  <p className="text-sm font-semibold text-gray-900 mt-1">{formatPrice(order.grand_total)}</p>
                </div>
              </Link>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
