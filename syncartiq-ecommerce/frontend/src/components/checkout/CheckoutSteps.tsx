const STEPS = [
  { id: 1, label: 'Shipping', path: '/checkout/shipping' },
  { id: 2, label: 'Delivery', path: '/checkout/delivery' },
  { id: 3, label: 'Billing', path: '/checkout/billing' },
  { id: 4, label: 'Payment', path: '/checkout/payment' },
  { id: 5, label: 'Review', path: '/checkout/review' },
]

interface CheckoutStepsProps {
  currentStep: number
}

export default function CheckoutSteps({ currentStep }: CheckoutStepsProps) {
  return (
    <nav className="flex items-center justify-center gap-0 mb-8">
      {STEPS.map((step, index) => (
        <div key={step.id} className="flex items-center">
          <div className="flex flex-col items-center">
            <div
              className={`w-8 h-8 rounded-full flex items-center justify-center text-xs font-semibold transition-all ${
                step.id < currentStep
                  ? 'bg-emerald-600 text-white'
                  : step.id === currentStep
                  ? 'bg-emerald-600 text-white ring-4 ring-emerald-100'
                  : 'bg-gray-100 text-gray-400'
              }`}
            >
              {step.id < currentStep ? (
                <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                </svg>
              ) : (
                step.id
              )}
            </div>
            <span className={`text-xs mt-1.5 font-medium hidden sm:block ${step.id === currentStep ? 'text-emerald-700' : step.id < currentStep ? 'text-emerald-600' : 'text-gray-400'}`}>
              {step.label}
            </span>
          </div>
          {index < STEPS.length - 1 && (
            <div className={`w-12 h-0.5 mx-1 sm:w-16 ${step.id < currentStep ? 'bg-emerald-600' : 'bg-gray-200'}`} />
          )}
        </div>
      ))}
    </nav>
  )
}
