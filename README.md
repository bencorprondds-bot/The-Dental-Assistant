# The Dental Assistant

AI-powered, HIPAA-compliant dental practice management platform. Handles everything from phone calls and scheduling to insurance verification, patient onboarding, records centralization, education, marketing, and outcome optimization — custom-trained for each individual dental office.

## Platform Modules

| Module | Description | Status |
|--------|-------------|--------|
| **AI Phone System** | Handles 80-90% of inbound calls autonomously via Twilio + Claude | Foundation |
| **Call Handoff** | Warm-transfers to staff with full context (conversation summary, suggested action) | Foundation |
| **Scheduling** | Procedure-aware booking, smart reminders, waitlist auto-fill, no-show prediction | Foundation |
| **Insurance Verification** | Hybrid EDI 270/271 + portal scraping, automated batch verification | Core complete |
| **Patient Onboarding** | Digital intake forms, insurance card OCR, AI medical history follow-ups | Foundation |
| **Records Centralization** | FHIR integration, PDF parsing, unified patient timeline from all sources | Foundation |
| **Patient Education** | AI-generated personalized content by literacy level and language | Foundation |
| **Outcome Optimization** | Treatment tracking, satisfaction surveys, predictive analytics | Foundation |
| **Website Builder** | AI-generated dental office website from practice profile | Foundation |
| **Marketing & SEO** | Review management, recall campaigns, local SEO, social content | Foundation |
| **Benchmarking** | Automated metrics, real-time dashboards, threshold alerting, A/B testing | Foundation |
| **Per-Office Customization** | RAG knowledge base, personality matching, continuous learning | Foundation |

## Technology Stack

- **Backend**: Python 3.11+ / FastAPI
- **AI**: Anthropic Claude (clinical reasoning, content generation, phone conversations)
- **Telephony**: Twilio (voice, SMS, STT/TTS)
- **Database**: PostgreSQL (production) / SQLite (dev) with SQLAlchemy ORM
- **Vector Store**: pgvector for per-office RAG knowledge bases
- **Task Queue**: Celery + Redis
- **Security**: AES-256-GCM encryption, HIPAA audit logging, JWT authentication

## Project Structure

```
src/
├── api/                          # FastAPI web application
│   ├── app.py                    # Application factory with HIPAA middleware
│   ├── routes/                   # API endpoints
│   │   ├── health.py             # Health check and readiness
│   │   ├── auth.py               # JWT authentication
│   │   ├── patients.py           # Patient CRUD (encrypted PHI)
│   │   ├── verifications.py      # Insurance verification
│   │   ├── appointments.py       # Scheduling
│   │   └── phone.py              # Twilio webhooks and call management
│   └── middleware/
│       └── hipaa_audit.py        # Request-level PHI access logging
├── config/                       # Settings and constants
├── core/                         # Encryption, audit logging, security
├── database/
│   ├── models.py                 # Core models (patients, insurance, verification)
│   ├── platform_models.py        # Expanded models (phones, scheduling, all modules)
│   ├── repositories.py           # Data access layer
│   └── connection.py             # Async database connection
├── services/
│   ├── phone/                    # AI phone system
│   │   ├── call_handler.py       # Call lifecycle orchestration
│   │   ├── voice_pipeline.py     # STT → Claude → TTS pipeline
│   │   ├── intent_classifier.py  # Caller intent classification
│   │   ├── conversation_manager.py  # Multi-turn state tracking
│   │   └── handoff_manager.py    # Staff handoff with context transfer
│   ├── scheduling/               # Appointment management
│   │   ├── scheduler.py          # Booking engine with procedure awareness
│   │   └── reminders.py          # Multi-channel reminder system
│   ├── onboarding/               # Patient intake
│   │   └── intake_forms.py       # Digital forms with AI follow-ups
│   ├── records/                  # Records centralization
│   │   └── acquisition.py        # FHIR/email/fax record gathering
│   ├── education/                # Patient education
│   │   └── content_engine.py     # AI content by literacy level
│   ├── marketing/                # Marketing & SEO
│   │   ├── review_manager.py     # AI review responses
│   │   └── campaign_manager.py   # Recall and reactivation campaigns
│   ├── outcomes/                 # Outcome tracking
│   │   └── tracker.py            # Treatment outcome analytics
│   ├── website/                  # Website builder
│   │   └── builder.py            # AI website generation
│   ├── benchmarks/               # Quality assurance
│   │   ├── metrics_collector.py  # Event-driven metrics
│   │   └── alerting.py           # Threshold-based alerts
│   ├── customization/            # Per-office training
│   │   ├── rag_manager.py        # Knowledge base management
│   │   └── office_profile.py     # Office personality configuration
│   ├── edi/                      # EDI 270/271 integration
│   ├── scraping/                 # Portal automation
│   └── pms/                      # Practice management system integration
├── models/                       # Pydantic data models
└── utils/                        # Parsing and validation
docs/
├── CONCEPT.md                    # 10-module system architecture
├── ARCHITECTURE.md               # Technical architecture
├── CLINICAL_WORKFLOWS.md         # Clinical decision trees
├── COMPLIANCE.md                 # HIPAA, FDA, state regulations
├── PITCH_STRATEGY.md             # Lab partnership strategy
└── IMPLEMENTATION_PLAN.md        # 20-step implementation plan
```

## Quick Start

```bash
# Clone and setup
git clone <repo-url>
cd The-Dental-Assistant
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# Configure
cp .env.example .env
# Edit .env with your API keys (Anthropic, Twilio)

# Run
python -m src.main
# API available at http://localhost:8000
# Docs at http://localhost:8000/docs (debug mode only)
```

## Key Configuration

| Setting | Description | Required |
|---------|-------------|----------|
| `ANTHROPIC_API_KEY` | Claude API key for AI features | Yes |
| `TWILIO_ACCOUNT_SID` | Twilio account for phone system | For phone |
| `TWILIO_AUTH_TOKEN` | Twilio auth token | For phone |
| `TWILIO_PHONE_NUMBER` | Office phone number on Twilio | For phone |
| `DATABASE_URL` | Database connection string | Yes |
| `SECRET_KEY` | JWT signing key | Yes |
| `REDIS_URL` | Redis for caching and task queue | For production |

## Security & Compliance

- **HIPAA**: AES-256-GCM field-level encryption, audit logging on all PHI access, session management
- **Texas HB 300**: Stricter state requirements met
- **TCPA**: Consent management for automated calls and texts
- **FDA**: Clinical decision support design compliant with 21st Century Cures Act

See `docs/COMPLIANCE.md` for the full compliance framework.

## License

Proprietary - All rights reserved.
