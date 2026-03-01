import { VibeEnergy, Platform, AssetType, CollaboratorRole } from './types'

export const VIBE_ENERGIES: { value: VibeEnergy; label: string; icon: string; description: string }[] = [
  {
    value: 'high_energy',
    label: 'High Energy',
    icon: '⚡',
    description: 'Bold, exciting, action-packed content that grabs attention'
  },
  {
    value: 'chill',
    label: 'Chill',
    icon: '🌊',
    description: 'Relaxed, calm, and easy-going vibes'
  },
  {
    value: 'inspirational',
    label: 'Inspirational',
    icon: '✨',
    description: 'Motivational and uplifting content that inspires action'
  },
  {
    value: 'humorous',
    label: 'Humorous',
    icon: '😄',
    description: 'Fun, witty, and entertaining content'
  },
  {
    value: 'educational',
    label: 'Educational',
    icon: '📚',
    description: 'Informative content that teaches and explains'
  }
]

export const PLATFORMS: { value: Platform; label: string; color: string }[] = [
  { value: 'instagram', label: 'Instagram', color: '#E4405F' },
  { value: 'linkedin', label: 'LinkedIn', color: '#0A66C2' },
  { value: 'twitter', label: 'Twitter', color: '#1DA1F2' },
  { value: 'tiktok', label: 'TikTok', color: '#000000' }
]

export const ASSET_TYPES: { value: AssetType; label: string }[] = [
  { value: 'poster', label: 'Poster' },
  { value: 'caption', label: 'Caption' },
  { value: 'quote_card', label: 'Quote Card' },
  { value: 'script', label: 'Script' },
  { value: 'music', label: 'Music' }
]

export const COLLABORATOR_ROLES: { value: CollaboratorRole; label: string; description: string }[] = [
  { value: 'writer', label: 'Writer', description: 'Can edit text and captions' },
  { value: 'designer', label: 'Designer', description: 'Can edit visual assets' },
  { value: 'reviewer', label: 'Reviewer', description: 'Can comment and approve' },
  { value: 'publisher', label: 'Publisher', description: 'Can publish to platforms' }
]

export const FONT_OPTIONS = [
  'Inter',
  'Roboto',
  'Open Sans',
  'Lato',
  'Montserrat',
  'Poppins',
  'Raleway',
  'Playfair Display',
  'Merriweather'
]

export const TARGET_AUDIENCES = [
  'High School Students',
  'College Students',
  'Young Professionals',
  'Entrepreneurs',
  'Creatives',
  'Tech Enthusiasts',
  'Fitness Community',
  'Gamers',
  'General Public'
]
