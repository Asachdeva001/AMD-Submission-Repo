'use client'

import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Badge } from '@/components/ui/badge'
import { ASSET_TYPES } from '@/lib/constants'
import { AssetType } from '@/lib/types'

interface AssetTabsProps {
  activeTab: AssetType
  onTabChange: (tab: AssetType) => void
  children: React.ReactNode
}

export function AssetTabs({ activeTab, onTabChange, children }: AssetTabsProps) {
  return (
    <Tabs value={activeTab} onValueChange={(value) => onTabChange(value as AssetType)}>
      <TabsList className="grid w-full grid-cols-5">
        {ASSET_TYPES.map((asset) => (
          <TabsTrigger key={asset.value} value={asset.value}>
            {asset.label}
          </TabsTrigger>
        ))}
      </TabsList>
      {children}
    </Tabs>
  )
}
