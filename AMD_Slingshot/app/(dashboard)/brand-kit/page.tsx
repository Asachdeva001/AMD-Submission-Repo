'use client'

import { useState } from 'react'
import { Upload, Save } from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { ColorPicker } from '@/components/brand/ColorPicker'
import { FontSelector } from '@/components/brand/FontSelector'
import { BrandPreview } from '@/components/brand/BrandPreview'

export default function BrandKitPage() {
  const [logoUrl, setLogoUrl] = useState('')
  const [primaryColor, setPrimaryColor] = useState('#a855f7')
  const [secondaryColor, setSecondaryColor] = useState('#ffffff')
  const [accentColor, setAccentColor] = useState('#3b82f6')
  const [fontFamily, setFontFamily] = useState('Inter')
  const [saving, setSaving] = useState(false)

  const handleSave = async () => {
    setSaving(true)
    // Simulate API call
    await new Promise(resolve => setTimeout(resolve, 1000))
    alert('Brand kit saved successfully!')
    setSaving(false)
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Brand Kit</h1>
          <p className="text-muted-foreground">
            Customize your brand identity for consistent content
          </p>
        </div>
        <Button onClick={handleSave} disabled={saving} className="gap-2">
          <Save className="h-4 w-4" />
          {saving ? 'Saving...' : 'Save Brand Kit'}
        </Button>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Logo</CardTitle>
              <CardDescription>
                Upload your brand logo (recommended: 500x500px PNG)
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-center gap-4">
                <div className="flex h-24 w-24 items-center justify-center rounded-lg border-2 border-dashed">
                  {logoUrl ? (
                    <img src={logoUrl} alt="Logo" className="h-full w-full object-contain" />
                  ) : (
                    <Upload className="h-8 w-8 text-muted-foreground" />
                  )}
                </div>
                <div className="flex-1 space-y-2">
                  <Input
                    type="file"
                    accept="image/*"
                    onChange={(e) => {
                      const file = e.target.files?.[0]
                      if (file) {
                        const url = URL.createObjectURL(file)
                        setLogoUrl(url)
                      }
                    }}
                  />
                  <p className="text-xs text-muted-foreground">
                    PNG, JPG, or SVG up to 2MB
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Brand Colors</CardTitle>
              <CardDescription>
                Choose colors that represent your brand
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <ColorPicker
                label="Primary Color"
                value={primaryColor}
                onChange={setPrimaryColor}
              />
              <ColorPicker
                label="Secondary Color"
                value={secondaryColor}
                onChange={setSecondaryColor}
              />
              <ColorPicker
                label="Accent Color"
                value={accentColor}
                onChange={setAccentColor}
              />
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Typography</CardTitle>
              <CardDescription>
                Select your brand's primary font
              </CardDescription>
            </CardHeader>
            <CardContent>
              <FontSelector value={fontFamily} onChange={setFontFamily} />
            </CardContent>
          </Card>
        </div>

        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Live Preview</CardTitle>
              <CardDescription>
                See how your brand will look
              </CardDescription>
            </CardHeader>
            <CardContent>
              <BrandPreview
                primaryColor={primaryColor}
                secondaryColor={secondaryColor}
                accentColor={accentColor}
                fontFamily={fontFamily}
                logoUrl={logoUrl}
              />
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Usage Guidelines</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3 text-sm">
              <div className="space-y-1">
                <p className="font-medium">Primary Color</p>
                <p className="text-muted-foreground">
                  Use for backgrounds and major brand touchpoints
                </p>
              </div>
              <div className="space-y-1">
                <p className="font-medium">Secondary Color</p>
                <p className="text-muted-foreground">
                  Use for text and subtle elements
                </p>
              </div>
              <div className="space-y-1">
                <p className="font-medium">Accent Color</p>
                <p className="text-muted-foreground">
                  Use for call-to-actions and highlights
                </p>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}
