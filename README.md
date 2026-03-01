# Vibe Studio

**A GenAI-powered social media content generation platform for students**

Vibe Studio helps students create authentic, engaging social media content tailored to their unique voice and target audience. Built with Next.js 14, TypeScript, Tailwind CSS, and shadcn/ui.

---

## 🚀 Features

- **Vibe Check**: 30-second guided intake form with 5 vibe energy options, audience targeting, and platform selection
- **AI Content Generation**: Automatically generate posters, captions, quote cards, scripts, and music suggestions
- **Content Canvas**: Interactive editor with tone sliders, inline text editing, and "make it more me" prompts
- **Brand Kit Manager**: Upload logos, choose colors, select fonts, and preview your brand identity
- **Vibe Scan**: Authenticity checker with bias detection, platform fit analysis, and improvement suggestions
- **Publishing Tools**: One-click publishing, scheduling, and best time recommendations
- **Content Calendar**: 30-day drag-drop calendar with scheduled post slots and status tracking
- **Collaboration**: Team invites, role management, comment overlays, and approval workflows
- **Weekly Vibe Report**: Content DNA charts, burnout meter, top posts analysis, and AI-generated insights

---

## 📋 Tech Stack

- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **UI Components**: shadcn/ui
- **Authentication**: Supabase Auth
- **Database**: Supabase (PostgreSQL)
- **Backend API**: FastAPI (separate backend repo)
- **Charts**: Recharts
- **Icons**: Lucide React

---

## 📁 Project Structure

```
vibe-studio/
├── app/
│   ├── (auth)/
│   │   ├── login/page.tsx
│   │   └── signup/page.tsx
│   ├── (dashboard)/
│   │   ├── layout.tsx
│   │   ├── page.tsx                    # Dashboard home
│   │   ├── projects/
│   │   │   ├── page.tsx
│   │   │   └── [id]/page.tsx
│   │   ├── vibe-check/page.tsx
│   │   ├── content-pack/[pack_id]/page.tsx
│   │   ├── canvas/[asset_id]/page.tsx
│   │   ├── brand-kit/page.tsx
│   │   ├── publish/page.tsx
│   │   ├── calendar/page.tsx
│   │   ├── collab/[project_id]/page.tsx
│   │   ├── vibe-report/page.tsx
│   │   └── scan/[pack_id]/page.tsx
│   ├── globals.css
│   └── layout.tsx
├── components/
│   ├── layout/
│   │   ├── Sidebar.tsx
│   │   └── TopBar.tsx
│   ├── ui/                             # shadcn/ui components
│   ├── vibe/
│   │   ├── VibeEnergySelector.tsx
│   │   ├── PlatformPicker.tsx
│   │   ├── AssetTabs.tsx
│   │   ├── VariantComparison.tsx
│   │   ├── ScanFlagCard.tsx
│   │   └── AuthenticityGauge.tsx
│   ├── canvas/
│   │   ├── ToneSlider.tsx
│   │   └── InlineReprompt.tsx
│   ├── publish/
│   │   ├── PlatformConnectButton.tsx
│   │   ├── CalendarGrid.tsx
│   │   └── ScheduleSlot.tsx
│   ├── brand/
│   │   ├── ColorPicker.tsx
│   │   ├── FontSelector.tsx
│   │   └── BrandPreview.tsx
│   └── analytics/
│       ├── ContentDNAChart.tsx
│       ├── BurnoutMeter.tsx
│       └── TopPostsGrid.tsx
├── lib/
│   ├── supabase.ts                     # Supabase client
│   ├── api.ts                          # API wrapper for backend
│   ├── types.ts                        # TypeScript interfaces
│   ├── constants.ts                    # App constants & enums
│   └── utils.ts                        # Utility functions
├── middleware.ts                       # Auth middleware
├── package.json
├── tsconfig.json
├── tailwind.config.ts
├── next.config.js
└── .env.example
```

---

## 🛠️ Setup Instructions

### Prerequisites

- Node.js 18+ installed
- A Supabase account and project
- Backend API running (FastAPI)

### 1. Clone the Repository

```bash
git clone <repository-url>
cd vibe-studio
```

### 2. Install Dependencies

```bash
npm install
```

### 3. Environment Variables

Create a `.env.local` file in the root directory:

```env
# Supabase Configuration
NEXT_PUBLIC_SUPABASE_URL=your_supabase_project_url
NEXT_PUBLIC_SUPABASE_ANON_KEY=your_supabase_anon_key

# Backend API Configuration
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

**How to get Supabase credentials:**

1. Go to [supabase.com](https://supabase.com)
2. Create a new project
3. Navigate to Settings → API
4. Copy your Project URL and anon/public key

### 4. Configure Supabase Authentication

In your Supabase dashboard:

1. Go to Authentication → Providers
2. Enable Email authentication
3. Enable Google OAuth (optional but recommended)
4. Add your redirect URLs:
   - `http://localhost:3000`
   - Your production URL

### 5. Run the Development Server

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

---

## 🔑 Backend API Integration

This frontend connects to a FastAPI backend with the following endpoints:

### Vibe & Content Generation
- `POST /api/v1/vibe/check` - Submit vibe check form
- `POST /api/v1/vibe/generate` - Generate content pack
- `GET /api/v1/vibe/pack/{pack_id}` - Get content pack with assets

### Vibe Scan
- `POST /api/v1/scan/vibe` - Run authenticity scan

### Asset Management
- `PATCH /api/v1/asset/{id}` - Update asset content
- `POST /api/v1/asset/regenerate` - Regenerate with new prompt

### Publishing
- `POST /api/v1/publish/schedule` - Schedule post
- `POST /api/v1/publish/now` - Publish immediately
- `GET /api/v1/publish/calendar` - Get scheduled posts

### Analytics
- `GET /api/v1/analytics/vibe-report` - Get weekly report

### Collaboration
- `POST /api/v1/collab/invite` - Invite collaborator
- `GET /api/v1/collab/project/{id}` - Get project collaborators

---

## 🎨 Key Features Breakdown

### Vibe Check Flow
1. Select vibe energy (High Energy, Chill, Inspirational, Humorous, Educational)
2. Choose target audience from predefined list
3. Pick platforms (Instagram, LinkedIn, Twitter, TikTok)
4. Add optional context/requirements
5. Generate content pack with 3 variants per asset type

### Content Canvas
- Inline text editing with real-time preview
- Tone slider (Formal ↔ Casual)
- "Make it More Me" reprompt feature
- Character/word/hashtag/emoji counters
- AI suggestions panel

### Vibe Report
- Radar chart showing content type distribution (Content DNA)
- Burnout meter with health recommendations
- Top 3 performing posts with engagement metrics
- AI-generated weekly summary
- Exportable PDF report (future feature)

---

## 🔐 Authentication Flow

1. Users sign up with email/password or Google OAuth
2. Supabase handles session management
3. Middleware checks auth status on all protected routes
4. Unauthenticated users redirected to `/login`
5. Authenticated users accessing auth pages redirected to dashboard

---

## 🚢 Deployment

### Vercel (Recommended)

1. Push your code to GitHub
2. Import project in Vercel
3. Add environment variables
4. Deploy

### Other Platforms

Works on any platform supporting Next.js:
- Netlify
- AWS Amplify
- Railway
- DigitalOcean App Platform

---

## 📦 Database Schema

### Required Tables (create in Supabase)

```sql
-- Users (handled by Supabase Auth)

-- Projects
CREATE TABLE projects (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID REFERENCES auth.users NOT NULL,
  name TEXT NOT NULL,
  description TEXT,
  brand_kit_id UUID,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Brand Kits
CREATE TABLE brand_kits (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID REFERENCES auth.users NOT NULL,
  logo_url TEXT,
  primary_color TEXT NOT NULL,
  secondary_color TEXT NOT NULL,
  accent_color TEXT NOT NULL,
  font_family TEXT NOT NULL,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Content Packs
CREATE TABLE content_packs (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  project_id UUID REFERENCES projects NOT NULL,
  vibe_energy TEXT NOT NULL,
  target_audience TEXT NOT NULL,
  platforms TEXT[] NOT NULL,
  generated_at TIMESTAMPTZ DEFAULT NOW(),
  status TEXT DEFAULT 'generating'
);

-- Generated Assets
CREATE TABLE generated_assets (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  content_pack_id UUID REFERENCES content_packs NOT NULL,
  asset_type TEXT NOT NULL,
  variant_number INT NOT NULL,
  content TEXT NOT NULL,
  metadata JSONB,
  image_url TEXT,
  audio_url TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Scheduled Posts
CREATE TABLE scheduled_posts (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  asset_id UUID REFERENCES generated_assets NOT NULL,
  platform TEXT NOT NULL,
  scheduled_for TIMESTAMPTZ NOT NULL,
  status TEXT DEFAULT 'pending',
  published_at TIMESTAMPTZ,
  error_message TEXT,
  engagement_data JSONB
);

-- Collaborators
CREATE TABLE collaborators (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  project_id UUID REFERENCES projects NOT NULL,
  user_id UUID REFERENCES auth.users NOT NULL,
  role TEXT NOT NULL,
  invited_by UUID REFERENCES auth.users NOT NULL,
  invited_at TIMESTAMPTZ DEFAULT NOW(),
  accepted_at TIMESTAMPTZ
);
```

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📝 License

This project is licensed under the MIT License.

---

## 🆘 Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Email: support@vibestudio.app

---

## 🎯 Roadmap

- [ ] Real-time collaboration with WebSockets
- [ ] Video content generation
- [ ] A/B testing for variants
- [ ] Advanced analytics dashboard
- [ ] Mobile app (React Native)
- [ ] Chrome extension for quick content creation
- [ ] Integration with more platforms (Pinterest, YouTube, etc.)

---

**Built with ❤️ for students by students**
"# AMD-Submission-Repo" 
