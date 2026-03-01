import Link from 'next/link'
import { ArrowLeft, Plus, Calendar, Eye } from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'

export default function ProjectDetailPage({ params }: { params: { id: string } }) {
  const contentPacks = [
    {
      id: 'pack1',
      name: 'Week 1 - Beach Vibes',
      vibe_energy: 'high_energy',
      platforms: ['instagram', 'tiktok'],
      created: '2 days ago',
      assets: 9,
      status: 'ready'
    },
    {
      id: 'pack2',
      name: 'Week 2 - Chill Hangouts',
      vibe_energy: 'chill',
      platforms: ['instagram'],
      created: '5 days ago',
      assets: 6,
      status: 'ready'
    },
    {
      id: 'pack3',
      name: 'Week 3 - Adventure Time',
      vibe_energy: 'inspirational',
      platforms: ['instagram', 'tiktok', 'twitter'],
      created: '1 week ago',
      assets: 12,
      status: 'ready'
    }
  ]

  const collaborators = [
    { id: '1', name: 'Sarah Johnson', role: 'Designer', avatar: 'SJ' },
    { id: '2', name: 'Mike Chen', role: 'Writer', avatar: 'MC' }
  ]

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Link href="/projects">
          <Button variant="ghost" size="icon">
            <ArrowLeft className="h-5 w-5" />
          </Button>
        </Link>
        <div className="flex-1">
          <h1 className="text-3xl font-bold">Spring Break Campaign</h1>
          <p className="text-muted-foreground">
            Social media campaign for spring break activities and events
          </p>
        </div>
        <Link href="/vibe-check">
          <Button className="gap-2">
            <Plus className="h-5 w-5" />
            New Content Pack
          </Button>
        </Link>
      </div>

      <Tabs defaultValue="content" className="space-y-6">
        <TabsList>
          <TabsTrigger value="content">Content Packs</TabsTrigger>
          <TabsTrigger value="collaborators">Collaborators</TabsTrigger>
          <TabsTrigger value="settings">Settings</TabsTrigger>
        </TabsList>

        <TabsContent value="content" className="space-y-4">
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {contentPacks.map((pack) => (
              <Card key={pack.id}>
                <CardHeader>
                  <div className="flex items-start justify-between">
                    <div className="space-y-1">
                      <CardTitle className="text-lg">{pack.name}</CardTitle>
                      <div className="flex gap-2">
                        <Badge>{pack.vibe_energy.replace('_', ' ')}</Badge>
                        <Badge variant="outline">{pack.status}</Badge>
                      </div>
                    </div>
                  </div>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="flex items-center gap-2 text-sm text-muted-foreground">
                    <Calendar className="h-4 w-4" />
                    <span>Created {pack.created}</span>
                  </div>
                  <div className="flex items-center gap-2 text-sm text-muted-foreground">
                    <Eye className="h-4 w-4" />
                    <span>{pack.assets} assets generated</span>
                  </div>
                  <div className="flex gap-1">
                    {pack.platforms.map((platform) => (
                      <Badge key={platform} variant="secondary">
                        {platform}
                      </Badge>
                    ))}
                  </div>
                  <Link href={`/content-pack/${pack.id}`}>
                    <Button variant="outline" className="w-full">
                      View Content Pack
                    </Button>
                  </Link>
                </CardContent>
              </Card>
            ))}
          </div>
        </TabsContent>

        <TabsContent value="collaborators" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Team Members</CardTitle>
              <CardDescription>People who can access and edit this project</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              {collaborators.map((collab) => (
                <div key={collab.id} className="flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <div className="flex h-10 w-10 items-center justify-center rounded-full bg-primary text-primary-foreground">
                      {collab.avatar}
                    </div>
                    <div>
                      <p className="font-medium">{collab.name}</p>
                      <p className="text-sm text-muted-foreground">{collab.role}</p>
                    </div>
                  </div>
                  <Button variant="outline" size="sm">
                    Change Role
                  </Button>
                </div>
              ))}
              <Link href={`/collab/${params.id}`}>
                <Button variant="outline" className="w-full gap-2">
                  <Plus className="h-4 w-4" />
                  Invite Collaborator
                </Button>
              </Link>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="settings">
          <Card>
            <CardHeader>
              <CardTitle>Project Settings</CardTitle>
              <CardDescription>Manage your project preferences</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <p className="text-sm text-muted-foreground">
                Project settings and configuration options will appear here.
              </p>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  )
}
