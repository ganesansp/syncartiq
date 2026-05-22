import Link from 'next/link'

export default function NotFound() {
  return (
    <div className="min-h-screen flex flex-col items-center justify-center text-center px-4 pt-16">
      <p className="text-7xl font-bold text-gray-100">404</p>
      <h1 className="text-2xl font-semibold text-gray-900 mt-4 mb-2">Page not found</h1>
      <p className="text-gray-500 mb-8">The page you're looking for doesn't exist or has been moved.</p>
      <Link href="/" className="bg-emerald-600 hover:bg-emerald-700 text-white px-6 py-3 rounded-xl font-medium transition-colors">
        Back to Home
      </Link>
    </div>
  )
}
