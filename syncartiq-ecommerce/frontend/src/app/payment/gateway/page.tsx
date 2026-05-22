'use client'

import { Suspense, useEffect, useState, useRef } from 'react'
import { useSearchParams, useRouter } from 'next/navigation'
import { useCart } from '@/context/CartContext'

// ─────────────────────────────────────────────────────────────────────────────
// Helpers
// ─────────────────────────────────────────────────────────────────────────────

const fmt = (n: number) =>
  new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 2 }).format(n)

function cardBrand(num: string) {
  if (num.startsWith('4')) return 'visa'
  if (num.startsWith('5') || num.startsWith('2')) return 'mastercard'
  if (num.startsWith('6')) return 'rupay'
  return 'generic'
}

function formatCardNumber(raw: string) {
  return raw.replace(/\D/g, '').slice(0, 16).replace(/(.{4})/g, '$1 ').trim()
}

function formatExpiry(raw: string) {
  const d = raw.replace(/\D/g, '').slice(0, 4)
  return d.length > 2 ? `${d.slice(0, 2)}/${d.slice(2)}` : d
}

// ─────────────────────────────────────────────────────────────────────────────
// Fake QR Code SVG (visual only, not scannable)
// ─────────────────────────────────────────────────────────────────────────────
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

function FakeQR({ upiId, amount }: { upiId: string; amount: number }) {
  return (
    <div className="flex flex-col items-center gap-3">
      <div className="bg-white p-3 rounded-2xl border-2 border-emerald-100 shadow-sm">
        <svg width="168" height="168" viewBox="0 0 21 21" xmlns="http://www.w3.org/2000/svg">
          {QR_PATTERN.map((row, y) =>
            row.map((cell, x) =>
              cell ? <rect key={`${x}-${y}`} x={x} y={y} width={1} height={1} fill="#0f172a" /> : null
            )
          )}
        </svg>
      </div>
      <p className="text-xs text-slate-500 text-center">
        Scan with any UPI app to pay<br />
        <span className="font-medium text-slate-700">{upiId}</span>
      </p>
      <p className="font-bold text-lg text-slate-900">{fmt(amount)}</p>
    </div>
  )
}

// ─────────────────────────────────────────────────────────────────────────────
// UPI Apps
// ─────────────────────────────────────────────────────────────────────────────
const UPI_APPS = [
  { name: 'GPay', color: '#4285F4', letter: 'G' },
  { name: 'PhonePe', color: '#5F259F', letter: 'P' },
  { name: 'Paytm', color: '#002970', letter: 'T' },
  { name: 'BHIM', color: '#00568D', letter: 'B' },
  { name: 'Amazon Pay', color: '#FF9900', letter: 'A' },
  { name: 'Cred', color: '#1A1A2E', letter: 'C' },
]

// ─────────────────────────────────────────────────────────────────────────────
// Banks for Net Banking
// ─────────────────────────────────────────────────────────────────────────────
const BANKS = [
  { code: 'SBI', name: 'State Bank of India', color: '#22569b' },
  { code: 'HDFC', name: 'HDFC Bank', color: '#004C8F' },
  { code: 'ICICI', name: 'ICICI Bank', color: '#F36F21' },
  { code: 'AXIS', name: 'Axis Bank', color: '#97144D' },
  { code: 'KOTAK', name: 'Kotak Mahindra', color: '#D0202C' },
  { code: 'PNB', name: 'Punjab National Bank', color: '#E31E24' },
  { code: 'BOB', name: 'Bank of Baroda', color: '#F7941D' },
  { code: 'CANARA', name: 'Canara Bank', color: '#006B3F' },
]

// ─────────────────────────────────────────────────────────────────────────────
// Card visual component
// ─────────────────────────────────────────────────────────────────────────────
function CardVisual({ number, name, expiry, cvv, flipped }: {
  number: string; name: string; expiry: string; cvv: string; flipped: boolean
}) {
  const brand = cardBrand(number)
  const displayNum = number.padEnd(19, '•').replace(/(.{4,4})/g, '$1 ').trim()

  return (
    <div className="relative w-full max-w-[340px] mx-auto h-48 mb-6" style={{ perspective: '1000px' }}>
      <div
        className="w-full h-full transition-all duration-500 relative"
        style={{ transformStyle: 'preserve-3d', transform: flipped ? 'rotateY(180deg)' : 'rotateY(0deg)' }}
      >
        {/* Front */}
        <div
          className="absolute inset-0 rounded-2xl p-6 flex flex-col justify-between shadow-xl"
          style={{ backfaceVisibility: 'hidden', background: 'linear-gradient(135deg, #059669 0%, #047857 60%, #065f46 100%)' }}
        >
          <div className="flex justify-between items-start">
            <div className="w-10 h-8 rounded bg-yellow-300/80 flex items-end pb-1">
              <div className="w-full h-4 bg-yellow-400/60 rounded" />
            </div>
            <span className="text-white/90 font-bold text-sm tracking-widest uppercase">
              {brand === 'visa' ? 'VISA' : brand === 'mastercard' ? '●● MC' : brand === 'rupay' ? 'RuPay' : ''}
            </span>
          </div>
          <div>
            <p className="text-white font-mono text-lg tracking-[0.2em] mb-3">{displayNum}</p>
            <div className="flex justify-between items-end">
              <div>
                <p className="text-white/60 text-[10px] uppercase">Card Holder</p>
                <p className="text-white font-medium text-sm tracking-wide">{name || 'YOUR NAME'}</p>
              </div>
              <div className="text-right">
                <p className="text-white/60 text-[10px] uppercase">Expires</p>
                <p className="text-white font-medium text-sm">{expiry || 'MM/YY'}</p>
              </div>
            </div>
          </div>
        </div>

        {/* Back */}
        <div
          className="absolute inset-0 rounded-2xl shadow-xl overflow-hidden"
          style={{ backfaceVisibility: 'hidden', transform: 'rotateY(180deg)', background: 'linear-gradient(135deg, #047857 0%, #065f46 100%)' }}
        >
          <div className="bg-slate-800 h-12 mt-6 w-full" />
          <div className="flex items-center justify-end gap-3 px-6 mt-4">
            <div className="flex-1 h-8 bg-white/20 rounded" />
            <div className="bg-white rounded px-4 py-1 text-slate-900 font-mono font-bold text-sm min-w-[60px] text-center">
              {cvv || '•••'}
            </div>
          </div>
          <p className="text-white/40 text-[9px] text-center mt-4 px-4">
            This is a mock payment card for demo purposes only
          </p>
        </div>
      </div>
    </div>
  )
}

// ─────────────────────────────────────────────────────────────────────────────
// Main Gateway Page (inner — needs Suspense because of useSearchParams)
// ─────────────────────────────────────────────────────────────────────────────
function PaymentGatewayInner() {
  const searchParams = useSearchParams()
  const router = useRouter()
  const { refreshCart } = useCart()

  const sessionId = searchParams.get('session_id') ?? ''
  const method    = searchParams.get('method') ?? 'UPI'
  const amount    = parseFloat(searchParams.get('amount') ?? '0')
  const returnTo  = searchParams.get('return') ?? 'storefront' // 'storefront' | 'chat'

  // Form state
  const [upiTab, setUpiTab] = useState<'qr' | 'id' | 'apps'>('qr')
  const [upiId, setUpiId] = useState('')
  const [upiVerified, setUpiVerified] = useState(false)
  const [verifying, setVerifying] = useState(false)
  const [selectedApp, setSelectedApp] = useState<string | null>(null)
  const [appRedirecting, setAppRedirecting] = useState(false)

  const [cardNumber, setCardNumber] = useState('')
  const [cardName, setCardName] = useState('')
  const [cardExpiry, setCardExpiry] = useState('')
  const [cardCvv, setCardCvv] = useState('')
  const [cvvFocused, setCvvFocused] = useState(false)

  const [selectedBank, setSelectedBank] = useState<string | null>(null)
  const [bankPassword, setBankPassword] = useState('')

  const [timer, setTimer] = useState(600) // 10 min countdown
  const timerRef = useRef<ReturnType<typeof setInterval> | null>(null)

  const [placing, setPlacing] = useState(false)
  const [error, setError] = useState('')

  // Redirect to login if not authenticated — preserve full URL as ?next= so
  // the login page can bounce the user back here after a successful sign-in.
  useEffect(() => {
    const token = localStorage.getItem('access_token')
    if (!token) {
      const next = encodeURIComponent(`/payment/gateway?${searchParams.toString()}`)
      router.replace(`/login?next=${next}`)
    }
  }, []) // eslint-disable-line react-hooks/exhaustive-deps

  // Countdown timer for QR
  useEffect(() => {
    timerRef.current = setInterval(() => setTimer((t) => (t > 0 ? t - 1 : 0)), 1000)
    return () => { if (timerRef.current) clearInterval(timerRef.current) }
  }, [])

  const timerDisplay = `${String(Math.floor(timer / 60)).padStart(2, '0')}:${String(timer % 60).padStart(2, '0')}`

  // Simulate UPI ID verification
  const handleVerifyUpi = () => {
    if (!upiId.includes('@')) { setError('Please enter a valid UPI ID (e.g. name@upi)'); return }
    setVerifying(true)
    setError('')
    setTimeout(() => { setVerifying(false); setUpiVerified(true) }, 1500)
  }

  // Simulate app redirect
  const handleAppPay = (appName: string) => {
    setSelectedApp(appName)
    setAppRedirecting(true)
    setTimeout(() => { setAppRedirecting(false) }, 2000)
  }

  // Complete payment → call place_order → redirect
  const handleCompletePayment = async () => {
    if (!sessionId) { setError('Missing session ID'); return }
    setPlacing(true)
    setError('')
    try {
      const token = localStorage.getItem('access_token')
      if (!token) {
        const next = encodeURIComponent(`/payment/gateway?${searchParams.toString()}`)
        router.replace(`/login?next=${next}`)
        return
      }
      const res = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000/api/v1'}/checkout/session/${sessionId}/place-order`,
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
          body: JSON.stringify({ notes: `Paid via mock gateway (${method})` }),
        }
      )
      if (!res.ok) {
        const err = await res.json().catch(() => ({}))
        throw new Error(err.detail ?? `Order failed (${res.status})`)
      }
      const order = await res.json()
      localStorage.removeItem('checkout_session_id')
      await refreshCart()
      if (returnTo === 'ai_chat') {
        const aiWebUrl = process.env.NEXT_PUBLIC_AI_ASSISTANT_URL ?? '/'
        window.location.href = aiWebUrl
      } else {
        router.push(`/order-confirmation/${order.order_id}`)
      }
    } catch (e: any) {
      setError(e.message ?? 'Payment failed. Please try again.')
      setPlacing(false)
    }
  }

  const isCardValid = cardNumber.replace(/\s/g, '').length === 16 && cardName.trim() && cardExpiry.length === 5 && cardCvv.length >= 3
  const isBankValid = selectedBank && bankPassword.length >= 6

  // ── UI helpers ──
  const methodLabel: Record<string, string> = {
    UPI: 'UPI', CREDIT_CARD: 'Credit Card', DEBIT_CARD: 'Debit Card',
    NET_BANKING: 'Net Banking', COD: 'Cash on Delivery',
  }

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col items-center justify-start py-8 px-4">

      {/* ── Header ── */}
      <div className="w-full max-w-md mb-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-lg bg-emerald-600 flex items-center justify-center">
              <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
              </svg>
            </div>
            <div>
              <p className="font-bold text-slate-900 text-sm leading-none">SynCartIQ</p>
              <p className="text-[10px] text-emerald-600 font-medium">Secure Checkout</p>
            </div>
          </div>
          <div className="flex items-center gap-1.5 text-xs text-slate-400">
            <svg className="w-3.5 h-3.5 text-emerald-500" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M5 9V7a5 5 0 0110 0v2a2 2 0 012 2v5a2 2 0 01-2 2H5a2 2 0 01-2-2v-5a2 2 0 012-2zm8-2v2H7V7a3 3 0 016 0z" clipRule="evenodd" />
            </svg>
            256-bit SSL
          </div>
        </div>
      </div>

      {/* ── Order summary card ── */}
      <div className="w-full max-w-md bg-white rounded-2xl border border-slate-100 shadow-sm p-4 mb-4 flex items-center justify-between">
        <div>
          <p className="text-xs text-slate-500 mb-0.5">Paying to</p>
          <p className="font-semibold text-slate-900">SynCartIQ Store</p>
        </div>
        <div className="text-right">
          <p className="text-xs text-slate-500 mb-0.5">Amount</p>
          <p className="text-xl font-bold text-emerald-700">{fmt(amount)}</p>
        </div>
      </div>

      {/* ── Payment method badge ── */}
      <div className="w-full max-w-md mb-4">
        <div className="inline-flex items-center gap-1.5 bg-emerald-50 border border-emerald-100 text-emerald-700 text-xs font-medium px-3 py-1.5 rounded-full">
          <span>💳</span> {methodLabel[method] ?? method}
        </div>
      </div>

      {/* ── Payment form card ── */}
      <div className="w-full max-w-md bg-white rounded-2xl border border-slate-100 shadow-sm p-6">

        {/* ════════ UPI ════════ */}
        {method === 'UPI' && (
          <div>
            {/* Tabs */}
            <div className="flex gap-1 bg-slate-100 p-1 rounded-xl mb-6">
              {([['qr', '⬛ QR Code'], ['id', '🔗 UPI ID'], ['apps', '📱 Apps']] as const).map(([tab, label]) => (
                <button
                  key={tab}
                  onClick={() => setUpiTab(tab)}
                  className={`flex-1 py-1.5 text-xs font-medium rounded-lg transition-colors ${upiTab === tab ? 'bg-white text-emerald-700 shadow-sm' : 'text-slate-500 hover:text-slate-700'}`}
                >
                  {label}
                </button>
              ))}
            </div>

            {upiTab === 'qr' && (
              <div className="flex flex-col items-center gap-4">
                <FakeQR upiId="syncartiq@ybl" amount={amount} />
                <div className="flex items-center gap-1.5 text-xs text-slate-500">
                  <span className={`font-mono font-bold ${timer < 60 ? 'text-red-500' : 'text-slate-700'}`}>{timerDisplay}</span>
                  <span>remaining</span>
                </div>
                <p className="text-xs text-slate-400 text-center">
                  Open any UPI app → Scan QR → Pay ₹{amount.toFixed(2)}
                </p>
              </div>
            )}

            {upiTab === 'id' && (
              <div className="space-y-4">
                <div>
                  <label className="block text-xs font-medium text-slate-600 mb-1.5">Enter your UPI ID</label>
                  <div className="flex gap-2">
                    <input
                      className="flex-1 border border-slate-200 rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                      placeholder="yourname@upi"
                      value={upiId}
                      onChange={(e) => { setUpiId(e.target.value); setUpiVerified(false) }}
                    />
                    <button
                      onClick={handleVerifyUpi}
                      disabled={verifying || upiVerified}
                      className="px-4 py-2.5 bg-emerald-600 hover:bg-emerald-700 text-white text-sm font-medium rounded-xl disabled:opacity-50 transition-colors whitespace-nowrap"
                    >
                      {verifying ? '...' : upiVerified ? '✓ Verified' : 'Verify'}
                    </button>
                  </div>
                </div>
                {upiVerified && (
                  <div className="bg-emerald-50 border border-emerald-100 rounded-xl p-3 flex items-center gap-2">
                    <svg className="w-4 h-4 text-emerald-600" fill="currentColor" viewBox="0 0 20 20">
                      <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                    </svg>
                    <div>
                      <p className="text-xs font-medium text-emerald-700">{upiId}</p>
                      <p className="text-[10px] text-emerald-600">UPI ID verified — ready to pay</p>
                    </div>
                  </div>
                )}
              </div>
            )}

            {upiTab === 'apps' && (
              <div>
                <p className="text-xs text-slate-500 mb-4">Choose your UPI app to pay {fmt(amount)}</p>
                <div className="grid grid-cols-3 gap-3">
                  {UPI_APPS.map((app) => (
                    <button
                      key={app.name}
                      onClick={() => handleAppPay(app.name)}
                      className={`flex flex-col items-center gap-2 p-3 border rounded-xl transition-all ${
                        selectedApp === app.name
                          ? 'border-emerald-400 bg-emerald-50'
                          : 'border-slate-200 hover:border-slate-300 hover:bg-slate-50'
                      }`}
                    >
                      <div
                        className="w-10 h-10 rounded-full flex items-center justify-center text-white font-bold text-sm"
                        style={{ backgroundColor: app.color }}
                      >
                        {app.letter}
                      </div>
                      <p className="text-[10px] text-slate-600 font-medium">{app.name}</p>
                    </button>
                  ))}
                </div>
                {appRedirecting && (
                  <div className="mt-4 bg-blue-50 border border-blue-100 rounded-xl p-3 text-xs text-blue-700 text-center">
                    Redirecting to <strong>{selectedApp}</strong>…<br />
                    <span className="text-[10px] text-blue-500">Complete payment in the app, then return here</span>
                  </div>
                )}
              </div>
            )}
          </div>
        )}

        {/* ════════ CREDIT / DEBIT CARD ════════ */}
        {(method === 'CREDIT_CARD' || method === 'DEBIT_CARD') && (
          <div>
            <CardVisual
              number={cardNumber}
              name={cardName}
              expiry={cardExpiry}
              cvv={cardCvv}
              flipped={cvvFocused}
            />
            <div className="space-y-4">
              <div>
                <label className="block text-xs font-medium text-slate-600 mb-1.5">Card Number</label>
                <input
                  className="w-full border border-slate-200 rounded-xl px-4 py-2.5 text-sm font-mono focus:outline-none focus:ring-2 focus:ring-emerald-500"
                  placeholder="4111 1111 1111 1111"
                  value={cardNumber}
                  maxLength={19}
                  onChange={(e) => setCardNumber(formatCardNumber(e.target.value))}
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-600 mb-1.5">Cardholder Name</label>
                <input
                  className="w-full border border-slate-200 rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                  placeholder="Name as on card"
                  value={cardName}
                  onChange={(e) => setCardName(e.target.value.toUpperCase())}
                />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-medium text-slate-600 mb-1.5">Expiry (MM/YY)</label>
                  <input
                    className="w-full border border-slate-200 rounded-xl px-4 py-2.5 text-sm font-mono focus:outline-none focus:ring-2 focus:ring-emerald-500"
                    placeholder="MM/YY"
                    value={cardExpiry}
                    maxLength={5}
                    onChange={(e) => setCardExpiry(formatExpiry(e.target.value))}
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-slate-600 mb-1.5">CVV</label>
                  <input
                    className="w-full border border-slate-200 rounded-xl px-4 py-2.5 text-sm font-mono focus:outline-none focus:ring-2 focus:ring-emerald-500"
                    placeholder="•••"
                    type="password"
                    maxLength={4}
                    value={cardCvv}
                    onChange={(e) => setCardCvv(e.target.value.replace(/\D/g, '').slice(0, 4))}
                    onFocus={() => setCvvFocused(true)}
                    onBlur={() => setCvvFocused(false)}
                  />
                </div>
              </div>
              <div className="flex items-center gap-1.5 text-[10px] text-slate-400">
                <svg className="w-3 h-3" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M5 9V7a5 5 0 0110 0v2a2 2 0 012 2v5a2 2 0 01-2 2H5a2 2 0 01-2-2v-5a2 2 0 012-2zm8-2v2H7V7a3 3 0 016 0z" clipRule="evenodd" />
                </svg>
                Your card details are simulated — no real data is transmitted
              </div>
            </div>
          </div>
        )}

        {/* ════════ NET BANKING ════════ */}
        {method === 'NET_BANKING' && (
          <div>
            <p className="text-sm text-slate-600 mb-4">Select your bank</p>
            <div className="grid grid-cols-2 gap-2 mb-4">
              {BANKS.map((bank) => (
                <button
                  key={bank.code}
                  onClick={() => setSelectedBank(bank.code)}
                  className={`flex items-center gap-2.5 p-3 border rounded-xl text-left transition-all ${
                    selectedBank === bank.code
                      ? 'border-emerald-500 bg-emerald-50'
                      : 'border-slate-200 hover:border-slate-300'
                  }`}
                >
                  <div
                    className="w-7 h-7 rounded flex items-center justify-center text-white text-[10px] font-bold flex-shrink-0"
                    style={{ backgroundColor: bank.color }}
                  >
                    {bank.code.slice(0, 2)}
                  </div>
                  <p className="text-xs font-medium text-slate-700 leading-tight">{bank.name}</p>
                </button>
              ))}
            </div>
            {selectedBank && (
              <div className="border-t border-slate-100 pt-4">
                <label className="block text-xs font-medium text-slate-600 mb-1.5">Net Banking Password</label>
                <input
                  type="password"
                  className="w-full border border-slate-200 rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                  placeholder="Enter your bank password"
                  value={bankPassword}
                  onChange={(e) => setBankPassword(e.target.value)}
                />
              </div>
            )}
          </div>
        )}

        {/* ════════ COD ════════ */}
        {method === 'COD' && (
          <div className="text-center py-4">
            <div className="w-16 h-16 bg-amber-50 rounded-full flex items-center justify-center mx-auto mb-4 border-2 border-amber-100">
              <span className="text-3xl">💵</span>
            </div>
            <h3 className="font-semibold text-slate-900 mb-2">Cash on Delivery</h3>
            <p className="text-sm text-slate-500 leading-relaxed mb-4">
              Pay <strong className="text-slate-700">{fmt(amount)}</strong> in cash when your order is delivered.
              Please keep exact change ready.
            </p>
            <div className="bg-amber-50 border border-amber-100 rounded-xl p-3 text-xs text-amber-700">
              ⚠️ Our delivery agent will carry a payment receipt for your records.
            </div>
          </div>
        )}

        {/* ── Complete Payment button ── */}
        <div className="mt-6">
          {error && (
            <div className="mb-4 bg-red-50 border border-red-100 text-red-700 text-sm px-4 py-3 rounded-xl">
              {error}
            </div>
          )}
          <button
            onClick={handleCompletePayment}
            disabled={
              placing ||
              (method === 'UPI' && upiTab === 'id' && !upiVerified) ||
              ((method === 'CREDIT_CARD' || method === 'DEBIT_CARD') && !isCardValid) ||
              (method === 'NET_BANKING' && !isBankValid)
            }
            className="w-full bg-emerald-600 hover:bg-emerald-700 disabled:opacity-40 disabled:cursor-not-allowed text-white font-bold py-4 rounded-xl text-base transition-colors shadow-lg shadow-emerald-100 flex items-center justify-center gap-2"
          >
            {placing ? (
              <>
                <svg className="animate-spin w-4 h-4" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                </svg>
                Processing…
              </>
            ) : (
              <>
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M5 13l4 4L19 7" />
                </svg>
                {method === 'COD' ? `Confirm Order · ${fmt(amount)}` : `Complete Payment · ${fmt(amount)}`}
              </>
            )}
          </button>

          {(method === 'UPI' && upiTab === 'qr') && (
            <p className="text-xs text-center text-slate-400 mt-2">
              After scanning and paying in your UPI app, click Complete Payment above
            </p>
          )}
          {(method === 'UPI' && upiTab === 'apps') && selectedApp && !appRedirecting && (
            <p className="text-xs text-center text-slate-400 mt-2">
              After paying in {selectedApp}, click Complete Payment above
            </p>
          )}
        </div>
      </div>

      {/* ── Cancel link ── */}
      <div className="w-full max-w-md mt-4 text-center">
        <button
          onClick={() => router.back()}
          className="text-xs text-slate-400 hover:text-slate-600 transition-colors"
        >
          ← Cancel and go back to review
        </button>
      </div>

      {/* ── Security footer ── */}
      <div className="w-full max-w-md mt-6 flex items-center justify-center gap-4 text-[10px] text-slate-400">
        <span>🔒 Secured by SynCartIQ</span>
        <span>·</span>
        <span>Mock Gateway v1.0</span>
        <span>·</span>
        <span>No real money is charged</span>
      </div>
    </div>
  )
}

export default function PaymentGatewayPage() {
  return (
    <Suspense fallback={
      <div className="min-h-screen bg-slate-50 flex items-center justify-center">
        <div className="flex gap-1.5">
          <span className="w-2 h-2 rounded-full bg-emerald-500 animate-bounce" style={{ animationDelay: '0ms' }} />
          <span className="w-2 h-2 rounded-full bg-emerald-500 animate-bounce" style={{ animationDelay: '120ms' }} />
          <span className="w-2 h-2 rounded-full bg-emerald-500 animate-bounce" style={{ animationDelay: '240ms' }} />
        </div>
      </div>
    }>
      <PaymentGatewayInner />
    </Suspense>
  )
}
