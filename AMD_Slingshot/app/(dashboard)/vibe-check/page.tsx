'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import { ArrowLeft, ArrowRight, Sparkles } from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Label } from '@/components/ui/label'
import { Textarea } from '@/components/ui/textarea'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { VibeEnergySelector } from '@/components/vibe/VibeEnergySelector'
import { PlatformPicker } from '@/components/vibe/PlatformPicker'
import { VibeEnergy, Platform } from '@/lib/types'
import { vibeCheck } from '@/lib/api'
import { TARGET_AUDIENCES } from '@/lib/constants'

export default function VibeCheckPage() {
  const router = useRouter()
  const [step, setStep] = useState(1)
  const [loading, setLoading] = useState(false)
  
  const [vibeEnergy, setVibeEnergy] = useState<VibeEnergy>()
  const [targetAudience, setTargetAudience] = useState('')
  const [platforms, setPlatforms] = useState<Platform[]>([])
  const [additionalContext, setAdditionalContext] = useState('')

  const handlePlatformToggle = (platform: Platform) => {
    setPlatforms((prev) =>
      prev.includes(platform)
        ? prev.filter((p) => p !== platform)
        : [...prev, platform]
    )
  }

  const handleSubmit = async () => {
    if (!vibeEnergy || !targetAudience || platforms.length === 0) {
      alert('Please complete all required fields')
      return
    }

    setLoading(true)
    try {
      const response = await vibeCheck({
        vibe_energy: vibeEnergy,
        target_audience: targetAudience,
        platforms,
        project_id: '1', // Mock project ID
        additional_context: additionalContext
      })

      // Redirect to content pack page
      router.push(`/content-pack/${response.content_pack_id}`)
    } catch (error) {
      console.error('Vibe check failed:', error)
      alert('Failed to start vibe check. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const canProceed = (currentStep: number) => {
    switch (currentStep) {
      case 1:
        return !!vibeEnergy
      case 2:
        return !!targetAudience
      case 3:
        return platforms.length > 0
      default:
        return true
    }
  }

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div className="flex items-center gap-4">
        <Button variant="ghost" size="icon" onClick={() => step > 1 ? setStep(step - 1) : router.back()}>
          <ArrowLeft className="h-5 w-5" />
        </Button>
        <div className="flex-1">
          <h1 className="text-3xl font-bold">Vibe Check</h1>
          <p className="text-muted-foreground">
            Let's create content that matches your vibe
          </p>
        </div>
      </div>

      <div className="mb-8 flex items-center gap-2">
        {[1, 2, 3, 4].map((s) => (
          <div
            key={s}
            className={`h-2 flex-1 rounded-full transition-all ${
              s <= step ? 'bg-primary' : 'bg-muted'
            }`}
          />
        ))}
      </div>

      {step === 1 && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Sparkles className="h-5 w-5 text-primary" />
              Step 1: Choose Your Vibe Energy
            </CardTitle>
            <CardDescription>
              What kind of energy do you want your content to have?
            </CardDescription>
          </CardHeader>
          <CardContent>
            <VibeEnergySelector
              selectedEnergy={vibeEnergy}
              onSelect={setVibeEnergy}
            />
          </CardContent>
        </Card>
      )}

      {step === 2 && (
        <Card>
          <CardHeader>
            <CardTitle>Step 2: Target Audience</CardTitle>
            <CardDescription>
              Who are you creating content for?
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="audience">Select your target audience</Label>
              <Select value={targetAudience} onValueChange={setTargetAudience}>
                <SelectTrigger id="audience">
                  <SelectValue placeholder="Choose an audience" />
                </SelectTrigger>
                <SelectContent>
                  {TARGET_AUDIENCES.map((audience) => (
                    <SelectItem key={audience} value={audience}>
                      {audience}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          </CardContent>
        </Card>
      )}

      {step === 3 && (
        <Card>
          <CardHeader>
            <CardTitle>Step 3: Select Platforms</CardTitle>
            <CardDescription>
              Where do you want to publish this content?
            </CardDescription>
          </CardHeader>
          <CardContent>
            <PlatformPicker
              selectedPlatforms={platforms}
              onToggle={handlePlatformToggle}
            />
          </CardContent>
        </Card>
      )}

      {step === 4 && (
        <Card>
          <CardHeader>
            <CardTitle>Step 4: Additional Context (Optional)</CardTitle>
            <CardDescription>
              Add any specific requirements or ideas for your content
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="context">Tell us more about what you want</Label>
              <Textarea
                id="context"
                placeholder="E.g., Include study tips, mention finals week, keep it under 100 words..."
                className="min-h-[120px]"
                value={additionalContext}
                onChange={(e) => setAdditionalContext(e.target.value)}
              />
            </div>
            <div className="rounded-lg bg-muted p-4">
              <h4 className="mb-2 font-semibold">Summary</h4>
              <div className="space-y-1 text-sm text-muted-foreground">
                <p><strong>Vibe:</strong> {vibeEnergy?.replace('_', ' ')}</p>
                <p><strong>Audience:</strong> {targetAudience}</p>
                <p><strong>Platforms:</strong> {platforms.join(', ')}</p>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      <div className="flex justify-between">
        <Button
          variant="outline"
          onClick={() => setStep(Math.max(1, step - 1))}
          disabled={step === 1}
        >
          Back
        </Button>
        {step < 4 ? (
          <Button
            onClick={() => setStep(step + 1)}
            disabled={!canProceed(step)}
            className="gap-2"
          >
            Continue
            <ArrowRight className="h-4 w-4" />
          </Button>
        ) : (
          <Button onClick={handleSubmit} disabled={loading} className="gap-2">
            {loading ? 'Generating...' : 'Generate Content'}
            <Sparkles className="h-4 w-4" />
          </Button>
        )}
      </div>
    </div>
  )
}
