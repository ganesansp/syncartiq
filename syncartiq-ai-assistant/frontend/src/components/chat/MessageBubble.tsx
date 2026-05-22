'use client'

import React from 'react'
import type { Message } from '@/types'
import { parseMessage } from '@/lib/message-parser'
import ProductCards from './cards/ProductCards'
import AddressCards from './cards/AddressCards'
import OrderSummaryCard from './cards/OrderSummaryCard'
import PaymentGatewayCard from './cards/PaymentGatewayCard'
import OrderHistoryCard from './cards/OrderHistoryCard'
import CartCard from './cards/CartCard'

interface Props {
  message: Message
  isStreaming?: boolean
  onAction?: (msg: string) => void
}

// ── Inline markdown: links, bold, newlines ────────────────────────────────────
function RichText({ text, light }: { text: string; light?: boolean }) {
  const lines = text.split('\n')
  return (
    <>
      {lines.map((line, li) => (
        <React.Fragment key={li}>
          {li > 0 && <br />}
          <InlineLine text={line} light={light} />
        </React.Fragment>
      ))}
    </>
  )
}

function InlineLine({ text, light }: { text: string; light?: boolean }) {
  const parts = text.split(/(\[([^\]]+)\]\((https?:\/\/[^)]+)\)|https?:\/\/\S+)/g)
  const els: React.ReactNode[] = []
  let i = 0
  while (i < parts.length) {
    const chunk = parts[i]
    if (!chunk) { i++; continue }
    const mdLink = chunk.match(/^\[([^\]]+)\]\((https?:\/\/[^)]+)\)$/)
    if (mdLink) {
      els.push(
        <a key={i} href={mdLink[2]} target="_blank" rel="noopener noreferrer"
          className={`underline font-semibold ${light ? 'text-brand-100 hover:text-white' : 'text-brand-600 hover:text-brand-700'}`}>
          {mdLink[1]}
        </a>
      )
      i++; continue
    }
    if (/^https?:\/\//.test(chunk)) {
      els.push(
        <a key={i} href={chunk} target="_blank" rel="noopener noreferrer"
          className={`underline break-all ${light ? 'text-brand-100 hover:text-white' : 'text-brand-600 hover:text-brand-700'}`}>
          {chunk}
        </a>
      )
      i++; continue
    }
    // **bold**
    chunk.split(/(\*\*[^*]+\*\*)/g).forEach((bp, bi) => {
      const boldMatch = bp.match(/^\*\*([^*]+)\*\*$/)
      if (boldMatch) {
        els.push(<strong key={`${i}-${bi}`} className="font-semibold">{boldMatch[1]}</strong>)
      } else if (bp) {
        els.push(<span key={`${i}-${bi}`}>{bp}</span>)
      }
    })
    i++
  }
  return <>{els}</>
}

export default function MessageBubble({ message, isStreaming, onAction }: Props) {
  const isUser = message.role === 'user'

  // Parse into segments only for final assistant messages
  const segments = (!isUser && !isStreaming)
    ? parseMessage(message.content)
    : null

  // Check if any segment is a card (cards render outside the bubble)
  const hasCards = segments ? segments.some((s) => s.type !== 'text') : false

  // If message is purely text (or user / streaming), render normally
  if (!hasCards) {
    return (
      <BubbleRow isUser={isUser}>
        <div className="whitespace-pre-wrap">
          <RichText text={message.content} light={isUser} />
        </div>
        {isStreaming && (
          <span className="inline-block w-0.5 h-4 bg-brand-500 ml-0.5 animate-pulse align-middle" />
        )}
      </BubbleRow>
    )
  }

  // Mixed: text bubbles interleaved with card components (rendered full-width)
  return (
    <div className="flex gap-3 flex-row items-start animate-fade-in">
      <AssistantAvatar />
      <div className="flex-1 min-w-0 space-y-2">
        {segments!.map((seg, i) => {
          if (seg.type === 'text') {
            return (
              <div
                key={i}
                className="inline-block max-w-[90%] px-4 py-3 rounded-2xl rounded-tl-sm text-sm leading-relaxed
                  bg-white text-gray-800 border border-surface-700 shadow-sm"
              >
                <div className="whitespace-pre-wrap">
                  <RichText text={seg.content} />
                </div>
              </div>
            )
          }
          if (seg.type === 'product-cards') {
            return (
              <ProductCards
                key={i}
                products={seg.data}
                onAction={onAction ?? (() => {})}
              />
            )
          }
          if (seg.type === 'address-cards') {
            return (
              <AddressCards
                key={i}
                addresses={seg.data}
                onAction={onAction ?? (() => {})}
              />
            )
          }
          if (seg.type === 'order-summary') {
            return <OrderSummaryCard key={i} data={seg.data} />
          }
          if (seg.type === 'payment-gateway') {
            return <PaymentGatewayCard key={i} data={seg.data} />
          }
          if (seg.type === 'order-history') {
            return <OrderHistoryCard key={i} orders={seg.data} />
          }
          if (seg.type === 'cart-view') {
            return <CartCard key={i} cart={seg.data} />
          }
          return null
        })}
      </div>
    </div>
  )
}

// ── Shared layout pieces ──────────────────────────────────────────────────────

function AssistantAvatar() {
  return (
    <div className="w-8 h-8 rounded-full bg-surface-800 border border-surface-700 flex-shrink-0 flex items-center justify-center mt-0.5">
      <svg className="w-4 h-4 text-brand-600" viewBox="0 0 24 24" fill="none" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.8}
          d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
      </svg>
    </div>
  )
}

function BubbleRow({ isUser, children }: { isUser: boolean; children: React.ReactNode }) {
  return (
    <div className={`flex gap-3 ${isUser ? 'flex-row-reverse' : 'flex-row'} items-start animate-fade-in`}>
      {/* Avatar */}
      {isUser ? (
        <div className="w-8 h-8 rounded-full bg-brand-600 flex-shrink-0 flex items-center justify-center text-xs font-bold text-white mt-0.5 select-none">
          U
        </div>
      ) : (
        <AssistantAvatar />
      )}

      {/* Bubble */}
      <div
        className={`max-w-[75%] px-4 py-3 rounded-2xl text-sm leading-relaxed ${
          isUser
            ? 'bg-brand-600 text-white rounded-tr-sm'
            : 'bg-white text-gray-800 rounded-tl-sm border border-surface-700 shadow-sm'
        }`}
      >
        {children}
      </div>
    </div>
  )
}
