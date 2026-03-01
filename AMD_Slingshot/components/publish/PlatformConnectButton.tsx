'use client'

import { Check } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Platform, PlatformConnection } from '@/lib/types'
import { PLATFORMS } from '@/lib/constants'

interface PlatformConnectButtonProps {
  connection: PlatformConnection
  onConnect: (platform: Platform) => void
  onDisconnect: (platform: Platform) => void
}

export function PlatformConnectButton({
  connection,
  onConnect,
  onDisconnect
}: PlatformConnectButtonProps) {
  const platformConfig = PLATFORMS.find(p => p.value === connection.platform)

  return (
    <Card>
      <CardContent className="p-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div
              className="h-10 w-10 rounded-full"
              style={{ backgroundColor: platformConfig?.color || '#000' }}
            />
            <div>
              <p className="font-medium">{platformConfig?.label}</p>
              {connection.connected && connection.account_name && (
                <p className="text-sm text-muted-foreground">
                  @{connection.account_name}
                </p>
              )}
            </div>
          </div>
          <div className="flex items-center gap-2">
            {connection.connected && (
              <Badge variant="secondary" className="gap-1">
                <Check className="h-3 w-3" />
                Connected
              </Badge>
            )}
            <Button
              variant={connection.connected ? 'outline' : 'default'}
              size="sm"
              onClick={() =>
                connection.connected
                  ? onDisconnect(connection.platform)
                  : onConnect(connection.platform)
              }
            >
              {connection.connected ? 'Disconnect' : 'Connect'}
            </Button>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
