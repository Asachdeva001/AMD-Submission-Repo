'use client'

import Link from 'next/link'
import { ArrowLeft, AlertCircle, CheckCircle } from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { AuthenticityGauge } from '@/components/vibe/AuthenticityGauge'
import { ScanFlagCard } from '@/components/vibe/ScanFlagCard'
import { ScanFlag } from '@/lib/types'

export default function ScanPage({ params }: { params: { pack_id: string } }) {
  const mockScanResults = {
    authenticity_score: 78,
    flags: [
      {
        type: 'tone' as const,
        severity: 'low' as const,
        title: 'Slightly Formal Tone',
        description: 'Some phrases feel a bit stiff for your target student audience. Consider using more casual language.',
        affected_text: 'We are pleased to announce...'
      },
      {
        type: 'clarity' as const,
        severity: 'medium' as const,
        title: 'Complex Sentence Structure',
        description: 'This sentence is quite long and might lose readers. Breaking it into two shorter sentences would improve clarity.',
        affected_text: 'When you think about all the amazing experiences...'
      },
      {
        type: 'authenticity' as const,
        severity: 'low' as const,
        title: 'Generic Call-to-Action',
        description: 'The CTA feels generic. Adding a personal touch would make it more engaging.',
        affected_text: 'Click the link in bio'
      },
      {
        type: 'engagement' as const,
        severity: 'high' as const,
        title: 'Low Engagement Potential',
        description: 'This content lacks interactive elements. Adding questions or calls-to-action would significantly boost engagement.',
        affected_text: 'Static content without CTA'
      }
    ] satisfies ScanFlag[],
    platform_fit: {
      instagram: 85,
      linkedin: 72,
      twitter: 88,
      tiktok: 65
    },
    recommendations: [
      'Add 2-3 more emojis to match Instagram best practices',
      'Include a question to drive engagement in comments',
      'Consider making the first sentence shorter for better impact',
      'Add location tags when relevant to boost discoverability'
    ]
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Link href={`/content-pack/${params.pack_id}`}>
          <Button variant="ghost" size="icon">
            <ArrowLeft className="h-5 w-5" />
          </Button>
        </Link>
        <div className="flex-1">
          <h1 className="text-3xl font-bold">Vibe Scan Results</h1>
          <p className="text-muted-foreground">
            Authenticity and quality check for your content
          </p>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle>Authenticity Check</CardTitle>
            <CardDescription>
              How genuine and relatable your content feels
            </CardDescription>
          </CardHeader>
          <CardContent className="flex justify-center">
            <AuthenticityGauge score={mockScanResults.authenticity_score} />
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Platform Fit</CardTitle>
            <CardDescription>
              How well your content matches each platform
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            {Object.entries(mockScanResults.platform_fit).map(([platform, score]) => (
              <div key={platform} className="space-y-1">
                <div className="flex items-center justify-between text-sm">
                  <span className="capitalize">{platform}</span>
                  <span className="font-medium">{score}%</span>
                </div>
                <div className="relative h-2 w-full overflow-hidden rounded-full bg-muted">
                  <div
                    className={`h-full transition-all ${
                      score >= 80 ? 'bg-green-500' : score >= 60 ? 'bg-yellow-500' : 'bg-red-500'
                    }`}
                    style={{ width: `${score}%` }}
                  />
                </div>
              </div>
            ))}
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle>Issues Found</CardTitle>
              <CardDescription>
                {mockScanResults.flags.length} potential improvements detected
              </CardDescription>
            </div>
            <div className="flex gap-2">
              <Badge variant="secondary">
                {mockScanResults.flags.filter(f => f.severity === 'low').length} Low
              </Badge>
              <Badge variant="secondary">
                {mockScanResults.flags.filter(f => f.severity === 'medium').length} Medium
              </Badge>
              <Badge variant="destructive">
                {mockScanResults.flags.filter(f => f.severity === 'high').length} High
              </Badge>
            </div>
          </div>
        </CardHeader>
        <CardContent className="space-y-4">
          {mockScanResults.flags.map((flag, index) => (
            <ScanFlagCard key={index} flag={flag} />
          ))}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <CheckCircle className="h-5 w-5 text-green-500" />
            Recommendations
          </CardTitle>
          <CardDescription>
            AI-powered suggestions to improve your content
          </CardDescription>
        </CardHeader>
        <CardContent>
          <ul className="space-y-3">
            {mockScanResults.recommendations.map((rec, index) => (
              <li key={index} className="flex gap-3">
                <div className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-primary text-xs text-primary-foreground">
                  {index + 1}
                </div>
                <p className="text-sm">{rec}</p>
              </li>
            ))}
          </ul>
        </CardContent>
      </Card>

      <div className="flex justify-between">
        <Link href={`/content-pack/${params.pack_id}`}>
          <Button variant="outline">
            Back to Content Pack
          </Button>
        </Link>
        <Link href={`/canvas/${params.pack_id}`}>
          <Button>
            Edit Content
          </Button>
        </Link>
      </div>
    </div>
  )
}
