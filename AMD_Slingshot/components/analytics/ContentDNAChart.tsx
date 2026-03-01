'use client'

import { Radar, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, ResponsiveContainer } from 'recharts'

interface ContentDNAChartProps {
  data: {
    high_energy: number
    chill: number
    inspirational: number
    humorous: number
    educational: number
  }
}

export function ContentDNAChart({ data }: ContentDNAChartProps) {
  const chartData = [
    { vibe: 'High Energy', value: data.high_energy },
    { vibe: 'Chill', value: data.chill },
    { vibe: 'Inspirational', value: data.inspirational },
    { vibe: 'Humorous', value: data.humorous },
    { vibe: 'Educational', value: data.educational }
  ]

  return (
    <ResponsiveContainer width="100%" height={300}>
      <RadarChart data={chartData}>
        <PolarGrid stroke="#e5e7eb" />
        <PolarAngleAxis dataKey="vibe" tick={{ fill: '#6b7280', fontSize: 12 }} />
        <PolarRadiusAxis angle={90} domain={[0, 100]} tick={{ fill: '#6b7280' }} />
        <Radar
          name="Content DNA"
          dataKey="value"
          stroke="#a855f7"
          fill="#a855f7"
          fillOpacity={0.6}
        />
      </RadarChart>
    </ResponsiveContainer>
  )
}
