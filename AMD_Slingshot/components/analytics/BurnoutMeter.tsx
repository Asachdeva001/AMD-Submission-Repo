'use client'

import { AlertTriangle, CheckCircle } from 'lucide-react'

interface BurnoutMeterProps {
  score: number
}

export function BurnoutMeter({ score }: BurnoutMeterProps) {
  const getStatus = (score: number) => {
    if (score < 30) return { label: 'Healthy', color: 'text-green-500', bgColor: 'bg-green-500' }
    if (score < 70) return { label: 'Moderate', color: 'text-yellow-500', bgColor: 'bg-yellow-500' }
    return { label: 'High Risk', color: 'text-red-500', bgColor: 'bg-red-500' }
  }

  const status = getStatus(score)
  const Icon = score < 30 ? CheckCircle : AlertTriangle

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Icon className={`h-5 w-5 ${status.color}`} />
          <span className={`font-semibold ${status.color}`}>{status.label}</span>
        </div>
        <span className="text-2xl font-bold">{score}/100</span>
      </div>
      
      <div className="relative h-4 w-full overflow-hidden rounded-full bg-muted">
        <div
          className={`h-full transition-all ${status.bgColor}`}
          style={{ width: `${score}%` }}
        />
      </div>

      <div className="space-y-2 text-sm">
        <p className="text-muted-foreground">
          {score < 30 && 'Your content creation pace is sustainable. Keep up the great work!'}
          {score >= 30 && score < 70 && 'Consider taking breaks between content creation sessions.'}
          {score >= 70 && 'Warning: High burnout risk. Take a break and recharge your creativity.'}
        </p>
      </div>
    </div>
  )
}
