'use client'

import { AlertCircle, CheckCircle, Info } from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { ScanFlag } from '@/lib/types'

interface ScanFlagCardProps {
  flag: ScanFlag
}

export function ScanFlagCard({ flag }: ScanFlagCardProps) {
  const severityConfig = {
    low: {
      icon: Info,
      color: 'text-blue-500',
      bgColor: 'bg-blue-50',
      borderColor: 'border-blue-200'
    },
    medium: {
      icon: AlertCircle,
      color: 'text-yellow-500',
      bgColor: 'bg-yellow-50',
      borderColor: 'border-yellow-200'
    },
    high: {
      icon: AlertCircle,
      color: 'text-red-500',
      bgColor: 'bg-red-50',
      borderColor: 'border-red-200'
    }
  }

  const config = severityConfig[flag.severity]
  const Icon = config.icon

  return (
    <Card className={`${config.borderColor} ${config.bgColor}`}>
      <CardHeader>
        <div className="flex items-start justify-between">
          <div className="flex items-center gap-2">
            <Icon className={`h-5 w-5 ${config.color}`} />
            <CardTitle className="text-base">{flag.title}</CardTitle>
          </div>
          <Badge variant={flag.severity === 'high' ? 'destructive' : 'secondary'}>
            {flag.severity}
          </Badge>
        </div>
      </CardHeader>
      <CardContent className="space-y-2">
        <p className="text-sm">{flag.description}</p>
        {flag.affected_text && (
          <div className="rounded-md bg-background p-2">
            <p className="text-xs font-mono italic">&quot;{flag.affected_text}&quot;</p>
          </div>
        )}
      </CardContent>
    </Card>
  )
}
