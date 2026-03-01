'use client'

import { Card, CardContent } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { ScheduledPost } from '@/lib/types'
import { Calendar, Clock } from 'lucide-react'

interface CalendarGridProps {
  posts: ScheduledPost[]
}

export function CalendarGrid({ posts }: CalendarGridProps) {
  const getDaysInMonth = () => {
    const now = new Date()
    const year = now.getFullYear()
    const month = now.getMonth()
    const daysInMonth = new Date(year, month + 1, 0).getDate()
    const firstDay = new Date(year, month, 1).getDay()
    
    return { daysInMonth, firstDay, year, month }
  }

  const { daysInMonth, firstDay, year, month } = getDaysInMonth()
  const days = Array.from({ length: daysInMonth }, (_, i) => i + 1)
  const emptyDays = Array.from({ length: firstDay }, () => null)

  const getPostsForDay = (day: number) => {
    return posts.filter(post => {
      const postDate = new Date(post.scheduled_for)
      return (
        postDate.getDate() === day &&
        postDate.getMonth() === month &&
        postDate.getFullYear() === year
      )
    })
  }

  return (
    <div className="grid grid-cols-7 gap-2">
      {['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].map(day => (
        <div key={day} className="p-2 text-center text-sm font-medium text-muted-foreground">
          {day}
        </div>
      ))}
      {emptyDays.map((_, i) => (
        <div key={`empty-${i}`} className="min-h-24 rounded-lg border border-dashed" />
      ))}
      {days.map(day => {
        const dayPosts = getPostsForDay(day)
        return (
          <Card key={day} className="min-h-24 cursor-pointer transition-colors hover:bg-accent">
            <CardContent className="p-2">
              <div className="mb-1 text-sm font-medium">{day}</div>
              <div className="space-y-1">
                {dayPosts.slice(0, 2).map(post => (
                  <div
                    key={post.id}
                    className="truncate rounded bg-primary/10 px-1 py-0.5 text-xs"
                  >
                    <Badge variant="secondary" className="h-4 text-xs">
                      {post.platform}
                    </Badge>
                  </div>
                ))}
                {dayPosts.length > 2 && (
                  <p className="text-xs text-muted-foreground">+{dayPosts.length - 2} more</p>
                )}
              </div>
            </CardContent>
          </Card>
        )
      })}
    </div>
  )
}
