# AuditIQ Master Project Roadmap, Architecture Blueprint & Development Rules

AuditIQ is a premium, enterprise-grade AI Business Transformation Advisor SaaS. It analyzes business operations, identifies manual bottlenecks, evaluates AI readiness, and generates comprehensive transformation strategies, automation roadmaps, financial ROI forecasts, and implementation plans.

This document serves as the master specification, blueprint, and development rules for the engineering team.

---

## 1. AuditIQ Engineering Principles

1. **Solve business problems before adding features**: Technology serves the user; never build features in search of a problem.
2. **Simplicity over cleverness**: Write code that is explicit and easy to read. Avoid over-engineering.
3. **Performance is a feature**: Keep dashboard interactions fast (<2s load) and minimize runtime overhead.
4. **Accessibility is mandatory**: Conformance to WCAG 2.1 AA guidelines is a non-negotiable standard.
5. **Security by default**: Build with OWASP Top 10 mitigation strategies implemented at the design level.
6. **Mobile-first design**: Interfaces must scale gracefully across all form factors.
7. **Every feature must provide measurable value**: Use product analytics to confirm user activation and utility.
8. **Reusability over duplication**: Extract shared logic into hooks, utilities, or services to preserve a DRY codebase.
9. **AI assists users; it never replaces their judgment**: Position generated analysis as a starting blueprint that users modify.
10. **Code should be understandable six months later**: Maintain documentation integrity, write clear comments, and self-document via explicit naming.
11. **Prefer explicit behavior over hidden magic**: Avoid implicit side effects; state mutations must be traceable.
12. **Document important decisions**: Use Architecture Decision Records (ADRs) to track key architecture deviations.
13. **Optimize only after measuring**: Use profiling tools, lighthouse audits, and pg_stat statements before optimizing.
14. **Build for maintainability before scale**: Maintain a clean, modular component tree first, then scale horizontal API processes.
15. **Every commit should leave the codebase in a better state**: Clean up dead code, resolve typescript warnings, and update documentation continuously.

---

## 2. Architecture Decision Records (ADR)

### ADR-001: FastAPI for API Gateway
* **Decision**: Use FastAPI instead of Express or Django for the primary API gateway backend.
* **Reason**: FastAPI provides native support for asynchronous workflows (crucial for long-running LLM streaming), integrated Pydantic schema validation (matches structured JSON output validation), and automatic OpenAPI documentation.
* **Alternatives**: Express (lacks native robust schema validation), Django (heavyweight, slower async concurrency).
* **Status**: Accepted.

### ADR-002: Zustand for Global Frontend State
* **Decision**: Use Zustand instead of Redux Toolkit or React Context for global state management.
* **Reason**: Zustand offers a minimalist, boilerplate-free hooks-based API, avoids unnecessary re-renders compared to global React Context, and provides simple persistent storage middleware with TypeScript compatibility.
* **Alternatives**: Redux Toolkit (high boilerplate overhead), React Context (re-render optimization challenges).
* **Status**: Accepted.

### ADR-003: Tailwind CSS & shadcn/ui for Design System
* **Decision**: Use Tailwind CSS and shadcn/ui instead of Styled Components or Sass.
* **Reason**: Tailwind offers fast CSS compilation, utility-first styling consistency, and easy implementation of dark mode. shadcn/ui provides fully accessible (Radix UI) unstyled primitives that we can style directly, avoiding vendor lock-in.
* **Alternatives**: Styled Components (requires runtime CSS serialization), Sass (lacks utility-first guardrails).
* **Status**: Accepted.

---

## 3. Product Backlog (Epics & Stories)

### Epic 1: Landing Page & Marketing Layer
* **Story 1: Global Navigation Header (Navbar)**
  - Fully responsive premium dark-themed navigation container.
  - Sticky glassmorphic backdrop filter, mobile hamburger trigger, logo, and active links.
* **Story 2: Hero Section**
  - High-impact visual landing block featuring value proposition and animated call-to-actions.
  - Custom visual preview card of the core dashboard interface.
* **Story 3: Interactive Demo Calculator**
  - Interactive ROI calculator component. Users enter employee counts and guess manual percentages to view an estimated savings projection.
* **Story 4: Testimonials & Social Proof**
  - Grid card list highlighting mock testimonials, brand icons, and client success ratios.
* **Story 5: Pricing Table**
  - Interactive pricing toggle card detailing Free, Pro, and Enterprise subscription features.
* **Story 6: FAQ Accordion**
  - Fully accessible collapsible details block answering standard onboarding queries.
* **Story 7: Global Footer**
  - Standard descriptive footer container containing social mappings, page links, and compliance links.

### Epic 2: Onboarding & Identity Configuration
* **Story 1: Account Registration Wizard**
  - Email/password user account creation form backed by client-side validation logic (Zod).
* **Story 2: Session Login Interface**
  - Login page incorporating loading spinner indicators, redirect hooks, and persistent JWT configurations.
* **Story 3: Forgot Password & Password Reset**
  - Password recovery system utilizing email templates and secure reset link validation.
* **Story 4: Dynamic Onboarding Wizard**
  - Multi-step onboarding selector capturing industry, company size, and pain points, which dynamically saves preferences to the user profile.
* **Story 5: Product Walkthrough Overlay**
  - Integrated product tour (Shepherd.js or customized layout overlay) highlighting dashboard key features.

### Epic 3: User Dashboard Workspace
* **Story 1: Metric KPI Panels Grid**
  - Grid displaying total completed audits, token consumption costs, and active savings metrics.
* **Story 2: Audits Management Table**
  - Sortable, paginated audit list component, complete with statuses, timestamps, and report access buttons.
* **Story 3: Credit Limits & Account Status Header**
  - Header panel alerting users of daily audit quotas and subscription plans.
* **Story 4: Search & Filters Toolbar**
  - Toolbar incorporating text search queries and industry drop-downs.
* **Story 5: Empty State Screen**
  - Skeletons and placeholder guides prompting users to start their first audit.

### Epic 4: Audit Generator
* **Story 1: Diagnostic Multi-step Intake Wizard**
  - Form validation segments collecting business operations details, target bottlenecks, and tools.
* **Story 2: File Ingestion Dropzone**
  - Dropzone for docx/pdf attachments with client validation checking file sizes and types.
* **Story 3: AI Processing Loading Screen**
  - Processing screen with custom progress bars and Server-Sent Events (SSE) streaming state indicators.

### Epic 5: Strategy Report Viewer
* **Story 1: Section Navigation Tabs**
  - Tabs toggle panel (Executive Summary, Savings Analytics, Implementation Roadmap, Priority Matrix).
* **Story 2: Priority Matrix Visualizer**
  - Interactive matrix plotting automation opportunities against difficulty and impact thresholds.
* **Story 3: Implementation Timeline Component**
  - Timeline component detailing execution phases (30, 90, 180, 360-day roadmaps).
* **Story 4: Custom Section Regeneration**
  - Button triggers enabling regeneration of single sections (e.g. 30-Day Plan) with modified prompt variables.
* **Story 5: HITL Verification Tag**
  - Badges displaying consultant approval states on reports.

### Epic 6: Subscription, Billing & Workspaces
* **Story 1: Stripe Subscription Checkout Integration**
  - Stripe integration mapping subscription options to plan upgrades.
* **Story 2: Workspace Management & Invite Systems**
  - User invitation forms mapping member permissions within shared workspaces.

---

## 4. UI Design Reference & Styling

### Layout Breakpoints & Viewport Grid Rules
- **Desktop (1280px+)**: Core layout structures configure fixed sidebars (`280px`) beside a flexible page container utilizing a `max-w-7xl` wrapper.
- **Tablet (768px - 1024px)**: Sidebar shrinks to a collapsed icons column (`80px`), layouts use double columns for cards.
- **Mobile (<640px)**: Sidebar collapses into a drawer trigger overlay. Inputs and grids stack vertically.

### Color Palette (Dark Theme Specs)
- **Background**: `#030712` (Slate-950)
- **Card Background**: `#0f172a` at `50%` opacity (Slate-900/50) with `backdrop-filter: blur(12px)`
- **Borders**: `rgba(30, 41, 59, 0.8)` (Slate-800)
- **Core Accent / Buttons**: `#6366f1` (Indigo-500)
- **Success / Complete State**: `#10b981` (Emerald-500)
- **Warning / Pending State**: `#f59e0b` (Amber-500)
- **Error / Failed State**: `#ef4444` (Red-500)
- **Primary Text**: `#f8fafc` (Slate-50)
- **Secondary Text**: `#94a3b8` (Slate-400)

### Spacing System (8px Grid)
- Layout elements utilize standard padding metrics (`space-y-4` = 16px, `p-6` = 24px, `gap-8` = 32px).
- Border radius values: Cards `rounded-2xl` (16px), UI input elements `rounded-lg` (8px).

### Typography Scale
- Headings: `Outfit`, sans-serif (Tracking tight, weight 700).
- Body Content: `Inter`, sans-serif (Leading relaxed, weight 400).
- Scale: `h1` = 36px, `h2` = 24px, `h3` = 18px, `body` = 16px, `caption` = 12px.

### Animation Directives (Framer Motion)
- **Card Hover**: `whileHover={{ scale: 1.015, translateY: -2 }}` with transition duration `0.2s` using `easeInOut`.
- **Page Transitions**: Simple fade-ins: `initial={{ opacity: 0 }}` -> `animate={{ opacity: 1 }}`.
- **List item loading**: Pulsing scale opacity variations for skeletons.

---

## 5. System & Deployment Architecture

### Complete System Architecture

```mermaid
graph TD
    subgraph Client Tier (Frontend)
        React[React 19 / Vite / TS]
        Router[React Router 7]
        State[Zustand State Store]
        UI[Tailwind CSS / Framer Motion / shadcn]
        PostHog[PostHog Analytics Client]
        React --> Router
        React --> State
        React --> UI
        React --> PostHog
    end

    subgraph API Tier (Backend Gateway)
        FastAPI[FastAPI Gateway / Python]
        Auth[JWT Auth Middleware]
        RateLimit[Dynamic Rate Limiter]
        Services[Service Layer]
        Repo[Repository Layer]
        
        FastAPI --> Auth
        FastAPI --> RateLimit
        FastAPI --> Services
        Services --> Repo
    end

    subgraph AI Pipeline (Cognitive Layer)
        AI_Manager[AI Provider Abstraction]
        OpenAI[OpenAI API GPT-4o]
        Gemini[Gemini API 1.5 Pro/Flash]
        Structured_JSON[Pydantic JSON Parser]
        
        Services --> AI_Manager
        AI_Manager --> OpenAI
        AI_Manager --> Gemini
        AI_Manager --> Structured_JSON
    end

    subgraph Data & Queue Tier
        Supabase[Supabase PostgreSQL]
        Alembic[Alembic Migration Engine]
        Redis[Redis Queue Server]
        Celery[Celery Async Workers]
        S3[Supabase Storage S3 Bucket]
        
        Repo --> Supabase
        Supabase --> Alembic
        Services --> Redis
        Redis --> Celery
        Celery --> S3
        Celery --> AI_Manager
    end

    Client Tier <-->|HTTPS / JSON / SSE| API Tier
```

### Database Entity-Relationship Diagram (ERD)

```mermaid
erDiagram
    users ||--o{ businesses : registers
    users ||--o{ subscriptions : owns
    users ||--o{ usage : incurs
    users ||--o{ payments : submits
    users ||--o{ data_access_logs : writes
    users ||--o{ api_keys : registers

    businesses ||--o{ audits : starts
    audits ||--o{ reports : generates
    audits ||--o{ chats : prompts
    audits ||--o{ files : contains

    feature_flags ||--o{ users : configures
    webhooks ||--o{ users : configures

    users {
        uuid id PK
        string email UK
        string hashed_password
        string full_name
        string role
        boolean is_active
        timestamp created_at
        timestamp updated_at
    }

    businesses {
        uuid id PK
        uuid user_id FK "ON DELETE CASCADE"
        string name
        string industry
        string business_type
        integer employee_count
        string revenue_range
        string country
        string website_url
        text description
        timestamp created_at
    }

    audits {
        uuid id PK
        uuid business_id FK "ON DELETE CASCADE"
        uuid user_id FK "ON DELETE CASCADE"
        string status
        timestamp created_at
        timestamp updated_at
    }

    reports {
        uuid id PK
        uuid audit_id FK "ON DELETE CASCADE"
        integer version
        float business_health_score
        float ai_readiness_score
        float automation_score
        float industry_benchmark
        jsonb executive_summary
        jsonb recommendations "Includes confidence percentage"
        jsonb roi
        jsonb roadmap
        boolean hitl_approved
        timestamp created_at
        timestamp updated_at
    }

    subscriptions {
        uuid id PK
        uuid user_id FK "ON DELETE CASCADE"
        string stripe_subscription_id UK
        string status
        string plan_tier
        timestamp current_period_end
        timestamp created_at
    }

    data_access_logs {
        uuid id PK
        uuid user_id FK "ON DELETE SET NULL"
        string action_type "read | write | delete"
        string resource_accessed
        string ip_address
        string user_agent
        timestamp created_at
    }

    feature_flags {
        string flag_key PK
        boolean is_enabled
        string description
        timestamp updated_at
    }

    webhooks {
        uuid id PK
        uuid user_id FK "ON DELETE CASCADE"
        string url
        string secret_token
        boolean is_active
        timestamp created_at
    }
```

---

## 6. Prompt Library (Development Reference Templates)

To prevent code degradation and avoid redundant context payloads during development, the codebase features a structured prompt library saved in `.agents/prompts/` containing development instructions for each distinct technology domain:

```text
.agents/prompts/
├── frontend.md             # UI implementation instructions (React 19, TS, Vite)
├── backend.md              # REST logic, Service/Repository layers, FastAPI
├── database.md             # DDL definitions, indexing plans, Alembic
├── testing.md              # Unit, integration, E2E specs (pytest, Playwright)
├── deployment.md           # CI/CD actions and container instructions
├── ui.md                   # Styling standards, CSS tokens, Framer Motion
├── security.md             # Mitigation codes, authorization logs, GDPR wipes
└── ai.md                   # Prompt pipeline, cost, Pydantic schemas
```

- **`frontend.md`**: Guide for building React components, managing global states with Zustand, implementing route guards, and tracking PostHog actions.
- **`backend.md`**: Standard template for creating FastAPI routes, utilizing dependency injection, and structuring business logic within the Service layer.
- **`database.md`**: Outlines SQL indexing rules, SQLAlchemy configurations, and table DDL schemas.
- **`testing.md`**: Defines guidelines for writing mock tests, configuring database test transactions, and implementing Playwright E2E tests.
- **`deployment.md`**: CI/CD deployment instructions and environment configuration guidelines.
- **`ui.md`**: Directives detailing Tailwind styling tokens, font declarations, and responsive design systems.
- **`security.md`**: Security standards (JWT configurations, sanitization scripts, GDPR user deletion, and access logging).
- **`ai.md`**: AI parsing schemas, retry configurations, prompt compile templates, and JSON validations.

---

## 7. Domain Model & State Machine

### Audit Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> Draft : User initializes form
    Draft --> Submitted : User clicks submit
    Submitted --> Validating : Payload verification & file scanning
    Validating --> AI_Running : Send payload to LLM worker queue
    AI_Running --> Generating_Charts : Parsed JSON validated
    Generating_Charts --> Generating_PDF : Chart SVGs rendered
    Generating_PDF --> Completed : Saved to DB & broadcasted
    Completed --> Archived : Manual request to lock audit
    Archived --> Deleted : User triggers hard delete request
    Deleted --> [*]
```

---

## 8. Threat Model & Security Design

### Assets, Attackers & Attack Surface
- **Assets**: User database credentials, raw customer files (PDF receipts, financial logs), generated proprietary prompt templates, database transaction logs, and API key authorization secrets.
- **Attackers**: Malicious third parties, automated vulnerability bots, prompt injection scripts, and abusive API callers attempting to bypass token restrictions.
- **Attack Surface**: Public API gateways, document upload endpoints, administrative dashboard panels, public report share links, and Webhook callback routes.

### Security Threat Matrix

| Target Attack vector | Threat Description | Severity | Mitigation Strategy |
| :--- | :--- | :--- | :--- |
| **Prompt Injection** | Malicious business description inputs override AI system prompts to print underlying prompt parameters. | High | Input validation, clear instruction framing, and strict structured JSON schema formatting (Pydantic validation). |
| **SQL Injection** | SQL code injection via query parameters on endpoints. | Critical | Enforce parameterized queries via SQLAlchemy ORM; disable raw SQL querying. |
| **JWT Access Theft** | Intercepted user authorization tokens leading to account hijacking. | High | Short token expiry (15 mins), secure HTTPOnly refresh cookies, and CSRF token verification. |
| **Cross-Site Scripting (XSS)** | Injection of scripts into report viewer text blocks. | Medium | Enforce React DOM automatic HTML escaping; run sanitization checks on output text. |
| **Rate-Limit Bypass** | Automated API flooding depletes prompt budgets. | High | Implement Redis-backed IP rate limiter coupled with token bucket logic at API gateway. |
| **API Abuse (Free Tier)** | Creating scripts to execute free tier audits repeatedly. | High | Strictly enforce DB constraint verification matching IP and domain limits (1 free audit per day). |

---

## 9. Configuration Specification

AuditIQ configuration parameters are managed using Pydantic Settings in the backend environment layout (`config.yaml` / `.env`):

```yaml
system:
  environment: "production"
  debug: false
  api_prefix: "/api/v1"

ai:
  default_provider: "openai"  # openai | gemini
  primary_model: "gpt-4o"
  fallback_model: "gemini-1.5-flash"
  timeout_seconds: 45
  max_retries: 3
  max_output_tokens: 4096
  temperature: 0.1
  top_p: 0.9

uploads:
  max_file_size_bytes: 20971520 # 20MB
  allowed_mime_types:
    - "application/pdf"
    - "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    - "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    - "image/png"
    - "image/jpeg"
    - "text/plain"

rate_limiting:
  free_tier_rpm: 5
  pro_tier_rpm: 30
  enterprise_tier_rpm: 100
```

---

## 10. Event-Driven Architecture

To keep features decoupled, key system transitions trigger asynchronous events processed by Redis and logged in observability dashboards:

* **`UserRegistered`**: Triggered when a new profile is successfully created. Event fires a welcome email workflow.
* **`AuditCreated`**: Triggered when an audit enters the `Submitted` state. Schedules Celery workers for OCR parsing.
* **`AuditCompleted`**: Triggered when the AI pipeline successfully outputs a validated JSON report. Sends confirmation notification to the user.
* **`ReportDownloaded`**: Triggered upon PDF compile completion. Increments download limits metrics tracking.
* **`SubscriptionActivated`**: Triggered upon receipt of Stripe checkout success webhooks. Updates database permissions parameters.
* **`ChatStarted`**: Tracks chatbot assistant usage counts.

---

## 11. Security, Privacy & Enterprise Compliance

To support enterprise usage and consulting audits, the following safeguards are implemented:

* **SOC 2 Readiness Controls**:
  - **In-Transit Security**: All external API calls and customer sessions enforce TLS 1.3 encryption.
  - **At-Rest Security**: Database records and S3 attachments are encrypted using AES-256.
  - **Data Access Auditing**: All access to client reports, database structures, or PDF downloads is logged in `data_access_logs` tracking User ID, Timestamp, IP Address, and HTTP User Agent.
* **GDPR & CCPA Compliance**:
  - **User Data Deletion Flow**: Triggering `DELETE /profile` performs an instant cascade delete across the database and wipes all uploaded files from private storage buckets.
* **Network Integrity**:
  - Cloudflare Web Application Firewall (WAF) checks for SQL Injection, Cross-Site Scripting (XSS), and Cross-Site Request Forgery (CSRF).

---

## 12. Ingestion & File Upload Validation Rules

- **Maximum Allowed File Size**: 20 Megabytes per document transaction.
- **Supported File Formats**: `pdf`, `docx`, `xlsx`, `png`, `jpeg`, `txt`.
- **Virus Filtering**: Integrated virus scan checking file bytes before writing to storage buckets.
- **OCR Text Compilation**: PDF plumbing and Tesseract fallback. Extracted contents are cleaned of blank spaces and injected directly into the Prompt Compiler context model.
- **Storage Strategy**:
  - PDF, DOCX, XLSX documents: Private Supabase Storage bucket with Row-Level Security (RLS) policies.
  - Brand assets, landing page graphics: Cloudinary CDN.

---

## 13. Logging, Analytics & Observability

### Logging Strategy
Logs are tagged dynamically across designated severity levels:
- **INFO**: Onboarding registrations, wizard completion steps, payment events.
- **WARN**: Rate limit thresholds approached, verification delays, minor format corrections.
- **ERROR**: Third-party API failures, queue overflows, database timeouts.
- **AUDIT**: Workspace additions, public share links generated.
- **SECURITY**: Token authentication failures, unauthorized file download attempts.
- **AI**: Prompt cost logs (tokens generated, pricing margins).

### Product Analytics & Observability
- **PostHog & Mixpanel Events Tracking**:
  - Tracks client behavior through the activation funnel: `landing_page_view` -> `onboarding_started` -> `auth_registration_completed` -> `first_audit_initialized` -> `pdf_download_triggered` -> `pro_upgrade_success`.
- **Sentry Integration**: Traces frontend client execution bugs and backend runtime errors.

---

## 14. Notifications & Email System

### Action Triggers & Delivery Actions
* **Audit Complete**: App notification + Email alert containing report summary.
* **Audit Failed**: App notification indicating file format issue or parsing warning + retry button.
* **Payment Success**: System toast message + PDF invoice receipt sent via email.
* **Email Verification / Password Reset**: Single-use token link sent via secure transaction email template.
* **Subscription Expiring**: Warning notification displayed 3 days prior to Stripe billing execution.

### HTML Email Templates List
1. **Welcome Onboarding Email**: Welcomes registered users and directs them to the Onboarding wizard.
2. **Audit Ready Alert**: Signals that the AI strategy report compilation is complete and provides an access link.
3. **Password Reset Instructions**: Single-use secure token link.
4. **Subscription / Billing Confirmation**: Invoice details and billing portal quick-links.

---

## 15. Testing & Verification Setup

### Testing Suites
- **Unit Tests (Backend)**: Verify formula logic, math modules, and token counters using `pytest`.
- **Integration Tests (API & DB)**: Simulate form completions, mock LLM responses, and check schema creations.
- **E2E Testing (Frontend client)**: Write Playwright scenarios simulating login, filling forms, observing progress screens, and verifying PDF downloads.

### Coding Quality & Formatting Tools
- **ESLint**: Standard formatting checks and code validation policies.
- **Prettier**: Styled syntax formatting.
- **Husky**: Automate pre-commit hooks to run linting and code validation.
- **Lint-Staged**: Verify changed files before commit execution.

---

## 16. Git Strategy & Branch Layout

- **`main`**: Target production deployment code.
- **`develop`**: Workspace target for active feature code integration.
- **`feature/*`**: Context branches for active features creation (e.g. `feature/audit-wizard`).
- **`bugfix/*`**: Context branches for resolving production errors (e.g. `bugfix/pdf-pagebreaks`).
- **Commit Formatting rules**: Standardize commit logs using the **Conventional Commits** standard:
  - `feat:` (feature implementations)
  - `fix:` (error corrections)
  - `refactor:` (code rewrites without action adjustments)
  - `docs:` (documentation modifications)

---

## 17. Non-Functional Performance & Compatibility Targets

- **Dashboard Load Time**: Under 2.0 seconds on standard broadband connections.
- **Audit Processing Initialization**: Under 3.0 seconds.
- **API Router Response Latency**: Under 500ms for non-AI queries.
- **Accessibility Compliance**: WCAG 2.1 Level AA conformance standard.
- **SEO Metric**: Lighthouse SEO score >= 90+.
- **System Availability (Uptime)**: 99.9% uptime target.
- **Security Standard**: Conforms to OWASP Top 10 guidelines.
- **Browser Compatibility**: Fully supports Chrome, Firefox, Safari, and Edge.

---

## 18. Future Platform Roadmap

- **v1.0**: Main Audit core wizard, onboarding tours, marketing pages, PDF report outputs, and dashboard workspace (MVP).
- **v2.0**: HITL review features, comparative audits dashboard, Stripe integration, and section-level report regeneration.
- **v3.0**: Shared team spaces, workspace access structures, and co-branding configuration panels.
- **v4.0**: Custom AI integration webhooks (notifying external platforms like Jira, Slack, Salesforce).
- **v5.0**: Analytical comparisons, aggregate benchmarks, and historical telemetry charts.
- **v6.0**: Automated Voice AI operational intake agents.
- **v7.0**: Multi-agent operational workflows executing roadmap automation tasks autonomously.

---

## 19. Definition of Done (DoD)

A feature is considered **complete** only if it satisfies the following checklist:

```markdown
- [ ] Code compiles without warnings.
- [ ] TypeScript compiles with zero errors under strict mode parameters.
- [ ] ESLint checks pass with no style warnings.
- [ ] Unit and integration test suites pass successfully.
- [ ] Layout is fully responsive across desktop, tablet, and mobile breakpoints.
- [ ] Accessibility check reports zero errors (WCAG AA compliant, score >= 95).
- [ ] Lighthouse metrics meet target performance constraints (performance/SEO score >= 95).
- [ ] Security audit verified (secrets scrubbed, parameter inputs validated, SQL/XSS safeguards active).
- [ ] All API endpoint contracts match documentation blueprints exactly.
- [ ] Error states (Loading, Empty, Error, Retry, Offline) are implemented.
- [ ] No placeholder functions, mock paths, or mock values remain.
- [ ] No TODO comments are present in code blocks.
- [ ] Code is fully documented and marked ready for production delivery.
```

---

## 20. Development Rules

=========================================================
### DEVELOPMENT RULES
=========================================================

Before writing any code:

1. Analyze the requirements.
2. Identify edge cases.
3. Design the architecture.
4. Explain your reasoning.
5. Produce a detailed implementation plan.

While coding:

• Never skip implementation.
• Never use placeholder code.
• Never leave TODOs.
• Never assume requirements.
• Build reusable components.
• Follow SOLID principles.
• Follow DRY principles.
• Use TypeScript strict mode.
• Keep components under 250 lines when possible.
• Extract reusable logic into hooks.
• Extract business logic into services.
• Use proper error boundaries.
• Validate all user inputs.
• Optimize performance before adding features.

After each completed feature:

1. Perform a self-review.
2. Refactor if necessary.
3. Explain improvements.
4. Check for security vulnerabilities.
5. Verify responsiveness.
6. Verify accessibility.
7. Verify TypeScript types.
8. Verify API contracts.
9. Verify folder structure.
10. Confirm production readiness.

Never move to the next feature until the current feature meets production-quality standards.
