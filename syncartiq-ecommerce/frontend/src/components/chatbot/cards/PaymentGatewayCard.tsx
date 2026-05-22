'use client'

import { useState, useEffect, useRef } from 'react'
import { useCart } from '@/context/CartContext'
import type { PaymentGatewayData } from '@/lib/message-parser'

const API = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000/api/v1'

const QR_PATTERN = [
  [1,1,1,1,1,1,1,0,1,0,1,0,1,0,1,1,1,1,1,1,1],
  [1,0,0,0,0,0,1,0,0,1,0,1,0,0,1,0,0,0,0,0,1],
  [1,0,1,1,1,0,1,0,1,0,1,0,1,0,1,0,1,1,1,0,1],
  [1,0,1,1,1,0,1,0,0,1,1,0,0,1,1,0,1,1,1,0,1],
  [1,0,1,1,1,0,1,0,1,0,0,1,1,0,1,0,1,1,1,0,1],
  [1,0,0,0,0,0,1,0,0,1,0,1,0,1,1,0,0,0,0,0,1],
  [1,1,1,1,1,1,1,0,1,0,1,0,1,0,1,1,1,1,1,1,1],
  [0,0,0,0,0,0,0,0,1,1,0,1,0,0,0,0,0,0,0,0,0],
  [1,0,1,1,0,1,1,1,0,0,1,0,1,1,0,1,0,1,1,0,1],
  [0,1,0,0,1,0,0,1,1,0,0,1,0,0,1,0,1,0,0,1,0],
  [1,0,1,0,1,1,1,0,0,1,1,0,1,0,1,1,0,1,0,1,1],
  [0,1,0,1,0,0,0,1,1,0,0,1,1,0,0,1,0,0,1,0,0],
  [1,1,0,1,1,0,1,0,1,1,0,0,1,1,0,1,1,0,1,0,1],
  [0,0,0,0,0,0,0,0,1,0,1,0,0,1,0,0,0,1,0,1,0],
  [1,1,1,1,1,1,1,0,0,1,0,1,1,0,1,0,1,1,0,0,1],
  [1,0,0,0,0,0,1,0,1,0,0,1,0,1,0,1,0,0,1,1,0],
  [1,0,1,1,1,0,1,1,0,1,1,0,1,0,1,0,1,0,0,1,1],
  [1,0,1,1,1,0,1,0,1,0,0,1,0,1,0,1,0,1,1,0,0],
  [1,0,1,1,1,0,1,0,0,1,1,0,1,0,1,0,1,0,1,0,1],
  [1,0,0,0,0,0,1,0,1,0,0,1,0,1,0,0,0,1,0,1,0],
  [1,1,1,1,1,1,1,0,0,1,1,0,1,1,0,1,1,0,1,0,1],
]

const UPI_APPS = [
  { name: 'GPay', color: '#4285F4', letter: 'G' },
  { name: 'PhonePe', color: '#5F259F', letter: 'P' },
  { name: 'Paytm', color: '#002970', letter: 'T' },
  { name: 'BHIM', color: '#00568D', letter: 'B' },
  { name: 'Amazon Pay', color: '#FF9900', letter: 'A' },
  { name: 'Cred', color: '#1A1A2E', letter: 'C' },
]

function INR(n: number) {
  return '₹' + n.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

interface Props {
  data: PaymentGatewayData
}

export default function PaymentGatewayCard({ data }: Props) {
  const { session_id, method, amount } = data
  const { refreshCart } = useCart()

  const [upiTab, setUpiTab] = useState<'qr' | 'id' | 'apps'>('qr')
  const [upiId, setUpiId] = useState('')
  const [upiVerified, setUpiVerified] = useState(false)
  const [verifying, setVerifying] = useState(false)
  const [selectedApp, setSelectedApp] = useState<string | null>(null)
  const [appRedirecting, setAppRedirecting] = useState(false)

  const [timer, setTimer] = useState(600)
  const timerRef = useRef<ReturnType<typeof setInterval> | null>(null)

  const [placing, setPlacing] = useState(false)
  const [orderId, setOrderId] = useState<string | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    timerRef.current = setInterval(() => setTimer((t) => (t > 0 ? t - 1 : 0)), 1000)
    return () => { if (timerRef.current) clearInterval(timerRef.current) }
  }, [])

  const timerDisplay = `${String(Math.floor(timer / 60)).padStart(2, '0')}:${String(timer % 60).padStart(2, '0')}`

  const handleVerifyUpi = () => {
    if (!upiId.includes('@')) { setError('Enter a valid UPI ID (e.g. name@upi)'); return }
    setVerifying(true); setError('')
    setTimeout(() => { setVerifying(false); setUpiVerified(true) }, 1500)
  }

  const handleAppPay = (appName: string) => {
    setSelectedApp(appName); setAppRedirecting(true)
    setTimeout(() => setAppRedirecting(false), 2000)
  }

  const handleComplete = async () => {
    if (!session_id) { setError('Missing session ID'); return }
    setPlacing(true); setError('')
    try {
      const token = localStorage.getItem('access_token')
      if (!token) { setError('Please log in to complete payment'); setPlacing(false); return }
      const res = await fetch(`${API}/checkout/session/${session_id}/place-order`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
        body: JSON.stringify({ notes: `Paid via mock gateway (${method})` }),
      })
      if (!res.ok) {
        const err = await res.json().catch(() => ({}))
        throw new Error(err.detail ?? `Order failed (${res.status})`)
      }
      const order = await res.json()
      localStorage.removeItem('checkout_session_id')
      await refreshCart()
      setOrderId(order.order_id)
    } catch (e: any) {
      setError(e.message ?? 'Payment failed. Please try again.')
      setPlacing(false)
    }
  }

  if (orderId) {
    return (
      <div className="mt-1 bg-white rounded-xl border border-emerald-100 shadow-sm overflow-hidden w-full">
        <div className="bg-emerald-600 px-3 py-2">
          <p className="text-white font-semibold text-xs">Order Confirmed</p>
        </div>
        <div className="p-4 text-center space-y-2">
          <span className="text-3xl">🎉</span>
          <p className="text-sm font-semibold text-gray-900">Your order is confirmed!</p>
          <p className="text-xs text-gray-500">Thank you for shopping with SynCartIQ. I hope you love it 😊</p>
          <a
            href="/account/orders"
            className="block w-full mt-2 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-xs transition-colors"
          >
            View your orders →
          </a>
        </div>
      </div>
    )
  }

  const canPay = !placing &&
    !(method === 'UPI' && upiTab === 'id' && !upiVerified)

  return (
    <div className="mt-1 bg-white rounded-xl border border-gray-100 shadow-sm overflow-hidden w-full">
      {/* Header */}
      <div className="bg-slate-800 px-3 py-2 flex items-center justify-between">
        <div className="flex items-center gap-1.5">
          <svg className="w-3.5 h-3.5 text-emerald-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
          </svg>
          <p className="text-white font-semibold text-xs">Secure Payment</p>
        </div>
        <p className="text-emerald-400 font-bold text-sm">{INR(amount)}</p>
      </div>

      <div className="p-3">
        {/* UPI */}
        {method === 'UPI' && (
          <div>
            {/* Tabs */}
            <div className="flex gap-1 bg-gray-100 p-1 rounded-lg mb-3">
              {([['qr', '⬛ QR'], ['id', '🔗 UPI ID'], ['apps', '📱 Apps']] as const).map(([tab, label]) => (
                <button key={tab} onClick={() => setUpiTab(tab)}
                  className={`flex-1 py-1 text-[10px] font-medium rounded-md transition-colors ${upiTab === tab ? 'bg-white text-emerald-700 shadow-sm' : 'text-gray-500 hover:text-gray-700'}`}>
                  {label}
                </button>
              ))}
            </div>

            {upiTab === 'qr' && (
              <div className="flex flex-col items-center gap-2">
                <div className="bg-white p-2 rounded-xl border border-emerald-100 shadow-sm">
                  <svg width="120" height="120" viewBox="0 0 21 21" xmlns="http://www.w3.org/2000/svg">
                    {QR_PATTERN.map((row, y) =>
                      row.map((cell, x) =>
                        cell ? <rect key={`${x}-${y}`} x={x} y={y} width={1} height={1} fill="#0f172a" /> : null
                      )
                    )}
                  </svg>
                </div>
                <p className="text-[10px] text-gray-500 text-center">
                  Scan with any UPI app · <span className="font-mono font-medium text-gray-700">syncartiq@ybl</span>
                </p>
                <p className={`text-xs font-mono font-bold ${timer < 60 ? 'text-red-500' : 'text-gray-600'}`}>
                  {timerDisplay} remaining
                </p>
              </div>
            )}

            {upiTab === 'id' && (
              <div className="space-y-2">
                <div className="flex gap-1.5">
                  <input
                    className="flex-1 border border-gray-200 rounded-lg px-3 py-1.5 text-xs focus:outline-none focus:ring-2 focus:ring-emerald-500"
                    placeholder="yourname@upi"
                    value={upiId}
                    onChange={(e) => { setUpiId(e.target.value); setUpiVerified(false) }}
                  />
                  <button onClick={handleVerifyUpi} disabled={verifying || upiVerified}
                    className="px-3 py-1.5 bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-medium rounded-lg disabled:opacity-50 transition-colors whitespace-nowrap">
                    {verifying ? '…' : upiVerified ? '✓' : 'Verify'}
                  </button>
                </div>
                {upiVerified && (
                  <div className="bg-emerald-50 border border-emerald-100 rounded-lg p-2 text-[10px] text-emerald-700 flex items-center gap-1.5">
                    <svg className="w-3 h-3" fill="currentColor" viewBox="0 0 20 20">
                      <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                    </svg>
                    {upiId} — verified
                  </div>
                )}
              </div>
            )}

            {upiTab === 'apps' && (
              <div>
                <div className="grid grid-cols-3 gap-2">
                  {UPI_APPS.map((app) => (
                    <button key={app.name} onClick={() => handleAppPay(app.name)}
                      className={`flex flex-col items-center gap-1.5 p-2 border rounded-lg transition-all ${selectedApp === app.name ? 'border-emerald-400 bg-emerald-50' : 'border-gray-200 hover:border-gray-300'}`}>
                      <div className="w-8 h-8 rounded-full flex items-center justify-center text-white font-bold text-xs" style={{ backgroundColor: app.color }}>
                        {app.letter}
                      </div>
                      <p className="text-[9px] text-gray-600 font-medium">{app.name}</p>
                    </button>
                  ))}
                </div>
                {appRedirecting && (
                  <div className="mt-2 bg-blue-50 border border-blue-100 rounded-lg p-2 text-[10px] text-blue-700 text-center">
                    Redirecting to {selectedApp}… Complete payment in the app, then click below.
                  </div>
                )}
              </div>
            )}
          </div>
        )}

        {/* COD */}
        {method === 'COD' && (
          <div className="text-center py-3">
            <span className="text-3xl">💵</span>
            <p className="text-xs font-semibold text-gray-900 mt-2">Cash on Delivery</p>
            <p className="text-[10px] text-gray-500 mt-1">Pay {INR(amount)} when your order arrives.</p>
          </div>
        )}

        {/* Other methods — generic confirm */}
        {method !== 'UPI' && method !== 'COD' && (
          <div className="py-2 text-center">
            <p className="text-xs text-gray-600">Click below to confirm your {method.replace('_', ' ').toLowerCase()} payment of {INR(amount)}.</p>
          </div>
        )}

        {/* Error */}
        {error && (
          <div className="mt-2 bg-red-50 border border-red-100 text-red-700 text-[10px] px-3 py-2 rounded-lg">
            {error}
          </div>
        )}

        {/* Complete Payment button */}
        <button onClick={handleComplete} disabled={!canPay}
          className="w-full mt-3 bg-emerald-600 hover:bg-emerald-700 disabled:opacity-40 disabled:cursor-not-allowed text-white font-bold py-2.5 rounded-xl text-xs transition-colors flex items-center justify-center gap-1.5">
          {placing ? (
            <>
              <svg className="animate-spin w-3.5 h-3.5" fill="none" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
              </svg>
              Processing…
            </>
          ) : (
            <>
              <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M5 13l4 4L19 7" />
              </svg>
              {method === 'COD' ? `Confirm Order · ${INR(amount)}` : `Complete Payment · ${INR(amount)}`}
            </>
          )}
        </button>

        {method === 'UPI' && upiTab === 'qr' && (
          <p className="text-[10px] text-center text-gray-400 mt-1.5">
            After scanning in your UPI app, click Complete Payment above
          </p>
        )}
      </div>
    </div>
  )
}
