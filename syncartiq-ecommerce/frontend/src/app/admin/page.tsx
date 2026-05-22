'use client'

import { useEffect, useState } from 'react'
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, Legend,
} from 'recharts'
import { adminApi, DashboardStats, AnalyticsData } from '@/lib/adminApi'

const INR = (v: number) =>
  new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(v)

const COLORS = ['#10b981', '#3b82f6', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899', '#14b8a6', '#f97316']

const STATUS_LABEL: Record<string, string> = {
  delivered: 'Delivered',
  cancelled: 'Cancelled',
  returned: 'Returned',
  partially_returned: 'Part. Returned',
  processing: 'Processing',
  shipped: 'Shipped',
}

function StatCard({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-6">
      <p className="text-sm text-gray-500 font-medium mb-1">{label}</p>
      <p className="text-3xl font-bold text-gray-900">{value}</p>
    </div>
  )
}

function ChartCard({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-6">
      <h2 className="text-gray-800 font-semibold mb-4">{title}</h2>
      {children}
    </div>
  )
}

interface RevenueTooltipProps {
  active?: boolean
  payload?: Array<{ value: number; name: string }>
  label?: string
}

function RevenueTooltip({ active, payload, label }: RevenueTooltipProps) {
  if (!active || !payload?.length) return null
  return (
    <div className="bg-white border border-gray-100 rounded-xl shadow-lg p-3 text-sm">
      <p className="font-semibold text-gray-700 mb-1">{label}</p>
      <p className="text-emerald-600">Revenue: {INR(payload[0]?.value ?? 0)}</p>
      <p className="text-blue-500">Orders: {payload[1]?.value ?? 0}</p>
    </div>
  )
}

interface PieTooltipProps {
  active?: boolean
  payload?: Array<{ name: string; value: number }>
}

function PieTooltip({ active, payload }: PieTooltipProps) {
  if (!active || !payload?.length) return null
  return (
    <div className="bg-white border border-gray-100 rounded-xl shadow-lg p-3 text-sm">
      <p className="font-semibold text-gray-700">{payload[0].name}</p>
      <p className="text-gray-600">{INR(payload[0].value)}</p>
    </div>
  )
}

function StatusTooltip({ active, payload }: PieTooltipProps) {
  if (!active || !payload?.length) return null
  return (
    <div className="bg-white border border-gray-100 rounded-xl shadow-lg p-3 text-sm">
      <p className="font-semibold text-gray-700">{STATUS_LABEL[payload[0].name] ?? payload[0].name}</p>
      <p className="text-gray-600">{payload[0].value} orders</p>
    </div>
  )
}

export default function AdminDashboard() {
  const [stats, setStats] = useState<DashboardStats | null>(null)
  const [analytics, setAnalytics] = useState<AnalyticsData | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    Promise.all([adminApi.getDashboard(), adminApi.getAnalytics()])
      .then(([s, a]) => { setStats(s); setAnalytics(a) })
      .catch(() => setError('Failed to load dashboard data.'))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <div className="text-gray-400 text-sm">Loading…</div>
  if (error)   return <div className="text-red-600 text-sm">{error}</div>
  if (!stats || !analytics) return null

  // Shorten product names for bar chart
  const topProductsData = analytics.top_products.map(p => ({
    ...p,
    short: p.name.length > 22 ? p.name.slice(0, 22) + '…' : p.name,
  }))

  const statusData = analytics.order_status.map(s => ({
    name: s.status,
    value: s.count,
    label: STATUS_LABEL[s.status] ?? s.status,
  }))

  return (
    <div className="space-y-6">
      {/* ── KPI cards ── */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        <StatCard label="Active Products" value={stats.product_count} />
        <StatCard label="Total Orders" value={stats.order_count} />
        <StatCard label="Customers" value={stats.customer_count} />
        <StatCard label="Revenue (excl. cancelled)" value={INR(stats.total_revenue)} />
      </div>

      {/* ── Row 1: Monthly revenue bar + Order status pie ── */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        <div className="lg:col-span-2">
          <ChartCard title="Monthly Revenue (last 12 months)">
            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={analytics.monthly_revenue} margin={{ top: 4, right: 8, left: 0, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f3f4f6" />
                <XAxis dataKey="month" tick={{ fontSize: 11 }} />
                <YAxis
                  yAxisId="rev"
                  tickFormatter={(v) => `₹${(v / 1000).toFixed(0)}k`}
                  tick={{ fontSize: 11 }}
                  width={52}
                />
                <YAxis yAxisId="ord" orientation="right" tick={{ fontSize: 11 }} width={32} />
                <Tooltip content={<RevenueTooltip />} />
                <Bar yAxisId="rev" dataKey="revenue" fill="#10b981" radius={[4, 4, 0, 0]} name="Revenue" />
                <Bar yAxisId="ord" dataKey="orders"  fill="#93c5fd" radius={[4, 4, 0, 0]} name="Orders" />
              </BarChart>
            </ResponsiveContainer>
          </ChartCard>
        </div>

        <ChartCard title="Orders by Status">
          <ResponsiveContainer width="100%" height={260}>
            <PieChart>
              <Pie
                data={statusData}
                dataKey="value"
                nameKey="label"
                cx="50%"
                cy="45%"
                outerRadius={90}
                innerRadius={50}
                paddingAngle={2}
              >
                {statusData.map((_, i) => (
                  <Cell key={i} fill={COLORS[i % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip content={<StatusTooltip />} />
              <Legend
                formatter={(value) => <span className="text-xs text-gray-600">{value}</span>}
                iconSize={10}
              />
            </PieChart>
          </ResponsiveContainer>
        </ChartCard>
      </div>

      {/* ── Row 2: Top products bar + Category revenue pie ── */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        <div className="lg:col-span-2">
          <ChartCard title="Top 10 Products by Revenue">
            <ResponsiveContainer width="100%" height={300}>
              <BarChart
                data={topProductsData}
                layout="vertical"
                margin={{ top: 4, right: 16, left: 8, bottom: 0 }}
              >
                <CartesianGrid strokeDasharray="3 3" stroke="#f3f4f6" horizontal={false} />
                <XAxis
                  type="number"
                  tickFormatter={(v) => `₹${(v / 1000).toFixed(0)}k`}
                  tick={{ fontSize: 11 }}
                />
                <YAxis type="category" dataKey="short" width={150} tick={{ fontSize: 11 }} />
                <Tooltip
                  formatter={(v) => [INR(Number(v)), 'Revenue']}
                  labelFormatter={(label) => topProductsData.find(p => p.short === label)?.name ?? label}
                />
                <Bar dataKey="revenue" radius={[0, 4, 4, 0]}>
                  {topProductsData.map((_, i) => (
                    <Cell key={i} fill={COLORS[i % COLORS.length]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </ChartCard>
        </div>

        <ChartCard title="Revenue by Category">
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={analytics.category_revenue}
                dataKey="revenue"
                nameKey="category"
                cx="50%"
                cy="42%"
                outerRadius={95}
                innerRadius={48}
                paddingAngle={2}
              >
                {analytics.category_revenue.map((_, i) => (
                  <Cell key={i} fill={COLORS[i % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip content={<PieTooltip />} />
              <Legend
                formatter={(value) => <span className="text-xs text-gray-600">{value}</span>}
                iconSize={10}
              />
            </PieChart>
          </ResponsiveContainer>
        </ChartCard>
      </div>
    </div>
  )
}
