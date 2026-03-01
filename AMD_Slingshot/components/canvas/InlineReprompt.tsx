'use client'

import { useState } from 'react'
import { Sparkles } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Textarea } from '@/components/ui/textarea'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog'

interface InlineRepromptProps {
  selectedText: string
  onRegenerate: (prompt: string) => void
  isOpen: boolean
  onClose: () => void
}

export function InlineReprompt({ selectedText, onRegenerate, isOpen, onClose }: InlineRepromptProps) {
  const [prompt, setPrompt] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async () => {
    setLoading(true)
    await onRegenerate(prompt)
    setLoading(false)
    setPrompt('')
    onClose()
  }

  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2">
            <Sparkles className="h-5 w-5 text-primary" />
            Make it More You
          </DialogTitle>
          <DialogDescription>
            Tell us how you'd like to change this text
          </DialogDescription>
        </DialogHeader>
        <div className="space-y-4">
          <div className="rounded-lg bg-muted p-3">
            <p className="text-sm font-medium">Selected text:</p>
            <p className="mt-1 text-sm italic">&quot;{selectedText}&quot;</p>
          </div>
          <div className="space-y-2">
            <Textarea
              placeholder="E.g., Make it more casual, add more energy, include an emoji..."
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              className="min-h-[100px]"
            />
          </div>
        </div>
        <DialogFooter>
          <Button variant="outline" onClick={onClose}>
            Cancel
          </Button>
          <Button onClick={handleSubmit} disabled={!prompt || loading}>
            {loading ? 'Regenerating...' : 'Regenerate'}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
