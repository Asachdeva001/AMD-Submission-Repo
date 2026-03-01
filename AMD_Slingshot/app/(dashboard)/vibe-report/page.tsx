'use client'

import { Download, Calendar, TrendingUp } from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { ContentDNAChart } from '@/components/analytics/ContentDNAChart'
import { BurnoutMeter } from '@/components/analytics/BurnoutMeter'
import { TopPostsGrid } from '@/components/analytics/TopPostsGrid'

export default function VibeReportPage() {
  const mockAnalytics = {
    week_start: '2026-02-16',
    week_end: '2026-02-23',
    content_dna: {
      high_energy: 35,
      chill: 20,
      inspirational: 25,
      humorous: 15,
      educational: 5
    },
    burnout_score: 45,
    best_posts: [
      {
        asset_id: '1',
        platform: 'instagram',
        engagement_score: 92,
        likes: 1420,
        comments: 89,
        shares: 156
      },
      {
        asset_id: '2',
        platform: 'twitter',
        engagement_score: 87,
        likes: 892,
        comments: 45,
        shares: 234
      },
      {
        asset_id: '3',
        platform: 'linkedin',
        engagement_score: 84,
        likes: 567,
        comments: 67,
        shares: 89
      }
    ],
    llm_summary: `This week, your content struck a great balance between high energy and inspirational vibes, 
    resonating strongly with your student audience. Your Instagram posts about spring break planning performed 
    exceptionally well, driving 92% engagement rate. The combination of authentic storytelling and vibrant visuals 
    created a compelling narrative that your followers connected with. Consider maintaining this energy-inspiration 
    mix while slightly reducing posting frequency to prevent burnout. Your audience engagement peaks between 6-8 PM 
    on weekdays, so schedule your best content during these windows.`
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Vibe Report</h1>
          <p className="text-muted-foreground">
            Your weekly content analytics and insights
          </p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" className="gap-2">
            <Calendar className="h-4 w-4" />
            Change Week
          </Button>
          <Button className="gap-2">
            <Download className="h-4 w-4" />
            Export Report
          </Button>
        </div>
      </div>

      <div className="flex items-center gap-2">
        <Badge variant="secondary">
          {new Date(mockAnalytics.week_start).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}
          {' - '}
          {new Date(mockAnalytics.week_end).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })}
        </Badge>
      </div>

      <Card className="border-primary/20 bg-gradient-to-r from-purple-50 to-blue-50">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <TrendingUp className="h-5 w-5 text-primary" />
            Week Summary
          </CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm leading-relaxed">{mockAnalytics.llm_summary}</p>
        </CardContent>
      </Card>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Content DNA</CardTitle>
            <CardDescription>
              Your content vibe distribution this week
            </CardDescription>
          </CardHeader>
          <CardContent>
            <ContentDNAChart data={mockAnalytics.content_dna} />
            <div className="mt-4 grid grid-cols-2 gap-4 text-sm">
              <div className="space-y-1">
                <p className="text-muted-foreground">Dominant Vibe</p>
                <p className="font-semibold">High Energy (35%)</p>
              </div>
              <div className="space-y-1">
                <p className="text-muted-foreground">Total Posts</p>
                <p className="font-semibold">24 posts</p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Burnout Meter</CardTitle>
            <CardDescription>
              Track your content creation wellbeing
            </CardDescription>
          </CardHeader>
          <CardContent>
            <BurnoutMeter score={mockAnalytics.burnout_score} />
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Top Performing Posts</CardTitle>
          <CardDescription>
            Your best content from this week
          </CardDescription>
        </CardHeader>
        <CardContent>
          <TopPostsGrid posts={mockAnalytics.best_posts} />
        </CardContent>
      </Card>

      <div className="grid gap-6 md:grid-cols-3">
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Avg. Engagement</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-3xl font-bold">8.7%</p>
            <p className="text-sm text-green-500">+2.3% from last week</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Total Reach</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-3xl font-bold">42.5K</p>
            <p className="text-sm text-green-500">+15% from last week</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-lg">New Followers</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-3xl font-bold">+327</p>
            <p className="text-sm text-green-500">+8% from last week</p>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
