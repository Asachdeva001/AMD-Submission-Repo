'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'
import { ArrowLeft, Download, Share2, Eye, Edit } from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { VariantComparison } from '@/components/vibe/VariantComparison'
import { getContentPack } from '@/lib/api'
import { GeneratedAsset, AssetType } from '@/lib/types'

export default function ContentPackPage({ params }: { params: { pack_id: string } }) {
  const [loading, setLoading] = useState(true)
  const [activeTab, setActiveTab] = useState<AssetType>('poster')
  const [selectedVariants, setSelectedVariants] = useState<Record<AssetType, string>>({} as any)
  
  // Mock data - replace with actual API call
  const mockAssets: GeneratedAsset[] = [
    {
      id: 'asset1',
      content_pack_id: params.pack_id,
      asset_type: 'poster',
      variant_number: 1,
      content: 'Spring break is calling! 🌴 Time to recharge and make memories.',
      image_url: 'https://via.placeholder.com/400x400/a855f7/ffffff?text=Variant+1',
      metadata: {},
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString()
    },
    {
      id: 'asset2',
      content_pack_id: params.pack_id,
      asset_type: 'poster',
      variant_number: 2,
      content: 'Beach vibes and good times ahead! ☀️ Spring break essentials.',
      image_url: 'https://via.placeholder.com/400x400/3b82f6/ffffff?text=Variant+2',
      metadata: {},
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString()
    },
    {
      id: 'asset3',
      content_pack_id: params.pack_id,
      asset_type: 'poster',
      variant_number: 3,
      content: 'Adventure awaits! 🏖️ Make this spring break unforgettable.',
      image_url: 'https://via.placeholder.com/400x400/10b981/ffffff?text=Variant+3',
      metadata: {},
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString()
    },
    {
      id: 'asset4',
      content_pack_id: params.pack_id,
      asset_type: 'caption',
      variant_number: 1,
      content: 'Spring break mode: ACTIVATED ✨\n\nFinally time to step away from the books and soak up some sun. Who else is ready for beach days and late nights? 🌊\n\n#SpringBreak2026 #BeachVibes #StudentLife',
      metadata: {},
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString()
    },
    {
      id: 'asset5',
      content_pack_id: params.pack_id,
      asset_type: 'caption',
      variant_number: 2,
      content: 'Trading textbooks for beach books 📚➡️📖\n\nAfter weeks of grinding, it\'s finally time to recharge. Spring break hits different when you\'ve earned it! 🏖️\n\n#SpringBreak #CollegeLife #BeachDays',
      metadata: {},
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString()
    },
    {
      id: 'asset6',
      content_pack_id: params.pack_id,
      asset_type: 'caption',
      variant_number: 3,
      content: 'Spring break agenda:\n✅ Beach\n✅ Friends\n✅ Good vibes\n✅ Zero stress\n\nWho\'s with me? 🙌\n\n#SpringBreak2026 #VacationMode #StudentLife',
      metadata: {},
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString()
    }
  ]

  const getAssetsByType = (type: AssetType) => {
    return mockAssets.filter(asset => asset.asset_type === type)
  }

  const handleVariantSelect = (assetId: string) => {
    const asset = mockAssets.find(a => a.id === assetId)
    if (asset) {
      setSelectedVariants({
        ...selectedVariants,
        [asset.asset_type]: assetId
      })
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-4">
          <Link href="/projects/1">
            <Button variant="ghost" size="icon">
              <ArrowLeft className="h-5 w-5" />
            </Button>
          </Link>
          <div>
            <h1 className="text-3xl font-bold">Content Pack</h1>
            <p className="text-muted-foreground">
              Spring Break Campaign - Week 1
            </p>
          </div>
        </div>
        <div className="flex gap-2">
          <Link href={`/scan/${params.pack_id}`}>
            <Button variant="outline" className="gap-2">
              <Eye className="h-4 w-4" />
              Vibe Scan
            </Button>
          </Link>
          <Button variant="outline" className="gap-2">
            <Download className="h-4 w-4" />
            Download All
          </Button>
          <Link href="/publish">
            <Button className="gap-2">
              <Share2 className="h-4 w-4" />
              Publish
            </Button>
          </Link>
        </div>
      </div>

      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle>Generated Content</CardTitle>
              <CardDescription>
                Compare and select your favorite variants
              </CardDescription>
            </div>
            <div className="flex gap-2">
              <Badge>High Energy</Badge>
              <Badge variant="outline">Instagram</Badge>
              <Badge variant="outline">TikTok</Badge>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          <Tabs value={activeTab} onValueChange={(value) => setActiveTab(value as AssetType)}>
            <TabsList className="grid w-full grid-cols-5">
              <TabsTrigger value="poster">Poster</TabsTrigger>
              <TabsTrigger value="caption">Caption</TabsTrigger>
              <TabsTrigger value="quote_card">Quote Card</TabsTrigger>
              <TabsTrigger value="script">Script</TabsTrigger>
              <TabsTrigger value="music">Music</TabsTrigger>
            </TabsList>

            <TabsContent value="poster" className="mt-6">
              <VariantComparison
                variants={getAssetsByType('poster')}
                selectedVariantId={selectedVariants.poster}
                onSelect={handleVariantSelect}
              />
              {selectedVariants.poster && (
                <div className="mt-4 flex justify-end">
                  <Link href={`/canvas/${selectedVariants.poster}`}>
                    <Button className="gap-2">
                      <Edit className="h-4 w-4" />
                      Edit in Canvas
                    </Button>
                  </Link>
                </div>
              )}
            </TabsContent>

            <TabsContent value="caption" className="mt-6">
              <VariantComparison
                variants={getAssetsByType('caption')}
                selectedVariantId={selectedVariants.caption}
                onSelect={handleVariantSelect}
              />
              {selectedVariants.caption && (
                <div className="mt-4 flex justify-end">
                  <Link href={`/canvas/${selectedVariants.caption}`}>
                    <Button className="gap-2">
                      <Edit className="h-4 w-4" />
                      Edit in Canvas
                    </Button>
                  </Link>
                </div>
              )}
            </TabsContent>

            <TabsContent value="quote_card" className="mt-6">
              <div className="flex h-64 items-center justify-center rounded-lg border border-dashed">
                <p className="text-muted-foreground">No quote cards generated yet</p>
              </div>
            </TabsContent>

            <TabsContent value="script" className="mt-6">
              <div className="flex h-64 items-center justify-center rounded-lg border border-dashed">
                <p className="text-muted-foreground">No scripts generated yet</p>
              </div>
            </TabsContent>

            <TabsContent value="music" className="mt-6">
              <div className="flex h-64 items-center justify-center rounded-lg border border-dashed">
                <p className="text-muted-foreground">No music generated yet</p>
              </div>
            </TabsContent>
          </Tabs>
        </CardContent>
      </Card>
    </div>
  )
}
