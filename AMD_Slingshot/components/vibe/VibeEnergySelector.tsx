'use client'

import { cn } from '@/lib/utils'
import { Card, CardContent } from '@/components/ui/card'
import { VIBE_ENERGIES } from '@/lib/constants'
import { VibeEnergy } from '@/lib/types'

interface VibeEnergySelectorProps {
  selectedEnergy?: VibeEnergy
  onSelect: (energy: VibeEnergy) => void
}

export function VibeEnergySelector({ selectedEnergy, onSelect }: VibeEnergySelectorProps) {
  return (
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
      {VIBE_ENERGIES.map((vibe) => (
        <Card
          key={vibe.value}
          className={cn(
            'cursor-pointer transition-all hover:scale-105 hover:shadow-lg',
            selectedEnergy === vibe.value
              ? 'border-primary ring-2 ring-primary ring-offset-2'
              : 'border-border'
          )}
          onClick={() => onSelect(vibe.value)}
        >
          <CardContent className="flex flex-col items-center gap-3 p-6 text-center">
            <div className="text-4xl">{vibe.icon}</div>
            <div className="space-y-1">
              <h3 className="font-semibold">{vibe.label}</h3>
              <p className="text-xs text-muted-foreground">{vibe.description}</p>
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  )
}
