# Tech Stack & Site Architecture Walkthrough

## Overview
This is a **Health Certificate Management System** built for Tunisia's healthcare system. It allows users (doctors, inspectors, and families) to manage, search, and review health certificates with support for medical coding systems (ICD-11, SNOMED).

---

## 🛠️ Tech Stack Tools

### **Frontend Framework**
- **React 19.2.0** - UI library for building interactive components
- **TypeScript** - Type-safe JavaScript for better code quality
- **Vite** - Ultra-fast build tool and development server

### **Styling & UI Components**
- **TailwindCSS** - Utility-first CSS framework for responsive design
- **Radix UI** - Unstyled, accessible component primitives
- **Framer Motion** - Animation library for smooth transitions
- **Lucide React** - Beautiful icon library

### **Routing & Navigation**
- **React Router v7.13** - Client-side routing for multi-page navigation

### **Form Management & Validation**
- **React Hook Form** - Lightweight form state management
- **Zod** - TypeScript-first schema validation
- **@hookform/resolvers** - Integration between hook-form and validation schemas

### **Data & Charts**
- **Recharts** - React charting library for analytics visualizations
- **date-fns** - Modern date utility library

### **Mapping & Location**
- **Leaflet** - Interactive maps library
- **React Leaflet** - React wrapper for Leaflet

### **Internationalization (i18n)**
- **i18next** - Internationalization framework
- **react-i18next** - React binding for i18next
- **Supports:** French (fr.json) & Arabic (ar.json)

### **Build & Code Quality**
- **ESLint** - Code linting and style enforcement
- **PostCSS** - CSS transformation tool
- **Autoprefixer** - Automatically adds vendor prefixes

---

## 🏗️ Application Architecture

### **Directory Structure Explained**

```
src/
├── pages/          # Full page components (routes)
├── components/     # Reusable UI components
│   └── ui/        # Base UI elements (button, input, form, etc.)
├── api.ts         # Mock API & data fetching
├── api/           # API integration modules
├── schema/        # Zod validation schemas
├── types/         # TypeScript type definitions
├── lib/           # Utility functions
├── locales/       # Translation files (i18n)
├── data/          # Static data & constants
├── App.tsx        # Main routing setup
└── main.tsx       # Application entry point
```

### **Data Flow Architecture**

```
┌─────────────────┐
│   User Input    │
│  (Forms, Clicks)│
└────────┬────────┘
         │
    ┌────▼──────┐
    │ Components│  (React)
    └────┬──────┘
         │
    ┌────▼──────┐
    │ API Layer │  (api.ts - Mock data)
    └────┬──────┘
         │
    ┌────▼──────┐
    │   State   │  (localStorage, React Context)
    └────┬──────┘
         │
    ┌────▼──────┐
    │   Display │  (Rendered UI)
    └───────────┘
```

---

## 📱 Core Pages & Their Purpose

### **Authentication**
- **Login** (`/login`) - User authentication entry point
- **Signup** (`/signup`) - New user registration

### **Dashboard** (`/dashboard`)
- Central hub with overview of all features
- Shows statistics by governorate (region)
- Navigation to all major features
- Role-based menu items

### **Certificate Management**
1. **New Certificate** (`/certificates/new`)
   - Create new health certificates
   - Multi-step form (Step1, Step1Part2, Step2, Step3)
   - Uses Stepper component for progress tracking
   - Collects patient info, diagnosis, location data

2. **Search Certificate** (`/certificates/search`)
   - Find existing certificates
   - Search filters and sorting

3. **Scan Certificate** (`/certificates/scan`)
   - Scan QR codes or documents
   - Automated certificate retrieval

### **Medical Coding**
- **ICD-11 Autocomplete** - Medical condition search (International Classification of Diseases)
- **SNOMED Autocomplete** - SNOMED CT medical terminology

### **Analytics & Admin**
- **EpiIntelligence** (`/analytics/epi`) - Epidemiological data analysis
- **CommandCenter** (`/admin/command-center`) - Administrative controls
- **InspectorReview** (`/inspector/review`) - Review and validate certificates

### **User Portals**
- **FamilyPortal** (`/family/portal`) - Family/patient access

---

## 🔑 Key Components & Their Roles

### **Form Components**
- `FormField.tsx` - Reusable form field wrapper
- `FormSection.tsx` - Groups related form fields
- `CascadingLocationSelect.tsx` - Dependent dropdowns (Governorate → Delegation → Municipality)

### **Specialized Components**
- `ICD11Autocomplete.tsx` - Medical diagnosis search
- `SNOMEDAutocomplete.tsx` - SNOMED terminology search
- `MinistryHeader.tsx` - Header with ministry branding

### **Navigation & Layout**
- `Stepper.tsx` - Multi-step form progress indicator
- `Step1.tsx`, `Step1Part2.tsx`, `Step2.tsx`, `Step3.tsx` - Certificate form steps

### **Base UI Components** (`components/ui/`)
- `button.tsx` - Styled buttons
- `input.tsx` - Text input fields
- `select.tsx` - Dropdown selections
- `checkbox.tsx` - Toggle checkboxes
- `radio-group.tsx` - Radio button groups
- `form.tsx` - Form wrapper with hook-form integration
- `textarea.tsx` - Multi-line text input
- `label.tsx` - Form labels
- `calendar.tsx` - Date picker
- `popover.tsx` - Dropdown/tooltip component

---

## 🌍 Internationalization (i18n)

### **How It Works**
1. Files stored in `src/locales/`
   - `ar.json` - Arabic translations
   - `fr.json` - French translations

2. Implementation in `src/i18n.ts`
   - Initializes i18next
   - Detects browser language
   - Falls back to French if needed

3. Usage in Components
   ```typescript
   import { useTranslation } from "react-i18next";
   
   const { t, i18n } = useTranslation();
   const isRTL = i18n.language === "ar"; // Right-to-left for Arabic
   ```

---

## 📊 Data Flow Example: Creating a Certificate

```
1. USER CLICKS "New Certificate"
   ↓
2. ROUTES TO /certificates/new
   ↓
3. LOADS NewCertificate PAGE COMPONENT
   ↓
4. DISPLAYS Stepper + Form Steps
   Step 1: Basic patient info
   Step 1.5: Location selection (cascading dropdowns)
   Step 2: Medical information (ICD-11 coding)
   Step 3: Verification & submission
   ↓
5. USER FILLS FORM
   - React Hook Form manages form state
   - Zod validates each field
   ↓
6. USER CLICKS "SUBMIT"
   ↓
7. VALIDATION RUNS
   - Zod checks all required fields
   - If invalid: shows error messages
   ↓
8. DATA SENT TO API
   - api.ts processes the data
   - Returns confirmation
   ↓
9. DATA STORED
   - localStorage saves user info
   - Certificate created/confirmed
   ↓
10. USER REDIRECTED
    - Confirmation message shown
    - Navigates to dashboard or certificate search
```

---

## 🔐 Authentication & Roles

### **User Roles**
- **family** - Patient/family member (default)
- **doctor** - Healthcare provider
- **insp_admin** - Inspector/administrator

### **Role Detection**
```typescript
const role = localStorage.getItem("userRole") || "family";
```

### **Role-Based UI**
Dashboard shows different options based on role:
- **Doctors**: Can create/review certificates
- **Inspectors**: Access command center & review page
- **Families**: Access family portal

---

## 📍 Location Hierarchy System

### **Data Structure**
The app uses a 3-level location hierarchy (Tunisia):

```
Governorate (Region)
├── Delegation (Sub-region)
│   └── Municipality (Town/City)
```

### **Mock Data in api.ts**
- 24 Governorates (e.g., Tunis, Sfax, Nabeul)
- Multiple delegations per governorate
- Multiple municipalities per delegation
- All with French & Arabic names

### **Component: CascadingLocationSelect**
- First dropdown: Select Governorate
- Second dropdown: Auto-populates Delegations for that Governorate
- Third dropdown: Auto-populates Municipalities for that Delegation

---

## 🎨 Styling Approach

### **TailwindCSS Utility Classes**
```typescript
<div className="bg-white p-4 rounded-lg shadow-md hover:shadow-lg transition-shadow">
```

### **Component Composition**
- Uses Radix UI primitives for accessibility
- TailwindCSS for styling
- Custom theme in `tailwind.config.js`

### **Motion & Animation**
- Framer Motion for page transitions
- Smooth component appearance/disappearance
- Staggered animations for lists

---

## 🚀 Build & Development Commands

### **Development**
```bash
npm run dev
```
- Starts Vite dev server
- Hot Module Replacement (HMR) enabled
- Instant updates on code changes

### **Build for Production**
```bash
npm run build
```
- TypeScript compilation (`tsc -b`)
- Vite production build
- Optimized bundle output to `dist/`

### **Preview Production Build**
```bash
npm run preview
```
- Local preview of production build

### **Code Quality**
```bash
npm run lint
```
- Runs ESLint
- Checks code style and errors

---

## 🔗 API Integration

### **Current Implementation**
- **Mock API in api.ts** - Returns hardcoded data
- Defines interfaces:
  - `Governorate` - Region data
  - `Delegation` - Sub-region data
  - `Municipality` - Town/city data

### **Future Real API**
To connect to a real backend:
1. Replace mock data in `api.ts` with actual fetch calls
2. Update endpoints to your server
3. Handle authentication tokens
4. Implement error handling

---

## 📊 Analytics & Statistics

### **Dashboard Statistics**
- Bar chart showing certificate counts by governorate
- Data from `src/data/statisticsData.ts`
- Uses Recharts library for rendering

### **EpiIntelligence Page**
- Epidemiological analysis
- Disease trend visualization
- Regional health statistics

---

## ✅ Form Validation

### **Zod Schemas** (`src/schema/`)
Define validation rules for all forms:
```typescript
const certificateSchema = z.object({
  patientName: z.string().min(1, "Name required"),
  governorate: z.string().min(1, "Select governorate"),
  diagnosis: z.string().min(1, "Enter diagnosis"),
  // ... more fields
});
```

### **React Hook Form Integration**
- Binds form to schema
- Shows real-time validation errors
- Prevents submission until valid

---

## 🌐 Responsive Design

### **Mobile-First Approach**
- TailwindCSS responsive classes
- Flexbox & Grid layouts
- Touch-friendly buttons & inputs
- Breakpoints: sm, md, lg, xl

### **RTL Support**
- Detects Arabic language
- Dynamically applies RTL styling
- Mirrors layout direction

---

## 📦 Project Dependencies Summary

| Category | Tools |
|----------|-------|
| **Framework** | React, TypeScript, Vite |
| **UI** | Radix UI, TailwindCSS, Lucide Icons |
| **Forms** | React Hook Form, Zod |
| **Routing** | React Router v7 |
| **Charts** | Recharts |
| **Maps** | Leaflet, React Leaflet |
| **i18n** | i18next, react-i18next |
| **Animation** | Framer Motion |
| **Code Quality** | ESLint, TypeScript |

---

## 🎯 User Journey Example

### **New User: Doctor Creating Certificate**

```
1. Visit site → redirected to /login
2. Login with credentials
3. Role set to "doctor" in localStorage
4. Redirected to /dashboard
5. Clicks "New Certificate" button
6. Navigates to /certificates/new
7. Fills out 4-step form:
   - Step 1: Patient basic info
   - Step 2: Location selection (cascading)
   - Step 3: Medical coding (ICD-11)
   - Step 4: Review & confirm
8. Form validates with Zod
9. Submits to API
10. Redirected with confirmation
11. Certificate appears in /certificates/search
```

---

## 📋 Summary: How It All Works Together

1. **User opens browser** → Vite serves optimized app
2. **React Router** manages navigation between pages
3. **Components render** with TailwindCSS styling + Framer Motion
4. **Forms collect data** via React Hook Form + Zod validation
5. **API layer** (currently mock) handles data
6. **localStorage** persists user session & role
7. **i18next** provides French/Arabic translations
8. **Charts** visualize statistics with Recharts
9. **Responsive design** adapts to all screen sizes
10. **Build process** (Vite + TypeScript) creates optimized production bundle

---

## 🔍 Quick Reference: File Locations

| Feature | File |
|---------|------|
| Routing | `src/App.tsx` |
| Dashboard | `src/pages/Dashboard.tsx` |
| Certificate Creation | `src/pages/NewCertificate.tsx` |
| Form Validation | `src/schema/index.ts` |
| API/Data | `src/api.ts` |
| Translations | `src/locales/ar.json`, `src/locales/fr.json` |
| Base Components | `src/components/ui/` |
| Styling Config | `tailwind.config.js`, `postcss.config.js` |

---

This walkthrough provides a complete understanding of the tech stack and how the system works from user interaction to data storage. Each tool serves a specific purpose in creating a responsive, accessible, and maintainable health certificate management platform.
