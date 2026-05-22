import { Review } from '@/types'
import StarRating from '@/components/common/StarRating'

interface ReviewCardProps {
  review: Review
}

export default function ReviewCard({ review }: ReviewCardProps) {
  const date = new Date(review.created_at).toLocaleDateString('en-IN', {
    year: 'numeric', month: 'short', day: 'numeric',
  })

  return (
    <div className="bg-white border border-gray-100 rounded-xl p-5">
      <div className="flex items-start justify-between gap-4 mb-3">
        <div>
          <p className="font-medium text-gray-900 text-sm">{review.reviewed_by || 'Anonymous'}</p>
          <p className="text-xs text-gray-400 mt-0.5">{date}</p>
        </div>
        <div className="flex items-center gap-2">
          {review.is_verified_buyer && (
            <span className="text-xs bg-emerald-50 text-emerald-700 font-medium px-2 py-0.5 rounded-full flex items-center gap-1">
              <svg className="w-3 h-3" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
              </svg>
              Verified
            </span>
          )}
        </div>
      </div>
      {review.rating && <StarRating rating={review.rating} size="sm" />}
      {review.review_title && (
        <p className="font-semibold text-gray-900 text-sm mt-2">{review.review_title}</p>
      )}
      {review.review_text && (
        <p className="text-sm text-gray-600 mt-2 leading-relaxed">{review.review_text}</p>
      )}
    </div>
  )
}
