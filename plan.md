# TPM-Pilot Frontend Enhancement Plan

## Overview
1. Remove demo/fake data, connect pages to real backend APIs
2. Make Settings button functional (user profile + language switch)
3. Add i18n support with Chinese/English switching

## Step 1: Install i18n dependencies
- `pnpm add react-i18next i18next` (lightweight, no extra antd deps needed)

## Step 2: Create i18n infrastructure
- `web/src/locales/zh.ts` — Chinese translations
- `web/src/locales/en.ts` — English translations
- `web/src/locales/index.ts` — i18next config with localStorage persistence

## Step 3: Wire i18n into App.tsx
- Wrap with `<I18nextProvider>`, switch `antd/locale` based on current language
- Extract `useTranslation` hook usage

## Step 4: Create Settings page (`web/src/pages/Settings/index.tsx`)
- User profile display (from `authApi.me()`)
- Language switch (Chinese/English radio)
- Theme preference
- Route: `/settings`

## Step 5: Update MainLayout
- Replace hardcoded `menuData` labels with `t()` calls
- Wire Settings button → `navigate('/settings')`
- Show actual user name from localStorage in avatar
- Add language toggle in header (simple `<Switch>` or icon button)

## Step 6: Replace demo data with real API calls

### Dashboard (`pages/Dashboard/index.tsx`)
- Fetch schedule list via `scheduleApi.list()` → compute overall progress from task dates
- Fetch risks via `riskApi.list()` → count active risks
- Fetch defects via `defectApi.list()` → count open bugs
- Show "no data" empty state when no schedule selected

### Materials (`pages/Materials/index.tsx`)
- **Backend has no materials endpoint yet** → Add a lightweight materials model + CRUD to scheduler service (or keep demo data but mark as "sample data, connect to your ERP/MES")
- Better approach: Keep demo data as sample, add a note that Materials module requires MES/ERP integration. The Import/Export buttons stay as placeholders with proper i18n messages.

### SIT (`pages/SIT/index.tsx`)
- **Backend has no SIT endpoint yet** → Same approach as Materials: keep demo data as template, mark clearly
- Alternatively, store SIT data as part of schedule tasks (phase=PD4/DVT)

### Schedule (`pages/Schedule/index.tsx`)
- Already connected to real APIs ✅
- Edit button → open ModalForm to edit task inline (name, duration, assignees, notes)
- No changes needed for demo data removal

## Step 7: Add i18n to all pages
- Dashboard, Schedule, Materials, Risks, Defects, SIT, Login
- All page titles, column headers, button labels, messages
- Keep Chinese status tags (`待下单`, `已下单`, etc.) consistent

## File changes summary
| File | Action |
|------|--------|
| `web/src/locales/index.ts` | NEW — i18n config |
| `web/src/locales/zh.ts` | NEW — Chinese translations |
| `web/src/locales/en.ts` | NEW — English translations |
| `web/src/pages/Settings/index.tsx` | NEW — Settings page |
| `web/src/App.tsx` | MODIFY — add I18nextProvider, locale switch |
| `web/src/layouts/MainLayout.tsx` | MODIFY — i18n labels, settings nav, user name, language toggle |
| `web/src/pages/Dashboard/index.tsx` | MODIFY — fetch real data, i18n |
| `web/src/pages/Schedule/index.tsx` | MODIFY — i18n, edit modal |
| `web/src/pages/Materials/index.tsx` | MODIFY — i18n, sample data note |
| `web/src/pages/Risks/index.tsx` | MODIFY — i18n |
| `web/src/pages/Defects/index.tsx` | MODIFY — i18n |
| `web/src/pages/SIT/index.tsx` | MODIFY — i18n, sample data note |
| `web/src/pages/Login/index.tsx` | MODIFY — i18n |
| `web/src/services/api.ts` | MODIFY — add userApi endpoints |
| `web/src/stores/projectStore.tsx` | MODIFY — add user state |
| `web/package.json` | MODIFY — add react-i18next, i18next |
