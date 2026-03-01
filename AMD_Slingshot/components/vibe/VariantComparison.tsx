'use client'

import { Check } from 'lucide-react'
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { GeneratedAsset } from '@/lib/types'

interface VariantComparisonProps {
  variants: GeneratedAsset[]
  selectedVariantId?: string
  onSelect: (variantId: string) => void
}

export function VariantComparison({ variants, selectedVariantId, onSelect }: VariantComparisonProps) {
  return (
    <div className="grid gap-4 md:grid-cols-3">
      {variants.map((variant, index) => (
        <Card
          key={variant.id}
          className={`relative transition-all ${
            selectedVariantId === variant.id
              ? 'border-primary ring-2 ring-primary ring-offset-2'
              : ''
          }`}
        >
          <CardHeader>
            <div className="flex items-center justify-between">
              <CardTitle className="text-lg">Variant {variant.variant_number}</CardTitle>
              {selectedVariantId === variant.id && (
                <Badge className="gap-1">
                  <Check className="h-3 w-3" />
                  Selected
                </Badge>
              )}
            </div>
          </CardHeader>
          <CardContent className="space-y-4">
            {variant.image_url && (
              <div className="aspect-square overflow-hidden rounded-lg bg-muted">
                <img
                  src={variant.image_url}
                  alt={`Variant ${variant.variant_number}`}
                  className="h-full w-full object-cover"
                />
              </div>
            )}
            <div className="space-y-2">
              <p className="text-sm">{variant.content}</p>
            </div>
          </CardContent>
          <CardFooter>
            <Button
              variant={selectedVariantId === variant.id ? 'default' : 'outline'}
              className="w-full"
              onClick={() => onSelect(variant.id)}
            >
              {selectedVariantId === variant.id ? 'Selected' : 'Select This'}
            </Button>
          </CardFooter>
        </Card>
      ))}
    </div>
  )
}
