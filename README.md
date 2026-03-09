# VidyaAI Backend — Clinical Documentation Platform

> AI-assisted clinical documentation and workflow system that automates SOAP notes, ICD/CPT coding, discharge summaries, and prior authorization letters for healthcare providers.

---

## Table of Contents

1. [Overview](#overview)
2. [Architecture](#architecture)
3. [Project Structure](#project-structure)
4. [Tech Stack](#tech-stack)
5. [Getting Started](#getting-started)
6. [Environment Variables](#environment-variables)
7. [API Reference](#api-reference)
   - [Auth](#auth)
   - [Doctor — Dashboard](#doctor--dashboard)
   - [Doctor — Notes (SOAP)](#doctor--notes-soap)
   - [Doctor — Coding (ICD/CPT)](#doctor--coding-icdcpt)
   - [Doctor — Discharge Summary](#doctor--discharge-summary)
   - [Doctor — Prior Authorization](#doctor--prior-authorization)
   - [Admin — Users](#admin--users)
   - [Admin — Audit Logs](#admin--audit-logs)
   - [Admin — Analytics](#admin--analytics)
   - [Admin — System Config](#admin--system-config)
8. [Security Model](#security-model)
9. [Async Workflow Engine](#async-workflow-engine)
10. [AI Services](#ai-services)
11. [Database Schema](#database-schema)
12. [Error Codes Reference](#error-codes-reference)
13. [Testing](#testing)
14. [Deployment Notes](#deployment-notes)

---

## Overview

VidyaAI Backend is a Node.js/Express REST API that powers an AI-assisted clinical documentation platform. It reduces the time doctors spend on paperwork (historically 30–50% of their day) by automating:

- **SOAP clinical notes** — via speech-to-text (AWS Transcribe Medical) and AI summarization (AWS Bedrock / Claude)
- **ICD-10 / CPT coding** — AI suggestions with RAG-augmented medical code retrieval (OpenSearch)
- **Discharge summaries** — AI-generated, doctor-reviewed, exported as PDFs
- **Prior authorization letters** — AI-justified, payer-policy-aware, PDF ready for insurance submission

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                        Frontend                         │
│              Doctor Portal │ Admin Portal               │
└───────────────────┬────────────────────────────────────┘
                    │ HTTPS
┌───────────────────▼────────────────────────────────────┐
│                   Express API (this repo)               │
│  ┌──────────────┐  ┌──────────────┐                    │
│  │  Doctor APIs │  │  Admin APIs  │                    │
│  └──────┬───────┘  └──────┬───────┘                    │
│         │                 │                             │
│  ┌──────▼─────────────────▼───────┐                    │
│  │         Shared Services        │                    │
│  │  Auth · AI · RAG · Document    │                    │
│  │  FHIR · Audit · Notification   │                    │
│  └──────┬─────────────────┬───────┘                    │
└─────────│─────────────────│──────────────────────────┘
          │                 │
┌─────────▼────┐  ┌─────────▼──────────────────────────┐
│   PostgreSQL │  │         AWS Services                │
│   (Aurora)   │  │  Bedrock · Transcribe Medical       │
│              │  │  S3 · OpenSearch                    │
└──────────────┘  └─────────────────────────────────────┘
```

### Request → Response Flow (SOAP Note Example)

```
Doctor uploads audio
        ↓
POST /doctor/notes  (returns 202 + job_id immediately)
        ↓
S3: audio stored
        ↓
AWS Transcribe Medical: audio → transcript
        ↓
RAG: OpenSearch retrieves relevant ICD context
        ↓
Bedrock (Claude): transcript + context → SOAP JSON
        ↓
Database: note.status = 'review'
        ↓
Doctor polls GET /doctor/notes/:id
        ↓
Doctor reviews + approves
        ↓
PATCH /doctor/notes/:id/approve
```

---

## Project Structure

```
VidyaAI-backend/
├── src/
│   ├── index.js                    # Server bootstrap
│   ├── app.js                      # Express setup, routes, middleware
│   │
│   ├── doctor/                     # Doctor domain
│   │   ├── dashboard/routes.js     # GET /doctor/dashboard/overview
│   │   ├── notes/routes.js         # SOAP note creation & approval
│   │   ├── coding/routes.js        # ICD/CPT suggestions & submission
│   │   ├── discharge/routes.js     # Discharge summary generation
│   │   └── prior_auth/routes.js    # Prior authorization workflow
│   │
│   ├── admin/                      # Admin domain
│   │   ├── users/routes.js         # User management (CRUD)
│   │   ├── audit/routes.js         # Audit log viewer
│   │   ├── analytics/routes.js     # Platform analytics
│   │   └── config/routes.js        # System config management
│   │
│   ├── shared/                     # Cross-cutting services
│   │   ├── auth/routes.js          # Login, refresh, /me
│   │   ├── ai/
│   │   │   ├── aiService.js        # Bedrock / Claude invocation
│   │   │   └── transcribeService.js # AWS Transcribe Medical
│   │   ├── rag/ragService.js       # OpenSearch retrieval
│   │   ├── document/documentService.js # PDFKit + S3 upload
│   │   └── audit_core/auditService.js  # Audit log writer
│   │
│   ├── middleware/
│   │   ├── auth.js                 # JWT verify, role guard, tenant scope
│   │   ├── errorHandler.js         # Centralized error responses
│   │   ├── requestId.js            # UUID per request for tracing
│   │   └── validate.js             # Joi schema validation
│   │
│   ├── models/index.js             # All Sequelize models + associations
│   ├── db/connection.js            # PostgreSQL / Aurora connection
│   └── utils/
│       ├── AppError.js             # Typed error class
│       ├── logger.js               # Winston logger
│       └── dateHelpers.js          # startOfDay / endOfDay helpers
│
├── tests/
│   ├── auth.test.js
│   └── notes.test.js
│
├── .env.example
├── package.json
└── README.md
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Runtime | Node.js 20+ |
| Framework | Express 4 |
| Database | PostgreSQL (AWS Aurora) via Sequelize ORM |
| AI Model | AWS Bedrock — Claude 3 Sonnet |
| Speech-to-Text | AWS Transcribe Medical |
| Vector Search (RAG) | AWS OpenSearch |
| Object Storage | AWS S3 |
| PDF Generation | PDFKit |
| Auth | JWT (RS256 in production, HS256 in dev) |
| Validation | Joi |
| Logging | Winston |
| Testing | Jest + Supertest |

---

## Getting Started

### Prerequisites

- Node.js 20+
- PostgreSQL 15+
- AWS account with Bedrock, Transcribe Medical, S3, OpenSearch access

### 1. Clone and install

```bash
git clone https://github.com/your-org/VidyaAI-backend
cd VidyaAI-backend
npm install
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env with your values
```

### 3. Set up database

```bash
# Create database
createdb VidyaAI_db

# Tables are auto-synced in development via Sequelize
# In production, use proper migrations
```

### 4. Run

```bash
# Development (with auto-reload)
npm run dev

# Production
npm start
```

Server starts on `http://localhost:3000` by default.

---

## Environment Variables

| Variable | Description | Required |
|---|---|---|
| `PORT` | Server port (default: 3000) | No |
| `JWT_SECRET` | Secret for signing JWTs (min 32 chars) | **Yes** |
| `JWT_EXPIRES_IN` | Token TTL (e.g. `8h`) | No |
| `DB_HOST` | PostgreSQL host | **Yes** |
| `DB_NAME` | Database name | **Yes** |
| `DB_USER` | Database user | **Yes** |
| `DB_PASSWORD` | Database password | **Yes** |
| `AWS_REGION` | AWS region | **Yes** |
| `AWS_ACCESS_KEY_ID` | AWS access key | **Yes** |
| `AWS_SECRET_ACCESS_KEY` | AWS secret key | **Yes** |
| `S3_BUCKET_AUDIO` | Bucket for audio uploads | **Yes** |
| `S3_BUCKET_DOCUMENTS` | Bucket for generated PDFs | **Yes** |
| `BEDROCK_MODEL_ID` | Claude model ID on Bedrock | **Yes** |
| `OPENSEARCH_ENDPOINT` | OpenSearch cluster endpoint | **Yes** |
| `OPENSEARCH_INDEX_ICD` | ICD-10 codes index name | No |
| `OPENSEARCH_INDEX_CPT` | CPT codes index name | No |
| `OPENSEARCH_INDEX_POLICIES` | Payer policies index name | No |

Full list: see `.env.example`.

---

## API Reference

### Auth

All protected routes require: `Authorization: Bearer <token>`

#### `POST /auth/login`

```json
// Request
{
  "email": "doctor@clinic.com",
  "password": "securepassword"
}

// Response 200
{
  "token": "eyJhbGc...",
  "refresh_token": "eyJhbGc...",
  "user": {
    "id": "uuid",
    "email": "doctor@clinic.com",
    "first_name": "Jane",
    "last_name": "Smith",
    "role": "doctor",
    "specialty": "Internal Medicine"
  }
}
```

#### `POST /auth/refresh`

```json
// Request
{ "refresh_token": "eyJhbGc..." }

// Response 200
{ "token": "eyJhbGc..." }
```

#### `GET /auth/me`

Returns the authenticated user's profile.

---

### Doctor — Dashboard

#### `GET /doctor/dashboard/overview`

**Roles:** `doctor`

```json
// Response 200
{
  "pending_soap_notes": 3,
  "coding_review_required": 2,
  "discharge_summaries_pending": 1,
  "prior_auth_requests_pending": 4,
  "today_encounters": 8,
  "active_patients": 22,
  "generated_at": "2025-07-04T10:00:00.000Z"
}
```

---

### Doctor — Notes (SOAP)

#### `POST /doctor/notes`

Accepts `multipart/form-data` (for audio) or JSON (for text).

| Field | Type | Required | Description |
|---|---|---|---|
| `encounter_id` | UUID | Yes | The encounter this note belongs to |
| `input_type` | `audio` \| `text` | Yes | Input modality |
| `audio` | File | If audio | MP3/WAV/MP4/WEBM, max 50MB |
| `text_content` | String | If text | Raw dictation text |

```json
// Response 202
{
  "id": "note-uuid",
  "status": "pending",
  "job_id": "job-uuid",
  "poll_url": "/doctor/notes/note-uuid",
  "message": "Note processing initiated"
}
```

#### `GET /doctor/notes/:id`

Returns full note including SOAP fields and current status.

**Statuses:** `pending` → `transcribing` → `generating` → `review` → `approved` | `failed`

#### `GET /doctor/notes/:id/soap`

Returns only the SOAP structure. Returns status message if still generating.

```json
// Response 200 (when ready)
{
  "id": "note-uuid",
  "status": "review",
  "soap_subjective": "Patient is a 55-year-old male presenting with...",
  "soap_objective": "Vitals: BP 145/92, HR 78...",
  "soap_assessment": "1. Hypertension, uncontrolled...",
  "soap_plan": "1. Increase lisinopril to 20mg daily..."
}
```

#### `PATCH /doctor/notes/:id/approve`

Doctor can optionally override SOAP fields before approving.

```json
// Request (all fields optional — only include what you're changing)
{
  "soap_assessment": "Updated assessment after review",
  "soap_plan": "Revised plan with specialist referral"
}

// Response 200
{
  "id": "note-uuid",
  "status": "approved",
  "approved_at": "2025-07-04T10:25:00.000Z"
}
```

#### `GET /doctor/notes`

Paginated list of notes for the authenticated doctor.

Query params: `status`, `page`, `limit`

---

### Doctor — Coding (ICD/CPT)

#### `GET /doctor/coding/:encounter_id`

If no coding record exists yet, triggers AI suggestion from the approved SOAP note. Returns immediately if already generated.

```json
// Response 200
{
  "id": "coding-uuid",
  "status": "suggested",
  "icd_codes": [
    { "code": "I10", "description": "Essential hypertension", "confidence": 0.97, "rationale": "Primary diagnosis per assessment" }
  ],
  "cpt_codes": [
    { "code": "99214", "description": "Office visit, moderate complexity", "confidence": 0.91, "rationale": "Level of MDM matches moderate complexity" }
  ]
}
```

#### `POST /doctor/coding/:encounter_id/submit`

Doctor submits final accepted codes (may modify AI suggestions).

```json
// Request
{
  "icd_codes": [
    { "code": "I10", "description": "Essential hypertension", "confidence": 0.97 }
  ],
  "cpt_codes": [
    { "code": "99214", "description": "Office visit, moderate complexity", "confidence": 0.91 }
  ]
}

// Response 200
{
  "id": "coding-uuid",
  "status": "submitted",
  "submitted_at": "2025-07-04T10:30:00.000Z"
}
```

---

### Doctor — Discharge Summary

#### `POST /doctor/discharge/generate`

```json
// Request
{ "encounter_id": "encounter-uuid" }

// Response 202
{
  "id": "discharge-uuid",
  "status": "generating",
  "poll_url": "/doctor/discharge/discharge-uuid"
}
```

#### `GET /doctor/discharge/:id`

Polls discharge status. Includes `download_url` (presigned S3 URL) once finalized.

#### `POST /doctor/discharge/:id/finalize`

Generates PDF and locks the discharge summary. Returns presigned download URL.

```json
// Response 200
{
  "id": "discharge-uuid",
  "status": "finalized",
  "download_url": "https://s3.amazonaws.com/...",
  "finalized_at": "2025-07-04T11:00:00.000Z"
}
```

---

### Doctor — Prior Authorization

#### `POST /doctor/prior-auth/initiate`

```json
// Request
{
  "encounter_id": "encounter-uuid",
  "procedure_code": "70553",
  "procedure_description": "MRI Brain with and without contrast",
  "payer_name": "Aetna"
}

// Response 201
{
  "id": "prior-auth-uuid",
  "status": "generating",
  "poll_url": "/doctor/prior-auth/prior-auth-uuid"
}
```

#### `GET /doctor/prior-auth/:id`

Returns status and fields. Includes `download_url` once letter is generated.

#### `GET /doctor/prior-auth/:id/letter`

Returns a presigned S3 URL for the PDF letter.

```json
// Response 200
{
  "download_url": "https://s3.amazonaws.com/...",
  "expires_in": 3600
}
```

#### `POST /doctor/prior-auth/:id/finalize`

Generates PDF letter and finalizes the record.

---

### Admin — Users

**All admin routes require role:** `admin`

#### `POST /admin/users`

```json
// Request
{
  "email": "newdoctor@clinic.com",
  "password": "SecurePass123!",
  "first_name": "Robert",
  "last_name": "Johnson",
  "role": "doctor",
  "specialty": "Cardiology",
  "npi_number": "1234567890"
}

// Response 201
{
  "id": "user-uuid",
  "email": "newdoctor@clinic.com",
  "role": "doctor",
  "is_active": true
}
```

#### `GET /admin/users`

Paginated. Query params: `role`, `is_active`, `page`, `limit`

#### `PATCH /admin/users/:id`

Update any user field including `is_active` and `password`.

#### `DELETE /admin/users/:id`

Soft-delete (sets `is_active = false`).

---

### Admin — Audit Logs

#### `GET /admin/audit/logs`

Query params: `actor_id`, `action`, `resource_type`, `from`, `to`, `page`, `limit`

```json
// Response 200
{
  "total": 1042,
  "page": 1,
  "limit": 50,
  "data": [
    {
      "id": "log-uuid",
      "actor_id": "doctor-uuid",
      "actor_role": "doctor",
      "action": "NOTE_APPROVED",
      "resource_type": "note",
      "resource_id": "note-uuid",
      "ip_address": "10.0.0.5",
      "request_id": "req-uuid",
      "occurred_at": "2025-07-04T10:25:00.000Z"
    }
  ]
}
```

---

### Admin — Analytics

#### `GET /admin/analytics/overview`

Query params: `from`, `to` (ISO dates, default last 30 days)

```json
// Response 200
{
  "period": { "from": "2025-06-04T00:00:00.000Z", "to": "2025-07-04T00:00:00.000Z" },
  "notes": { "total": 542, "approved": 510, "failed": 8, "approval_rate_pct": 94.1 },
  "coding": { "total": 498, "submitted": 471, "accuracy_pct": 94.6 },
  "discharge": { "total": 203, "finalized": 198 },
  "prior_auth": { "total": 87 },
  "platform": { "active_doctors": 12, "total_encounters": 621 }
}
```

---

### Admin — System Config

#### `GET /admin/config`

Returns all config keys for the tenant as a flat key-value map.

#### `PATCH /admin/config`

Upserts a single config key.

```json
// Request
{
  "key": "ai.model_version",
  "value": "anthropic.claude-3-sonnet-20240229-v1:0",
  "description": "Active Bedrock model for SOAP generation"
}

// Response 200
{ "key": "ai.model_version", "value": "...", "updated": true }
```

---

## Security Model

### JWT Payload

Every token contains:

```json
{
  "sub": "doctor-uuid",
  "tenant_id": "clinic-uuid",
  "role": "doctor",
  "email": "doctor@clinic.com",
  "iat": 1720094400,
  "exp": 1720123200
}
```

### Multi-tenant Isolation

Every database query is scoped with **both** `doctor_id` (or `actor_id`) **and** `tenant_id`:

```javascript
// Doctor reads are always scoped like:
Note.findOne({ where: { id, tenant_id: jwt.tenant_id, doctor_id: jwt.sub } })
```

This means:
- A doctor cannot access another doctor's records, even within the same clinic
- A tenant (clinic) cannot access another tenant's records under any circumstances
- A 404 is returned whether the record doesn't exist **or** belongs to another user/tenant (to prevent enumeration)

### Role Matrix

| Endpoint Group | `doctor` | `admin` | `nurse` | `biller` |
|---|---|---|---|---|
| `/doctor/*` | ✓ | ✗ | ✗ | ✗ |
| `/admin/*` | ✗ | ✓ | ✗ | ✗ |
| `/auth/*` | ✓ | ✓ | ✓ | ✓ |

---

## Async Workflow Engine

Operations that involve AI or PDF generation are asynchronous. The client receives `202 Accepted` immediately with a `job_id` and `poll_url`.

```
POST /doctor/notes           → 202 { job_id, poll_url }
      ↓ (background)
   Transcription
      ↓
   SOAP Generation
      ↓
   note.status = 'review'

GET /doctor/notes/:id        → { status: 'review', soap_... }
```

In production, replace the in-process async handlers with:
- **AWS Step Functions** for orchestrating multi-step AI workflows
- **SQS** for queue-based job dispatch
- **Webhooks** or **Server-Sent Events** to push completion notifications to the client

---

## AI Services

### SOAP Generation (`aiService.generateSOAP`)

Input: transcript + patient context + RAG ICD context
Output: `{ subjective, objective, assessment, plan }`

### Coding Suggestions (`aiService.generateCodingSuggestions`)

Input: approved SOAP note + RAG ICD/CPT context
Output: `{ icd_codes: [...], cpt_codes: [...] }` with confidence scores and rationale

### Discharge Summary (`aiService.generateDischargeSummary`)

Input: encounter + note + coding
Output: `{ diagnosis_summary, medications, follow_up_plan, discharge_instructions }`

### Prior Auth Letter (`aiService.generatePriorAuthJustification`)

Input: procedure info + encounter + note + payer policy (RAG)
Output: `{ medical_justification, supporting_diagnoses, clinical_urgency }`

### RAG Service

OpenSearch retrieves relevant context before every AI call:
- **ICD context**: Top-K ICD-10 codes matching clinical assessment text
- **CPT context**: Top-K CPT codes matching plan text
- **Payer policy**: Specific payer's prior auth requirements for the procedure

---

## Database Schema

### Core Tables

| Table | Key Fields |
|---|---|
| `users` | `id`, `tenant_id`, `email`, `role`, `npi_number`, `is_active` |
| `patients` | `id`, `tenant_id`, `mrn`, `dob`, `fhir_patient_id` |
| `encounters` | `id`, `tenant_id`, `patient_id`, `doctor_id`, `status`, `encounter_type` |
| `notes` | `id`, `tenant_id`, `encounter_id`, `doctor_id`, `soap_*`, `status`, `audio_s3_key` |
| `coding` | `id`, `tenant_id`, `encounter_id`, `icd_codes` (JSONB), `cpt_codes` (JSONB), `status` |
| `discharge_summaries` | `id`, `tenant_id`, `encounter_id`, `medications` (JSONB), `pdf_s3_key`, `status` |
| `prior_authorizations` | `id`, `tenant_id`, `encounter_id`, `procedure_code`, `medical_justification`, `pdf_s3_key` |
| `documents` | `id`, `tenant_id`, `s3_key`, `document_type`, `reference_id` |
| `job_tracker` | `id`, `tenant_id`, `job_type`, `reference_id`, `status`, `result` |
| `audit_logs` | `id`, `tenant_id`, `actor_id`, `action`, `resource_type`, `resource_id`, `ip_address` |
| `system_config` | `id`, `tenant_id`, `key`, `value` (JSONB) |

### Entity Relationships

```
User ──< Encounter
Patient ──< Encounter
Encounter ──1 Note
Note ──1 Coding
Encounter ──1 Discharge
Encounter ──< PriorAuth
```

---

## Error Codes Reference

| HTTP | Code | Module | Meaning |
|---|---|---|---|
| 401 | `TOKEN_EXPIRED` | auth | Missing, invalid, or expired JWT |
| 403 | `ROLE_FORBIDDEN` | auth | Role not allowed to access this route |
| 403 | `TENANT_MISMATCH` | auth | Cross-tenant access attempt |
| 404 | `NOTES_NOT_FOUND` | notes | Note not found or belongs to another doctor/tenant |
| 409 | `CONFLICT` | any | Resource already in terminal state |
| 422 | `ENCOUNTER_INCOMPLETE` | discharge | No approved note exists for encounter |
| 422 | `CODING_NOT_READY` | coding | Note not yet approved; coding can't run |
| 422 | `VALIDATION_ERROR` | any | Request payload fails schema validation |
| 500 | `SOAP_GENERATION_FAILED` | notes | Bedrock returned invalid or no SOAP |
| 500 | `TRANSCRIPTION_FAILED` | notes | AWS Transcribe job failed |
| 500 | `PDF_GENERATION_FAILED` | discharge/prior-auth | PDF creation or S3 upload failed |
| 500 | `JUSTIFICATION_TIMEOUT` | prior-auth | AI justification generation failed |
| 503 | `SERVICE_UNAVAILABLE` | any | Downstream AWS service unreachable |

All errors use the standard envelope:

```json
{
  "error": {
    "code": "NOTES_NOT_FOUND",
    "message": "Note not found or access denied",
    "status": 404,
    "request_id": "req-uuid-v4",
    "timestamp": "2025-07-04T10:25:00.000Z"
  }
}
```

---

## Testing

```bash
# Run all tests
npm test

# Run with coverage report
npm test -- --coverage

# Run a specific test file
npm test -- tests/auth.test.js
```

Tests use Jest + Supertest. All AWS services and the database are mocked in tests via `jest.mock`.

---

## Deployment Notes

### Production Checklist

- [ ] Use `DB_SSL=true` for Aurora connections
- [ ] Store `JWT_SECRET` in AWS Secrets Manager, not `.env`
- [ ] Replace in-process async handlers with Step Functions + SQS
- [ ] Enable AWS CloudTrail for infrastructure-level audit
- [ ] Run database schema migrations with a tool like `umzug` instead of `sequelize.sync`
- [ ] Enable HIPAA-compliant logging (PHI must not appear in logs)
- [ ] Use VPC endpoints so Bedrock/OpenSearch traffic never leaves AWS
- [ ] Set `ALLOWED_ORIGINS` in `.env` to your frontend domain only
- [ ] Enable S3 server-side encryption and object versioning on both buckets
- [ ] Implement token rotation for refresh tokens

### Scaling

- The Express app is stateless — deploy behind an ALB with multiple ECS tasks or Lambda
- Use Aurora Serverless v2 for auto-scaling the database
- OpenSearch for RAG can be scaled via shard configuration

---

*VidyaAI Backend — Built to reduce physician burnout through thoughtful AI automation.*
