import {
  VibeCheckRequest,
  VibeCheckResponse,
  GenerateContentRequest,
  ContentPack,
  GeneratedAsset,
  VibeScan,
  ScheduledPost,
  Analytics,
  Collaborator,
  PlatformConnection
} from './types'

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000'

async function fetchAPI<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const url = `${API_BASE_URL}${endpoint}`
  
  const response = await fetch(url, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
  })

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Unknown error' }))
    throw new Error(error.detail || `API error: ${response.statusText}`)
  }

  return response.json()
}

// Vibe Check & Content Generation
export async function vibeCheck(data: VibeCheckRequest): Promise<VibeCheckResponse> {
  return fetchAPI('/api/v1/vibe/check', {
    method: 'POST',
    body: JSON.stringify(data),
  })
}

export async function generateContent(data: GenerateContentRequest): Promise<ContentPack> {
  return fetchAPI('/api/v1/vibe/generate', {
    method: 'POST',
    body: JSON.stringify(data),
  })
}

export async function getContentPack(packId: string): Promise<ContentPack & { assets: GeneratedAsset[] }> {
  return fetchAPI(`/api/v1/vibe/pack/${packId}`)
}

// Vibe Scan
export async function scanVibe(packId: string): Promise<VibeScan> {
  return fetchAPI('/api/v1/scan/vibe', {
    method: 'POST',
    body: JSON.stringify({ pack_id: packId }),
  })
}

// Asset Management
export async function updateAsset(
  assetId: string,
  updates: Partial<GeneratedAsset>
): Promise<GeneratedAsset> {
  return fetchAPI(`/api/v1/asset/${assetId}`, {
    method: 'PATCH',
    body: JSON.stringify(updates),
  })
}

export async function regenerateAsset(
  assetId: string,
  prompt?: string
): Promise<GeneratedAsset> {
  return fetchAPI('/api/v1/asset/regenerate', {
    method: 'POST',
    body: JSON.stringify({ asset_id: assetId, prompt }),
  })
}

// Publishing
export async function schedulePost(data: {
  asset_id: string
  platform: string
  scheduled_for: string
}): Promise<ScheduledPost> {
  return fetchAPI('/api/v1/publish/schedule', {
    method: 'POST',
    body: JSON.stringify(data),
  })
}

export async function publishNow(data: {
  asset_id: string
  platform: string
}): Promise<ScheduledPost> {
  return fetchAPI('/api/v1/publish/now', {
    method: 'POST',
    body: JSON.stringify(data),
  })
}

export async function getCalendar(): Promise<ScheduledPost[]> {
  return fetchAPI('/api/v1/publish/calendar')
}

// Analytics
export async function getVibeReport(): Promise<Analytics> {
  return fetchAPI('/api/v1/analytics/vibe-report')
}

// Collaboration
export async function inviteCollaborator(data: {
  project_id: string
  email: string
  role: string
}): Promise<Collaborator> {
  return fetchAPI('/api/v1/collab/invite', {
    method: 'POST',
    body: JSON.stringify(data),
  })
}

export async function getProjectCollaborators(projectId: string): Promise<Collaborator[]> {
  return fetchAPI(`/api/v1/collab/project/${projectId}`)
}
