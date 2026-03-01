'use client'

interface AuthenticityGaugeProps {
  score: number
}

export function AuthenticityGauge({ score }: AuthenticityGaugeProps) {
  const getColor = (score: number) => {
    if (score >= 80) return 'text-green-500'
    if (score >= 60) return 'text-yellow-500'
    return 'text-red-500'
  }

  const getLabel = (score: number) => {
    if (score >= 80) return 'Highly Authentic'
    if (score >= 60) return 'Moderately Authentic'
    return 'Needs Work'
  }

  return (
    <div className="flex flex-col items-center gap-4">
      <div className="relative h-48 w-48">
        <svg className="h-full w-full -rotate-90 transform" viewBox="0 0 100 100">
          {/* Background circle */}
          <circle
            cx="50"
            cy="50"
            r="40"
            fill="none"
            stroke="currentColor"
            strokeWidth="8"
            className="text-muted"
          />
          {/* Progress circle */}
          <circle
            cx="50"
            cy="50"
            r="40"
            fill="none"
            stroke="currentColor"
            strokeWidth="8"
            strokeDasharray={`${2 * Math.PI * 40}`}
            strokeDashoffset={`${2 * Math.PI * 40 * (1 - score / 100)}`}
            className={getColor(score)}
            strokeLinecap="round"
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className={`text-4xl font-bold ${getColor(score)}`}>{score}</span>
          <span className="text-sm text-muted-foreground">/ 100</span>
        </div>
      </div>
      <div className="text-center">
        <p className={`text-lg font-semibold ${getColor(score)}`}>{getLabel(score)}</p>
        <p className="text-sm text-muted-foreground">
          {score >= 80
            ? 'Your content feels genuine and relatable'
            : score >= 60
            ? 'Consider making your content more personal'
            : 'Try to add more of your unique voice'}
        </p>
      </div>
    </div>
  )
}
