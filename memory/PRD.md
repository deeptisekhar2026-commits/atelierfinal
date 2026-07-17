# Atelier Curriculum — PRD

## Original Problem Statement
A private web app **Atelier Curriculum** for a preschool. Admin manages 4 classes (Pre-Nursery, Nursery, K1, K2) × 10 months (Jan, Feb, Mar, Jun–Dec) of Reggio-inspired daily lesson plans. Each class has a password → view active month curriculum (view only). Admin password → edit content, change theme/timings/passwords, select which month is live for each class, and download Excel.

## Architecture
- **Backend**: FastAPI + Motor (MongoDB). Auth: bcrypt-hashed passwords stored in a singleton `config` doc; JWT (HS256) tokens with `role` claim.
- **Frontend**: React + Tailwind + Shadcn UI. Fonts: Cormorant Garamond (headings) + Outfit (body). Warm red/cream palette.
- **Excel**: openpyxl — one styled worksheet per class-month, 4 weeks × 5 days grid with time-blocks.
- **Curriculum**: procedurally generated in `curriculum_seed.py` respecting all user rules (Mystery Box Mondays, Show & Tell Thursdays, STEM Fridays, Snack 10:30–10:45, letter progression W1→W4, Hindi Tue+Thu for K1/K2, daily Reggio provocation for K1/K2, 9:00–11:30 for Pre-N/Nursery, 9:00–13:00 for K1/K2).

## User Personas
- **Teacher (per class)** — reads the day's plan.
- **Admin** — publishes months, edits content, downloads Excel, manages passwords.

## Core Requirements (static)
1. 5 password-only logins.
2. Admin sets active month per class → teachers see only that.
3. Full CRUD on curriculum in admin panel.
4. Excel download admin-only.
5. Class-specific structure (short day vs. 4-hour day).
6. Reggio-inspired provocations, images from curated Unsplash URLs.

## Implemented (2026-02)
- Password-only auth for 5 roles with bcrypt + JWT.
- Seeded 40 curricula (4 classes × 10 months) with detailed daily time-blocked plans.
- Teacher portal: hero, weekly tabs, day cards with tagged blocks, rhymes/stories sidebar, circular banner.
- Admin portal: bento grid month-selectors per class, curriculum editor (block-level textareas), Excel download, password/circular/timings/theme editors, regenerate-from-template action.
- Styled Excel workbook per class-month with colour-tagged blocks.
- Testing agent: 100% pass on backend + frontend + integration.

## Prioritised Backlog
- **P1** — Deep PDF-content extraction: fold the specific rhymes/stories/provocations from the user's provided PDFs (50-80 MB each) into each month's data.
- **P1** — Rich text / image upload per block from admin panel (currently image URLs live in seed data).
- **P2** — Multi-user teacher accounts (per teacher, per class) with attendance/notes.
- **P2** — Parent-facing view (read-only snapshots).
- **P2** — Emergent Object Storage for uploaded lesson-plan photos.
- **P2** — PDF export in addition to Excel.
- **P3** — Analytics: which day/week was viewed most.

## Login Credentials (see /app/memory/test_credentials.md)
Admin can change any of these from Admin Panel → Passwords.
