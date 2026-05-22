import type { Metadata } from 'next'
import { Inter } from 'next/font/google'
import Script from 'next/script'
import './globals.css'
import { AuthProvider } from '@/context/AuthContext'
import { CartProvider } from '@/context/CartContext'
import Navbar from '@/components/layout/Navbar'
import Footer from '@/components/layout/Footer'
import ChatbotIcon from '@/components/chatbot/ChatbotIcon'
import MiniCart from '@/components/cart/MiniCart'

const inter = Inter({ subsets: ['latin'] })

export const metadata: Metadata = {
  title: 'SynCartIQ — Fresh Essentials, Delivered Fast',
  description: 'Premium FMCG e-commerce platform for groceries, household essentials, and more.',
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <head>
        <Script src="https://accounts.google.com/gsi/client" strategy="beforeInteractive" />
      </head>
      <body className={inter.className}>
        <AuthProvider>
          <CartProvider>
            <Navbar />
            <MiniCart />
            {children}
            <Footer />
            <ChatbotIcon />
          </CartProvider>
        </AuthProvider>
      </body>
    </html>
  )
}
