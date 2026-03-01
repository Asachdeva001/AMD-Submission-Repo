'use client'

import { Card, CardContent } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { ScheduledPost } from '@/lib/types'
import { Calendar, Clock, MoreVertical } from 'lucide-react'

interface ScheduleSlotProps {
  post: ScheduledPost
  onEdit?: (postId: string) => void
  onDelete?: (postId: string) => void
}

export function ScheduleSlot({ post, onEdit, onDelete }: ScheduleSlotProps) {
  const statusColors = {
    pending: 'bg-yellow-500',
    published: 'bg-green-500',
    failed: 'bg-red-500',
    scheduled: 'bg-blue-500'
  }

  const formatDate = (dateString: string) => {
    const date = new Date(dateString)
    return date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric'
    })
  }

  const formatTime = (dateString: string) => {
    const date = new Date(dateString)
    return date.toLocaleTimeString('en-US', {
      hour: 'numeric',
      minute: '2-digit'
    })
  }

  return (
    <Card>
      <CardContent className="flex items-center justify-between p-4">
        <div className="flex items-center gap-4">
          <div className={`h-10 w-10 rounded-lg ${statusColors[post.status]}`} />
          <div className="space-y-1">
            <div className="flex items-center gap-2">
              <Badge>{post.platform}</Badge>
              <Badge variant={post.status === 'published' ? 'default' : 'secondary'}>
                {post.status}
              </Badge>
            </div>
            <div className="flex items-center gap-3 text-sm text-muted-foreground">
              <span className="flex items-center gap-1">
                <Calendar className="h-3 w-3" />
                {formatDate(post.scheduled_for)}
              </span>
              <span className="flex items-center gap-1">
                <Clock className="h-3 w-3" />
                {formatTime(post.scheduled_for)}
              </span>
            </div>
          </div>
        </div>
        <div className="flex items-center gap-2">
          {post.engagement_data && (
            <div className="text-sm text-muted-foreground">
              {post.engagement_data.likes} likes · {post.engagement_data.comments} comments
            </div>
          )}
          <Button variant="ghost" size="icon">
            <MoreVertical className="h-4 w-4" />
          </Button>
        </div>
      </CardContent>
    </Card>
  )
}
