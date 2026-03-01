'use client'

import { useState } from 'react'
import Link from 'next/link'
import { ArrowLeft, Save, Sparkles, Download, Undo, Redo } from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Textarea } from '@/components/ui/textarea'
import { ToneSlider } from '@/components/canvas/ToneSlider'
import { InlineReprompt } from '@/components/canvas/InlineReprompt'
import { updateAsset, regenerateAsset } from '@/lib/api'

export default function CanvasPage({ params }: { params: { asset_id: string } }) {
  const [content, setContent] = useState(
    'Spring break mode: ACTIVATED ✨\n\nFinally time to step away from the books and soak up some sun. Who else is ready for beach days and late nights? 🌊\n\n#SpringBreak2026 #BeachVibes #StudentLife'
  )
  const [tone, setTone] = useState(50)
  const [selectedText, setSelectedText] = useState('')
  const [showReprompt, setShowReprompt] = useState(false)
  const [saving, setSaving] = useState(false)

  const handleTextSelection = () => {
    const selection = window.getSelection()?.toString()
    if (selection) {
      setSelectedText(selection)
      setShowReprompt(true)
    }
  }

  const handleRegenerate = async (prompt: string) => {
    try {
      const result = await regenerateAsset(params.asset_id, prompt)
      setContent(result.content)
    } catch (error) {
      console.error('Failed to regenerate:', error)
    }
  }

  const handleSave = async () => {
    setSaving(true)
    try {
      await updateAsset(params.asset_id, { content })
      alert('Changes saved successfully!')
    } catch (error) {
      console.error('Failed to save:', error)
      alert('Failed to save changes')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-4">
          <Link href="/content-pack/pack1">
            <Button variant="ghost" size="icon">
              <ArrowLeft className="h-5 w-5" />
            </Button>
          </Link>
          <div>
            <h1 className="text-3xl font-bold">Content Canvas</h1>
            <p className="text-muted-foreground">
              Edit and refine your content
            </p>
          </div>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" size="icon">
            <Undo className="h-4 w-4" />
          </Button>
          <Button variant="outline" size="icon">
            <Redo className="h-4 w-4" />
          </Button>
          <Button variant="outline" className="gap-2">
            <Download className="h-4 w-4" />
            Export
          </Button>
          <Button onClick={handleSave} disabled={saving} className="gap-2">
            <Save className="h-4 w-4" />
            {saving ? 'Saving...' : 'Save'}
          </Button>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2 space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Content Editor</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <p className="text-sm text-muted-foreground">
                  Select text and click "Make it More Me" to customize
                </p>
                <div className="relative">
                  <Textarea
                    value={content}
                    onChange={(e) => setContent(e.target.value)}
                    onMouseUp={handleTextSelection}
                    className="min-h-[300px] font-mono text-base"
                  />
                </div>
              </div>
              <Button
                variant="outline"
                className="w-full gap-2"
                onClick={() => setShowReprompt(true)}
              >
                <Sparkles className="h-4 w-4" />
                Make it More Me
              </Button>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Preview</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="rounded-lg border bg-gradient-to-br from-purple-50 to-blue-50 p-6">
                <div className="mx-auto max-w-md space-y-4 rounded-xl bg-white p-6 shadow-lg">
                  <div className="flex items-center gap-3">
                    <div className="h-10 w-10 rounded-full bg-primary" />
                    <div>
                      <p className="font-semibold">Your Brand</p>
                      <p className="text-xs text-muted-foreground">2 hours ago</p>
                    </div>
                  </div>
                  <div className="aspect-square rounded-lg bg-muted" />
                  <p className="whitespace-pre-wrap text-sm">{content}</p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Tone Adjustment</CardTitle>
            </CardHeader>
            <CardContent>
              <ToneSlider value={tone} onChange={setTone} />
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>AI Suggestions</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <Button variant="outline" className="w-full justify-start" size="sm">
                🎯 Add more emojis
              </Button>
              <Button variant="outline" className="w-full justify-start" size="sm">
                ✨ Make it more engaging
              </Button>
              <Button variant="outline" className="w-full justify-start" size="sm">
                📝 Shorten the text
              </Button>
              <Button variant="outline" className="w-full justify-start" size="sm">
                🔥 Add a call-to-action
              </Button>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Content Stats</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-muted-foreground">Characters:</span>
                <span className="font-medium">{content.length}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-muted-foreground">Words:</span>
                <span className="font-medium">{content.split(/\s+/).length}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-muted-foreground">Hashtags:</span>
                <span className="font-medium">
                  {(content.match(/#\w+/g) || []).length}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-muted-foreground">Emojis:</span>
                <span className="font-medium">
                  {(content.match(/[\p{Emoji}]/gu) || []).length}
                </span>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>

      <InlineReprompt
        selectedText={selectedText}
        onRegenerate={handleRegenerate}
        isOpen={showReprompt}
        onClose={() => setShowReprompt(false)}
      />
    </div>
  )
}
