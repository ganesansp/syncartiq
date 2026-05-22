interface LoadingSpinnerProps {
  size?: 'sm' | 'md' | 'lg'
  className?: string
}

export default function LoadingSpinner({ size = 'md', className = '' }: LoadingSpinnerProps) {
  const sizeClass = size === 'sm' ? 'w-4 h-4' : size === 'md' ? 'w-8 h-8' : 'w-12 h-12'
  return (
    <div className={`flex items-center justify-center ${className}`}>
      <div className={`${sizeClass} border-2 border-emerald-200 border-t-emerald-600 rounded-full animate-spin`} />
    </div>
  )
}
