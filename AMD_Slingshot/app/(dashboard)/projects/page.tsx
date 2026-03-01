import Link from 'next/link'
import { Plus, Calendar, Users, MoreVertical } from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'

export default function ProjectsPage() {
  const projects = [
    {
      id: '1',
      name: 'Spring Break Campaign',
      description: 'Social media campaign for spring break activities and events',
      contentPacks: 3,
      collaborators: 2,
      lastUpdated: '2 hours ago',
      status: 'active',
      platforms: ['instagram', 'tiktok']
    },
    {
      id: '2',
      name: 'Study Tips Series',
      description: 'Educational content helping students with study techniques',
      contentPacks: 5,
      collaborators: 1,
      lastUpdated: '1 day ago',
      status: 'active',
      platforms: ['linkedin', 'instagram']
    },
    {
      id: '3',
      name: 'Campus Life Stories',
      description: 'Behind-the-scenes content showcasing campus life',
      contentPacks: 2,
      collaborators: 3,
      lastUpdated: '3 days ago',
      status: 'archived',
      platforms: ['instagram', 'twitter']
    },
    {
      id: '4',
      name: 'Wellness Wednesday',
      description: 'Weekly mental health and wellness tips for students',
      contentPacks: 4,
      collaborators: 2,
      lastUpdated: '5 days ago',
      status: 'active',
      platforms: ['instagram', 'linkedin', 'twitter']
    }
  ]

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Projects</h1>
          <p className="text-muted-foreground">
            Manage your content projects and campaigns
          </p>
        </div>
        <Button size="lg" className="gap-2">
          <Plus className="h-5 w-5" />
          New Project
        </Button>
      </div>

      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
        {projects.map((project) => (
          <Card key={project.id} className="group relative overflow-hidden transition-shadow hover:shadow-lg">
            <CardHeader>
              <div className="flex items-start justify-between">
                <div className="space-y-1">
                  <CardTitle className="line-clamp-1">{project.name}</CardTitle>
                  <div className="flex items-center gap-2">
                    <Badge variant={project.status === 'active' ? 'default' : 'secondary'}>
                      {project.status}
                    </Badge>
                    <div className="flex gap-1">
                      {project.platforms.map((platform) => (
                        <span 
                          key={platform}
                          className="h-4 w-4 rounded-full bg-muted"
                          title={platform}
                        />
                      ))}
                    </div>
                  </div>
                </div>
                <Button variant="ghost" size="icon" className="h-8 w-8">
                  <MoreVertical className="h-4 w-4" />
                </Button>
              </div>
              <CardDescription className="line-clamp-2">{project.description}</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-center justify-between text-sm">
                <div className="flex items-center gap-4">
                  <div className="flex items-center gap-1 text-muted-foreground">
                    <Calendar className="h-4 w-4" />
                    <span>{project.contentPacks} packs</span>
                  </div>
                  <div className="flex items-center gap-1 text-muted-foreground">
                    <Users className="h-4 w-4" />
                    <span>{project.collaborators}</span>
                  </div>
                </div>
              </div>
              <p className="text-xs text-muted-foreground">
                Updated {project.lastUpdated}
              </p>
              <Link href={`/projects/${project.id}`}>
                <Button variant="outline" className="w-full">
                  Open Project
                </Button>
              </Link>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  )
}
