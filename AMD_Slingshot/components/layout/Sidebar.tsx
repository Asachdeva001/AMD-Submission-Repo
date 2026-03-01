'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { cn } from '@/lib/utils'
import {
  LayoutDashboard,
  FolderKanban,
  Sparkles,
  Boxes,
  Paintbrush,
  Calendar,
  Share2,
  BarChart3,
  Shield,
  Palette,
  Send
} from 'lucide-react'

const routes = [
  {
    label: 'Dashboard',
    icon: LayoutDashboard,
    href: '/',
    color: 'text-purple-500'
  },
  {
    label: 'Projects',
    icon: FolderKanban,
    href: '/projects',
    color: 'text-blue-500'
  },
  {
    label: 'Vibe Check',
    icon: Sparkles,
    href: '/vibe-check',
    color: 'text-pink-500'
  },
  {
    label: 'Brand Kit',
    icon: Palette,
    href: '/brand-kit',
    color: 'text-orange-500'
  },
  {
    label: 'Publish',
    icon: Send,
    href: '/publish',
    color: 'text-green-500'
  },
  {
    label: 'Calendar',
    icon: Calendar,
    href: '/calendar',
    color: 'text-yellow-500'
  },
  {
    label: 'Vibe Report',
    icon: BarChart3,
    href: '/vibe-report',
    color: 'text-indigo-500'
  }
]

export function Sidebar() {
  const pathname = usePathname()

  return (
    <div className="flex h-full w-64 flex-col border-r bg-card">
      <div className="flex h-16 items-center border-b px-6">
        <Link href="/" className="flex items-center gap-2">
          <Sparkles className="h-6 w-6 text-primary" />
          <span className="text-xl font-bold">Vibe Studio</span>
        </Link>
      </div>
      
      <nav className="flex-1 space-y-1 p-4">
        {routes.map((route) => (
          <Link
            key={route.href}
            href={route.href}
            className={cn(
              'flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors hover:bg-accent',
              pathname === route.href
                ? 'bg-accent text-accent-foreground'
                : 'text-muted-foreground'
            )}
          >
            <route.icon className={cn('h-5 w-5', route.color)} />
            {route.label}
          </Link>
        ))}
      </nav>
      
      <div className="border-t p-4">
        <div className="rounded-lg bg-primary/10 p-3">
          <p className="text-xs font-medium text-primary">✨ Pro Tip</p>
          <p className="mt-1 text-xs text-muted-foreground">
            Run a vibe check weekly to stay authentic
          </p>
        </div>
      </div>
    </div>
  )
}
