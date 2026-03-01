'use client'

import { Label } from '@/components/ui/label'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { FONT_OPTIONS } from '@/lib/constants'

interface FontSelectorProps {
  value: string
  onChange: (value: string) => void
}

export function FontSelector({ value, onChange }: FontSelectorProps) {
  return (
    <div className="space-y-2">
      <Label>Font Family</Label>
      <Select value={value} onValueChange={onChange}>
        <SelectTrigger>
          <SelectValue placeholder="Select a font" />
        </SelectTrigger>
        <SelectContent>
          {FONT_OPTIONS.map((font) => (
            <SelectItem key={font} value={font} style={{ fontFamily: font }}>
              {font}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
      <div className="mt-2 rounded-lg border p-4" style={{ fontFamily: value }}>
        <p className="text-lg">The quick brown fox jumps over the lazy dog</p>
      </div>
    </div>
  )
}
