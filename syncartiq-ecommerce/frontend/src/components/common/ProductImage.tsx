'use client'

import Image, { ImageProps } from 'next/image'
import { useState } from 'react'

const PLACEHOLDER = '/images/product-placeholder.svg'

type ProductImageProps = Omit<ImageProps, 'src'> & { src?: string | null }

export default function ProductImage({ src, alt, ...props }: ProductImageProps) {
  const [imgSrc, setImgSrc] = useState(src || PLACEHOLDER)

  return (
    <Image
      {...props}
      src={imgSrc}
      alt={alt}
      onError={() => setImgSrc(PLACEHOLDER)}
    />
  )
}
