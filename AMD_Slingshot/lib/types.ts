export type VibeEnergy = 'high_energy' | 'chill' | 'inspirational' | 'humorous' | 'educational'
export type Platform = 'instagram' | 'linkedin' | 'twitter' | 'tiktok'
export type AssetType = 'poster' | 'caption' | 'quote_card' | 'script' | 'music'
export type CollaboratorRole = 'writer' | 'designer' | 'reviewer' | 'publisher'
export type PostStatus = 'pending' | 'published' | 'failed' | 'scheduled'

export interface User {
  id: string
  email: string
  full_name: string
  avatar_url?: string
  created_at: string
  updated_at: string
}

export interface Project {
  id: string
  user_id: string
  name: string
  description?: string
  brand_kit_id?: string
  created_at: string
  updated_at: string
}

export interface BrandKit {
  id: string
  user_id: string
  logo_url?: string
  primary_color: string
  secondary_color: string
  accent_color: string
  font_family: string
  created_at: string
  updated_at: string
}

export interface ContentPack {
  id: string
  project_id: string
  vibe_energy: VibeEnergy
  target_audience: string
  platforms: Platform[]
  generated_at: string
  status: 'generating' | 'ready' | 'failed'
}

export interface GeneratedAsset {
  id: string
  content_pack_id: string
  asset_type: AssetType
  variant_number: 1 | 2 | 3
  content: string
  metadata: Record<string, any>
  image_url?: string
  audio_url?: string
  created_at: string
  updated_at: string
}

export interface VibeScan {
  id: string
  content_pack_id: string
  authenticity_score: number
  flags: ScanFlag[]
  platform_fit: Record<Platform, number>
  recommendations: string[]
  scanned_at: string
}

export interface ScanFlag {
  type: 'bias' | 'tone' | 'clarity' | 'authenticity' | 'engagement'
  severity: 'low' | 'medium' | 'high'
  title: string
  description: string
  affected_text?: string
}

export interface ScheduledPost {
  id: string
  asset_id: string
  platform: Platform
  scheduled_for: string
  status: PostStatus
  published_at?: string
  error_message?: string
  engagement_data?: {
    likes: number
    comments: number
    shares: number
    views: number
  }
}

export interface Collaborator {
  id: string
  project_id: string
  user_id: string
  role: CollaboratorRole
  invited_by: string
  invited_at: string
  accepted_at?: string
}

export interface Comment {
  id: string
  asset_id: string
  user_id: string
  content: string
  resolved: boolean
  created_at: string
}

export interface Analytics {
  id: string
  user_id: string
  week_start: string
  week_end: string
  content_dna: {
    high_energy: number
    chill: number
    inspirational: number
    humorous: number
    educational: number
  }
  burnout_score: number
  best_posts: {
    asset_id: string
    platform: Platform
    engagement_score: number
    thumbnail_url?: string
  }[]
  llm_summary: string
  generated_at: string
}

export interface VibeCheckRequest {
  vibe_energy: VibeEnergy
  target_audience: string
  platforms: Platform[]
  project_id: string
  additional_context?: string
}

export interface VibeCheckResponse {
  content_pack_id: string
  estimated_time: number
  status: string
}

export interface GenerateContentRequest {
  content_pack_id: string
  asset_types: AssetType[]
}

export interface PlatformConnection {
  platform: Platform
  connected: boolean
  account_name?: string
  connected_at?: string
}
