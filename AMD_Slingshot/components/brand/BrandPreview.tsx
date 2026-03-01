'use client'

import { Card, CardContent } from '@/components/ui/card'

interface BrandPreviewProps {
  primaryColor: string
  secondaryColor: string
  accentColor: string
  fontFamily: string
  logoUrl?: string
}

export function BrandPreview({
  primaryColor,
  secondaryColor,
  accentColor,
  fontFamily,
  logoUrl
}: BrandPreviewProps) {
  return (
    <Card>
      <CardContent className="p-6">
        <div
          className="rounded-lg p-6"
          style={{
            backgroundColor: primaryColor,
            fontFamily: fontFamily
          }}
        >
          {logoUrl && (
            <img src={logoUrl} alt="Logo" className="mb-4 h-12" />
          )}
          <h3 className="mb-2 text-2xl font-bold" style={{ color: secondaryColor }}>
            Your Brand Name
          </h3>
          <p className="mb-4" style={{ color: secondaryColor }}>
            This is how your brand will look on social media posts.
          </p>
          <button
            className="rounded-lg px-4 py-2 font-semibold"
            style={{
              backgroundColor: accentColor,
              color: '#ffffff'
            }}
          >
            Call to Action
          </button>
        </div>
        <div className="mt-4 flex gap-2">
          <div className="flex-1 space-y-1">
            <div className="h-12 rounded" style={{ backgroundColor: primaryColor }} />
            <p className="text-xs text-center text-muted-foreground">Primary</p>
          </div>
          <div className="flex-1 space-y-1">
            <div className="h-12 rounded" style={{ backgroundColor: secondaryColor }} />
            <p className="text-xs text-center text-muted-foreground">Secondary</p>
          </div>
          <div className="flex-1 space-y-1">
            <div className="h-12 rounded" style={{ backgroundColor: accentColor }} />
            <p className="text-xs text-center text-muted-foreground">Accent</p>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
