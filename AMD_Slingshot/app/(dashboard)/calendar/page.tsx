'use client'

import { useState } from 'react'
import { ChevronLeft, ChevronRight, Plus } from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { CalendarGrid } from '@/components/publish/CalendarGrid'
import { ScheduleSlot } from '@/components/publish/ScheduleSlot'
import { ScheduledPost } from '@/lib/types'

export default function CalendarPage() {
  const [currentMonth, setCurrentMonth] = useState(new Date())

  const mockScheduledPosts: ScheduledPost[] = [
    {
      id: '1',
      asset_id: 'asset1',
      platform: 'instagram',
      scheduled_for: new Date(2026, 1, 25, 18, 0).toISOString(),
      status: 'scheduled'
    },
    {
      id: '2',
      asset_id: 'asset2',
      platform: 'twitter',
      scheduled_for: new Date(2026, 1, 26, 14, 0).toISOString(),
      status: 'scheduled'
    },
    {
      id: '3',
      asset_id: 'asset3',
      platform: 'linkedin',
      scheduled_for: new Date(2026, 1, 27, 9, 0).toISOString(),
      status: 'scheduled'
    },
    {
      id: '4',
      asset_id: 'asset4',
      platform: 'instagram',
      scheduled_for: new Date(2026, 1, 20, 19, 0).toISOString(),
      status: 'published',
      published_at: new Date(2026, 1, 20, 19, 0).toISOString(),
      engagement_data: {
        likes: 234,
        comments: 18,
        shares: 12,
        views: 1420
      }
    }
  ]

  const upcomingPosts = mockScheduledPosts
    .filter(post => post.status === 'scheduled')
    .sort((a, b) => new Date(a.scheduled_for).getTime() - new Date(b.scheduled_for).getTime())

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Content Calendar</h1>
          <p className="text-muted-foreground">
            Plan and schedule your content for the next 30 days
          </p>
        </div>
        <Button className="gap-2">
          <Plus className="h-4 w-4" />
          Schedule Post
        </Button>
      </div>

      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle>
              {currentMonth.toLocaleDateString('en-US', { month: 'long', year: 'numeric' })}
            </CardTitle>
            <div className="flex gap-2">
              <Button
                variant="outline"
                size="icon"
                onClick={() => {
                  const newMonth = new Date(currentMonth)
                  newMonth.setMonth(newMonth.getMonth() - 1)
                  setCurrentMonth(newMonth)
                }}
              >
                <ChevronLeft className="h-4 w-4" />
              </Button>
              <Button
                variant="outline"
                size="icon"
                onClick={() => {
                  const newMonth = new Date(currentMonth)
                  newMonth.setMonth(newMonth.getMonth() + 1)
                  setCurrentMonth(newMonth)
                }}
              >
                <ChevronRight className="h-4 w-4" />
              </Button>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          <CalendarGrid posts={mockScheduledPosts} />
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Upcoming Posts</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          {upcomingPosts.length > 0 ? (
            upcomingPosts.map(post => <ScheduleSlot key={post.id} post={post} />)
          ) : (
            <div className="flex h-32 items-center justify-center rounded-lg border border-dashed">
              <p className="text-muted-foreground">No upcoming posts scheduled</p>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
