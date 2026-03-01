'use client'

import { useState } from 'react'
import { Send, Clock, TrendingUp } from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { PlatformConnectButton } from '@/components/publish/PlatformConnectButton'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { PlatformConnection, Platform } from '@/lib/types'

export default function PublishPage() {
  const [connections, setConnections] = useState<PlatformConnection[]>([
    {
      platform: 'instagram',
      connected: true,
      account_name: 'vibestudio_official',
      connected_at: new Date().toISOString()
    },
    {
      platform: 'linkedin',
      connected: false
    },
    {
      platform: 'twitter',
      connected: true,
      account_name: 'vibestudio',
      connected_at: new Date().toISOString()
    },
    {
      platform: 'tiktok',
      connected: false
    }
  ])

  const handleConnect = (platform: Platform) => {
    alert(`Connecting to ${platform}...`)
    // Implement OAuth flow
  }

  const handleDisconnect = (platform: Platform) => {
    setConnections(connections.map(conn =>
      conn.platform === platform
        ? { ...conn, connected: false, account_name: undefined, connected_at: undefined }
        : conn
    ))
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Publish</h1>
          <p className="text-muted-foreground">
            Connect platforms and schedule your content
          </p>
        </div>
      </div>

      <Tabs defaultValue="connect">
        <TabsList>
          <TabsTrigger value="connect">Platform Connections</TabsTrigger>
          <TabsTrigger value="schedule">Schedule Posts</TabsTrigger>
          <TabsTrigger value="insights">Best Times</TabsTrigger>
        </TabsList>

        <TabsContent value="connect" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Connected Platforms</CardTitle>
              <CardDescription>
                Manage your social media platform connections
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-3">
              {connections.map(connection => (
                <PlatformConnectButton
                  key={connection.platform}
                  connection={connection}
                  onConnect={handleConnect}
                  onDisconnect={handleDisconnect}
                />
              ))}
            </CardContent>
          </Card>

          <Card className="border-primary/20 bg-gradient-to-r from-purple-50 to-blue-50">
            <CardHeader>
              <CardTitle className="text-base">💡 Pro Tip</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-muted-foreground">
                Connect all your platforms now to enable one-click publishing across all channels.
                You can always manage individual post settings later.
              </p>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="schedule" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Schedule New Post</CardTitle>
              <CardDescription>
                Choose a date and time to publish your content
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid gap-4 sm:grid-cols-2">
                <div className="space-y-2">
                  <Label htmlFor="date">Date</Label>
                  <Input id="date" type="date" />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="time">Time</Label>
                  <Input id="time" type="time" />
                </div>
              </div>
              <div className="space-y-2">
                <Label>Select Platforms</Label>
                <div className="flex flex-wrap gap-2">
                  {connections
                    .filter(c => c.connected)
                    .map(conn => (
                      <Button key={conn.platform} variant="outline" size="sm">
                        {conn.platform}
                      </Button>
                    ))}
                </div>
              </div>
              <Button className="w-full gap-2">
                <Clock className="h-4 w-4" />
                Schedule Post
              </Button>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Publish Now</CardTitle>
              <CardDescription>
                Instantly publish to selected platforms
              </CardDescription>
            </CardHeader>
            <CardContent>
              <Button className="w-full gap-2" variant="default">
                <Send className="h-4 w-4" />
                Publish Immediately
              </Button>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="insights" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <TrendingUp className="h-5 w-5 text-primary" />
                Best Times to Post
              </CardTitle>
              <CardDescription>
                Based on your audience engagement patterns
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-3">
                <div className="flex items-center justify-between rounded-lg border p-3">
                  <div>
                    <p className="font-medium">Instagram</p>
                    <p className="text-sm text-muted-foreground">
                      Weekdays 6-8 PM, Saturdays 10 AM - 12 PM
                    </p>
                  </div>
                  <div className="text-sm font-medium text-green-500">92% engagement</div>
                </div>
                <div className="flex items-center justify-between rounded-lg border p-3">
                  <div>
                    <p className="font-medium">Twitter</p>
                    <p className="text-sm text-muted-foreground">
                      Weekdays 12-2 PM, 5-7 PM
                    </p>
                  </div>
                  <div className="text-sm font-medium text-green-500">87% engagement</div>
                </div>
                <div className="flex items-center justify-between rounded-lg border p-3">
                  <div>
                    <p className="font-medium">LinkedIn</p>
                    <p className="text-sm text-muted-foreground">
                      Tuesday-Thursday 8-10 AM
                    </p>
                  </div>
                  <div className="text-sm font-medium text-green-500">89% engagement</div>
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  )
}
