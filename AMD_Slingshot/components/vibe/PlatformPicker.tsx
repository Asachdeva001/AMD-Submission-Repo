'use client'

import { cn } from '@/lib/utils'
import { Badge } from '@/components/ui/badge'
import { PLATFORMS } from '@/lib/constants'
import { Platform } from '@/lib/types'

interface PlatformPickerProps {
  selectedPlatforms: Platform[]
  onToggle: (platform: Platform) => void
}

export function PlatformPicker({ selectedPlatforms, onToggle }: PlatformPickerProps) {
  return (
    <div className="flex flex-wrap gap-3">
      {PLATFORMS.map((platform) => {
        const isSelected = selectedPlatforms.includes(platform.value)
        return (
          <button
            key={platform.value}
            onClick={() => onToggle(platform.value)}
            className={cn(
              'flex items-center gap-2 rounded-lg border-2 px-4 py-3 transition-all hover:scale-105',
              isSelected
                ? 'border-primary bg-primary text-primary-foreground'
                : 'border-border bg-background hover:border-primary/50'
            )}
          >
            <div
              className="h-4 w-4 rounded-full"
              style={{ backgroundColor: platform.color }}
            />
            <span className="font-medium">{platform.label}</span>
          </button>
        )
      })}
    </div>
  )
}
