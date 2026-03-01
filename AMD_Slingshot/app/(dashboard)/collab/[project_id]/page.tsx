'use client'

import { useState } from 'react'
import Link from 'next/link'
import { ArrowLeft, UserPlus, MessageSquare, Check, X } from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Badge } from '@/components/ui/badge'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/components/ui/dialog'
import { COLLABORATOR_ROLES } from '@/lib/constants'
import { CollaboratorRole } from '@/lib/types'

export default function CollabPage({ params }: { params: { project_id: string } }) {
  const [showInviteDialog, setShowInviteDialog] = useState(false)
  const [inviteEmail, setInviteEmail] = useState('')
  const [inviteRole, setInviteRole] = useState<CollaboratorRole>('writer')

  const collaborators = [
    {
      id: '1',
      user_id: 'user1',
      name: 'Sarah Johnson',
      email: 'sarah@example.com',
      role: 'designer' as CollaboratorRole,
      avatar: 'SJ',
      status: 'active'
    },
    {
      id: '2',
      user_id: 'user2',
      name: 'Mike Chen',
      email: 'mike@example.com',
      role: 'writer' as CollaboratorRole,
      avatar: 'MC',
      status: 'active'
    },
    {
      id: '3',
      user_id: 'user3',
      name: 'Emily Rodriguez',
      email: 'emily@example.com',
      role: 'reviewer' as CollaboratorRole,
      avatar: 'ER',
      status: 'pending'
    }
  ]

  const comments = [
    {
      id: '1',
      user: 'Sarah Johnson',
      content: 'Love the energy in this caption! Maybe we could add one more emoji?',
      timestamp: '2 hours ago',
      resolved: false
    },
    {
      id: '2',
      user: 'Mike Chen',
      content: 'The tone feels perfect for our target audience',
      timestamp: '3 hours ago',
      resolved: true
    }
  ]

  const handleInvite = () => {
    alert(`Invitation sent to ${inviteEmail} as ${inviteRole}`)
    setShowInviteDialog(false)
    setInviteEmail('')
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Link href={`/projects/${params.project_id}`}>
          <Button variant="ghost" size="icon">
            <ArrowLeft className="h-5 w-5" />
          </Button>
        </Link>
        <div className="flex-1">
          <h1 className="text-3xl font-bold">Collaboration</h1>
          <p className="text-muted-foreground">
            Work together on Spring Break Campaign
          </p>
        </div>
        <Button onClick={() => setShowInviteDialog(true)} className="gap-2">
          <UserPlus className="h-4 w-4" />
          Invite Collaborator
        </Button>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2 space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <MessageSquare className="h-5 w-5" />
                Comments & Feedback
              </CardTitle>
              <CardDescription>
                Discuss and review content with your team
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              {comments.map(comment => (
                <div key={comment.id} className="flex gap-3 rounded-lg border p-4">
                  <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-primary text-primary-foreground">
                    {comment.user.split(' ').map(n => n[0]).join('')}
                  </div>
                  <div className="flex-1 space-y-2">
                    <div className="flex items-start justify-between">
                      <div>
                        <p className="font-medium">{comment.user}</p>
                        <p className="text-sm text-muted-foreground">{comment.timestamp}</p>
                      </div>
                      {comment.resolved && (
                        <Badge variant="secondary" className="gap-1">
                          <Check className="h-3 w-3" />
                          Resolved
                        </Badge>
                      )}
                    </div>
                    <p className="text-sm">{comment.content}</p>
                    {!comment.resolved && (
                      <div className="flex gap-2">
                        <Button size="sm" variant="outline">
                          Reply
                        </Button>
                        <Button size="sm" variant="outline">
                          Resolve
                        </Button>
                      </div>
                    )}
                  </div>
                </div>
              ))}
              <div className="flex gap-2">
                <Input placeholder="Add a comment..." />
                <Button>Send</Button>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Approval Status</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                <div className="flex items-center justify-between rounded-lg border p-3">
                  <div>
                    <p className="font-medium">Content Review</p>
                    <p className="text-sm text-muted-foreground">2 of 3 approvals</p>
                  </div>
                  <div className="flex gap-2">
                    <Button size="sm" variant="outline" className="gap-1">
                      <X className="h-4 w-4" />
                      Reject
                    </Button>
                    <Button size="sm" className="gap-1">
                      <Check className="h-4 w-4" />
                      Approve
                    </Button>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Team Members</CardTitle>
              <CardDescription>
                {collaborators.length} collaborators
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-3">
              {collaborators.map(collab => (
                <div key={collab.id} className="flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <div className="flex h-10 w-10 items-center justify-center rounded-full bg-primary text-primary-foreground">
                      {collab.avatar}
                    </div>
                    <div>
                      <p className="font-medium">{collab.name}</p>
                      <p className="text-sm text-muted-foreground capitalize">
                        {collab.role}
                      </p>
                    </div>
                  </div>
                  <Badge variant={collab.status === 'active' ? 'default' : 'secondary'}>
                    {collab.status}
                  </Badge>
                </div>
              ))}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Role Permissions</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3 text-sm">
              {COLLABORATOR_ROLES.map(role => (
                <div key={role.value} className="space-y-1">
                  <p className="font-medium capitalize">{role.label}</p>
                  <p className="text-muted-foreground">{role.description}</p>
                </div>
              ))}
            </CardContent>
          </Card>
        </div>
      </div>

      <Dialog open={showInviteDialog} onOpenChange={setShowInviteDialog}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Invite Collaborator</DialogTitle>
            <DialogDescription>
              Send an invitation to join this project
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="email">Email Address</Label>
              <Input
                id="email"
                type="email"
                placeholder="collaborator@example.com"
                value={inviteEmail}
                onChange={(e) => setInviteEmail(e.target.value)}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="role">Role</Label>
              <Select value={inviteRole} onValueChange={(value) => setInviteRole(value as CollaboratorRole)}>
                <SelectTrigger id="role">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {COLLABORATOR_ROLES.map(role => (
                    <SelectItem key={role.value} value={role.value}>
                      <div>
                        <p className="font-medium">{role.label}</p>
                        <p className="text-xs text-muted-foreground">{role.description}</p>
                      </div>
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setShowInviteDialog(false)}>
              Cancel
            </Button>
            <Button onClick={handleInvite} disabled={!inviteEmail}>
              Send Invitation
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  )
}
