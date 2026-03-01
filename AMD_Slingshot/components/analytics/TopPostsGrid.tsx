'use client'

import { TrendingUp, Heart, MessageCircle, Share2 } from 'lucide-react'
import { Card, CardContent } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'

interface TopPost {
  asset_id: string
  platform: string
  thumbnail_url?: string
  engagement_score: number
  likes: number
  comments: number
  shares: number
}

interface TopPostsGridProps {
  posts: TopPost[]
}

export function TopPostsGrid({ posts }: TopPostsGridProps) {
  return (
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
      {posts.map((post, index) => (
        <Card key={post.asset_id} className="group relative overflow-hidden">
          {index < 3 && (
            <div className="absolute left-2 top-2 z-10">
              <Badge className="gap-1">
                <TrendingUp className="h-3 w-3" />
                #{index + 1}
              </Badge>
            </div>
          )}
          <div className="aspect-square overflow-hidden bg-muted">
            {post.thumbnail_url ? (
              <img
                src={post.thumbnail_url}
                alt={`Top post ${index + 1}`}
                className="h-full w-full object-cover transition-transform group-hover:scale-105"
              />
            ) : (
              <div className="flex h-full w-full items-center justify-center bg-gradient-to-br from-purple-100 to-blue-100">
                <p className="text-4xl">📱</p>
              </div>
            )}
          </div>
          <CardContent className="p-3">
            <div className="mb-2 flex items-center justify-between">
              <Badge variant="secondary">{post.platform}</Badge>
              <span className="text-sm font-medium text-primary">
                {post.engagement_score}% engagement
              </span>
            </div>
            <div className="flex items-center gap-3 text-xs text-muted-foreground">
              <span className="flex items-center gap-1">
                <Heart className="h-3 w-3" />
                {post.likes}
              </span>
              <span className="flex items-center gap-1">
                <MessageCircle className="h-3 w-3" />
                {post.comments}
              </span>
              <span className="flex items-center gap-1">
                <Share2 className="h-3 w-3" />
                {post.shares}
              </span>
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  )
}
