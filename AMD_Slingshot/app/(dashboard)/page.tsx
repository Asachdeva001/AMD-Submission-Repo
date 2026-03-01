import Link from 'next/link'
import { ArrowRight, Sparkles, TrendingUp, Calendar, Users } from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'

export default function DashboardPage() {
  const recentProjects = [
    {
      id: '1',
      name: 'Spring Break Campaign',
      contentPacks: 3,
      lastUpdated: '2 hours ago',
      status: 'active'
    },
    {
      id: '2',
      name: 'Study Tips Series',
      contentPacks: 5,
      lastUpdated: '1 day ago',
      status: 'active'
    },
    {
      id: '3',
      name: 'Campus Life Stories',
      contentPacks: 2,
      lastUpdated: '3 days ago',
      status: 'archived'
    }
  ]

  const stats = [
    {
      title: 'Content Packs',
      value: '12',
      change: '+3 this week',
      icon: Sparkles,
      color: 'text-purple-500'
    },
    {
      title: 'Scheduled Posts',
      value: '24',
      change: 'Next 7 days',
      icon: Calendar,
      color: 'text-blue-500'
    },
    {
      title: 'Avg. Engagement',
      value: '8.4%',
      change: '+2.1% vs last week',
      icon: TrendingUp,
      color: 'text-green-500'
    },
    {
      title: 'Collaborators',
      value: '5',
      change: '2 pending invites',
      icon: Users,
      color: 'text-orange-500'
    }
  ]

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Welcome back! 👋</h1>
          <p className="text-muted-foreground">
            Here's what's happening with your content today
          </p>
        </div>
        <Link href="/vibe-check">
          <Button size="lg" className="gap-2">
            <Sparkles className="h-5 w-5" />
            Start Vibe Check
          </Button>
        </Link>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        {stats.map((stat) => (
          <Card key={stat.title}>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">{stat.title}</CardTitle>
              <stat.icon className={`h-4 w-4 ${stat.color}`} />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stat.value}</div>
              <p className="text-xs text-muted-foreground">{stat.change}</p>
            </CardContent>
          </Card>
        ))}
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Recent Projects</CardTitle>
            <CardDescription>Your latest content projects</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {recentProjects.map((project) => (
              <Link
                key={project.id}
                href={`/projects/${project.id}`}
                className="flex items-center justify-between rounded-lg border p-4 transition-colors hover:bg-accent"
              >
                <div className="space-y-1">
                  <div className="flex items-center gap-2">
                    <p className="font-medium">{project.name}</p>
                    <Badge variant={project.status === 'active' ? 'default' : 'secondary'}>
                      {project.status}
                    </Badge>
                  </div>
                  <p className="text-sm text-muted-foreground">
                    {project.contentPacks} content packs · Updated {project.lastUpdated}
                  </p>
                </div>
                <ArrowRight className="h-5 w-5 text-muted-foreground" />
              </Link>
            ))}
            <Link href="/projects">
              <Button variant="outline" className="w-full">
                View All Projects
              </Button>
            </Link>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Quick Actions</CardTitle>
            <CardDescription>Get started with common tasks</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            <Link href="/vibe-check">
              <Button variant="outline" className="w-full justify-start gap-3">
                <Sparkles className="h-5 w-5 text-purple-500" />
                Run a Vibe Check
              </Button>
            </Link>
            <Link href="/brand-kit">
              <Button variant="outline" className="w-full justify-start gap-3">
                <Sparkles className="h-5 w-5 text-orange-500" />
                Setup Brand Kit
              </Button>
            </Link>
            <Link href="/calendar">
              <Button variant="outline" className="w-full justify-start gap-3">
                <Calendar className="h-5 w-5 text-blue-500" />
                View Calendar
              </Button>
            </Link>
            <Link href="/vibe-report">
              <Button variant="outline" className="w-full justify-start gap-3">
                <TrendingUp className="h-5 w-5 text-green-500" />
                View Vibe Report
              </Button>
            </Link>
          </CardContent>
        </Card>
      </div>

      <Card className="border-primary/20 bg-gradient-to-r from-purple-50 to-blue-50 dark:from-purple-950/20 dark:to-blue-950/20">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Sparkles className="h-5 w-5 text-primary" />
            Content Tip of the Day
          </CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm">
            <strong>Best posting time:</strong> Your audience is most active between 6-8 PM on weekdays. 
            Schedule your content during these hours for maximum engagement!
          </p>
        </CardContent>
      </Card>
    </div>
  )
}
