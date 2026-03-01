'use client'

import { Label } from '@/components/ui/label'
import { Slider } from '@/components/ui/slider'

interface ToneSliderProps {
  value: number
  onChange: (value: number) => void
}

export function ToneSlider({ value, onChange }: ToneSliderProps) {
  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <Label>Tone</Label>
        <span className="text-sm text-muted-foreground">
          {value < 33 ? 'Formal' : value < 66 ? 'Balanced' : 'Casual'}
        </span>
      </div>
      <div className="space-y-2">
        <Slider
          value={[value]}
          onValueChange={([newValue]) => onChange(newValue)}
          max={100}
          step={1}
          className="w-full"
        />
        <div className="flex justify-between text-xs text-muted-foreground">
          <span>Formal</span>
          <span>Casual</span>
        </div>
      </div>
    </div>
  )
}
