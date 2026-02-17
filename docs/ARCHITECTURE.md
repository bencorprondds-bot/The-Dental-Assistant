# Technical Architecture

## 1. System Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                        PATIENT TOUCHPOINTS                         │
│  Phone (SIP/VoIP)  │  SMS  │  Email  │  Web Chat  │  Patient App  │
└────────┬──────────────┬────────┬─────────┬────────────┬────────────┘
         │              │        │         │            │
         ▼              ▼        ▼         ▼            ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     GATEWAY & ROUTING LAYER                        │
│          API Gateway  │  Auth  │  Rate Limiting  │  Audit          │
└────────────────────────────────┬────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      ORCHESTRATION ENGINE                          │
│                                                                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────────┐  │
│  │ Agent Router  │  │ Context Mgr  │  │ Workflow State Machine   │  │
│  └──────────────┘  └──────────────┘  └──────────────────────────┘  │
│                                                                     │
│  Routes each interaction to the appropriate agent(s), maintains    │
│  conversation state, and manages multi-step workflows.             │
└────────────────────────────────┬────────────────────────────────────┘
                                 │
                    ┌────────────┼────────────┐
                    ▼            ▼            ▼
┌──────────────────────────────────────────────────────────────────────┐
│                         AGENT LAYER                                  │
│                                                                      │
│  ┌─────────────┐ ┌─────────────┐ ┌──────────────┐ ┌──────────────┐ │
│  │ Comms Agent  │ │ Scheduling  │ │  Onboarding  │ │   Triage     │ │
│  │ (Voice/Text) │ │   Agent     │ │    Agent     │ │   Agent      │ │
│  └─────────────┘ └─────────────┘ └──────────────┘ └──────────────┘ │
│                                                                      │
│  ┌─────────────┐ ┌─────────────┐ ┌──────────────┐ ┌──────────────┐ │
│  │  Imaging    │ │  Clinical   │ │  Education   │ │  Insurance   │ │
│  │  Agent      │ │  Decision   │ │    Agent     │ │    Agent     │ │
│  │             │ │  Agent      │ │              │ │              │ │
│  └─────────────┘ └─────────────┘ └──────────────┘ └──────────────┘ │
└──────────────────────────┬───────────────────────────────────────────┘
                           │
              ┌────────────┼────────────┐
              ▼            ▼            ▼
┌─────────────────────────────────────────────────────────────────────┐
│                       FOUNDATION SERVICES                           │
│                                                                     │
│  ┌──────────┐ ┌──────────────┐ ┌───────────┐ ┌──────────────────┐ │
│  │ LLM API  │ │ Vision/Image │ │  Speech   │ │ Knowledge Base   │ │
│  │ (Text)   │ │  Analysis    │ │ (STT/TTS) │ │ (RAG + Search)   │ │
│  └──────────┘ └──────────────┘ └───────────┘ └──────────────────┘ │
│                                                                     │
│  ┌──────────┐ ┌──────────────┐ ┌───────────┐ ┌──────────────────┐ │
│  │ FHIR     │ │ DICOM Store  │ │ EDI       │ │ Notification     │ │
│  │ Server   │ │ & Viewer     │ │ Gateway   │ │ Service          │ │
│  └──────────┘ └──────────────┘ └───────────┘ └──────────────────┘ │
└────────────────────────────────┬────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│                       DATA & PERSISTENCE                            │
│                                                                     │
│  ┌───────────────┐  ┌──────────────┐  ┌──────────────────────────┐ │
│  │ Patient DB    │  │ Imaging Store│  │ Audit Log / Event Store  │ │
│  │ (Encrypted)   │  │ (DICOM/S3)  │  │ (Immutable)              │ │
│  └───────────────┘  └──────────────┘  └──────────────────────────┘ │
│                                                                     │
│  ┌───────────────┐  ┌──────────────┐  ┌──────────────────────────┐ │
│  │ Vector Store  │  │ Call Archive │  │ Knowledge Graph          │ │
│  │ (Embeddings)  │  │ (Encrypted)  │  │ (Practice-specific)      │ │
│  └───────────────┘  └──────────────┘  └──────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 2. Agent Architecture

Each agent is a specialized system that combines a frontier language model with domain-specific tools, knowledge, and guardrails.

### 2.1 Agent Design Pattern

Every agent follows the same structural pattern:

```
┌─────────────────────────────────────────┐
│              AGENT: [Name]              │
│                                         │
│  ┌─────────────────────────────────┐   │
│  │        System Prompt            │   │
│  │  - Role definition              │   │
│  │  - Clinical guardrails          │   │
│  │  - Practice-specific context    │   │
│  │  - Tool descriptions            │   │
│  │  - Escalation criteria          │   │
│  └─────────────────────────────────┘   │
│                                         │
│  ┌─────────────────────────────────┐   │
│  │      Tool Functions             │   │
│  │  - Database queries             │   │
│  │  - Scheduling API               │   │
│  │  - Insurance lookup             │   │
│  │  - Image analysis calls         │   │
│  │  - Notification dispatch        │   │
│  │  - Human escalation             │   │
│  └─────────────────────────────────┘   │
│                                         │
│  ┌─────────────────────────────────┐   │
│  │     Retrieved Context (RAG)     │   │
│  │  - Patient record               │   │
│  │  - Practice knowledge base      │   │
│  │  - Clinical guidelines          │   │
│  │  - Insurance rules              │   │
│  │  - Prior interactions           │   │
│  └─────────────────────────────────┘   │
│                                         │
│  ┌─────────────────────────────────┐   │
│  │     Safety & Compliance Layer   │   │
│  │  - PHI access logging           │   │
│  │  - Confidence thresholds        │   │
│  │  - Scope boundaries             │   │
│  │  - Human escalation triggers    │   │
│  └─────────────────────────────────┘   │
└─────────────────────────────────────────┘
```

### 2.2 Agent Definitions

**Communications Agent**
- **Model requirements**: Low-latency text generation (sub-200ms for voice), high-quality speech synthesis (natural, warm tone), speech recognition with dental vocabulary.
- **Tools**: Patient database lookup, scheduling API, insurance panel lookup, call transfer/hold, SMS/email dispatch, transcript logging.
- **Knowledge**: Practice-specific call handling rules, fee schedules, insurance panels, referral providers, FAQs, office hours, provider bios.
- **Guardrails**: Never provides clinical advice beyond triage scripts. Never confirms a diagnosis. Always offers to connect to a clinical team member for health questions. Never discloses other patients' information.

**Scheduling Agent**
- **Model requirements**: Optimization reasoning over complex constraints (provider availability x procedure requirements x patient preferences x production goals).
- **Tools**: Schedule database (read/write), provider preference matrix, room/equipment availability, waitlist management, appointment confirmation dispatch.
- **Knowledge**: Procedure duration estimates (per provider), booking rules, production targets, emergency slot policy, recall intervals.
- **Guardrails**: Cannot double-book without explicit override. Respects minimum procedure time requirements. Flags schedule conflicts for human review.

**Onboarding Agent**
- **Model requirements**: Conversational form-filling with medical knowledge to adapt questioning. Multilingual. OCR for insurance card capture.
- **Tools**: Patient database (create/update), insurance verification API, document generation (consent forms), language detection and translation.
- **Knowledge**: Medical history questionnaire logic trees, drug interaction databases, premedication guidelines, consent form templates by state.
- **Guardrails**: Validates data consistency (flags contradictions). Does not diagnose based on reported symptoms. Stores all data encrypted. Obtains explicit consent before proceeding.

**Triage Agent**
- **Model requirements**: Careful clinical reasoning with calibrated uncertainty. Must know when it doesn't know.
- **Tools**: Patient history lookup, emergency protocol database, on-call provider notification, appointment scheduling (emergency slots), ER locator.
- **Knowledge**: Dental emergency protocols, medication contraindications, post-op normal vs. abnormal symptom profiles, ADA emergency guidelines.
- **Guardrails**: Always errs on the side of caution (upgrade urgency level, not downgrade). Explicitly tells patients "I am an AI assistant" when handling emergencies. Includes "If you experience [danger signs], go to the emergency room immediately" in every triage interaction. Logs every triage decision for clinician review.

**Imaging Agent**
- **Model requirements**: Multimodal vision model capable of analyzing dental radiographs, CBCT slices, intraoral/extraoral photos, and STL meshes. High accuracy with calibrated confidence scores.
- **Tools**: DICOM viewer API, image annotation and overlay generation, measurement tools, longitudinal comparison engine, CBCT volume rendering.
- **Knowledge**: Dental anatomy, pathology patterns, radiographic interpretation criteria, ADA imaging guidelines, FDA-cleared detection thresholds.
- **Guardrails**: Every finding includes a confidence score. Findings below threshold are flagged as "possible" not "detected." All analyses are labeled "AI-assisted — requires clinician confirmation." Raw images are always available alongside annotated versions. The system never hides or obscures original imaging data.

**Clinical Decision Agent**
- **Model requirements**: Advanced clinical reasoning combining imaging findings, patient history, medical conditions, medications, and insurance coverage into coherent treatment suggestions.
- **Tools**: Imaging Agent outputs, patient history database, clinical guideline database, CDT code lookup, insurance coverage estimator, drug interaction checker.
- **Knowledge**: ADA Clinical Practice Guidelines, AAP/EFP periodontal classification, AAE endodontic assessment, AASM sleep apnea criteria, AHA premedication guidelines, evidence-based dentistry literature.
- **Guardrails**: Suggestions are always framed as "suggested" not "recommended" (the dentist recommends). Includes alternative options for every suggestion. Cites evidence for every suggestion. Tracks clinician override patterns and adjusts.

**Education Agent**
- **Model requirements**: Adaptive language generation (literacy level adjustment), multilingual, ability to generate or retrieve visual educational content.
- **Tools**: Patient literacy assessment, language preference lookup, educational content library, image/animation retrieval, treatment simulation renderer (from STL data).
- **Knowledge**: Dental procedure explanations at multiple literacy levels, visual anatomy references, procedure animations, material options and trade-offs, insurance coverage explanations.
- **Guardrails**: Never uses fear-based language. Presents treatment need factually. Always includes the option to decline or defer treatment. Discloses AI-generated content. Cultural sensitivity in health communication.

**Insurance Agent**
- **Model requirements**: Understanding of dental insurance benefit structures, CDT coding, claim narrative generation, denial analysis.
- **Tools**: EDI 270/271 eligibility verification, claim submission API, predetermination generator, denial analysis engine, appeal letter generator, fee schedule database.
- **Knowledge**: Payer-specific rules (bundling, frequency limitations, missing tooth clauses, waiting periods), CDT code definitions and common payer interpretations, appeal success patterns by denial reason.
- **Guardrails**: Never submits a claim without clinician-confirmed procedure codes. Flags potential billing compliance issues. Maintains audit trail for every insurance interaction.

---

## 3. Voice Pipeline Architecture

Voice interactions require a specialized real-time pipeline:

```
Patient Phone Call
        │
        ▼
┌───────────────┐
│  SIP Gateway  │ ◄─── Twilio / practice VoIP system
└───────┬───────┘
        │  Audio stream (RTP)
        ▼
┌───────────────────────────────────────────┐
│          VOICE PROCESSING PIPELINE         │
│                                           │
│  ┌─────────────┐    ┌─────────────────┐  │
│  │  Speech-to- │    │  Voice Activity │  │
│  │    Text     │◄───│   Detection     │  │
│  │  (Streaming)│    │   (VAD)         │  │
│  └──────┬──────┘    └─────────────────┘  │
│         │ text chunks                     │
│         ▼                                 │
│  ┌──────────────────┐                    │
│  │   LLM Agent      │                    │
│  │  (Comms/Triage/   │                    │
│  │   Scheduling)     │                    │
│  └──────┬───────────┘                    │
│         │ response text                   │
│         ▼                                 │
│  ┌─────────────┐    ┌─────────────────┐  │
│  │  Text-to-   │───►│  Audio Stream   │  │
│  │   Speech    │    │  Mixer (hold    │  │
│  │  (Streaming)│    │  music, etc.)   │  │
│  └─────────────┘    └─────────────────┘  │
└───────────────────────────────────────────┘
        │  Audio stream (RTP)
        ▼
   Patient hears response
```

### 3.1 Latency Requirements

For natural conversation, the total round-trip time (patient finishes speaking → system begins responding) must be under **800ms**:

| Stage | Target Latency | Notes |
|-------|---------------|-------|
| Voice Activity Detection | <50ms | Detect end-of-utterance |
| Speech-to-Text (final chunk) | <200ms | Streaming transcription; final refinement |
| LLM Inference (first token) | <300ms | Streaming output; response begins before full generation |
| Text-to-Speech (first audio) | <150ms | Streaming synthesis; audio begins immediately |
| Network overhead | <100ms | SIP/RTP transport |
| **Total** | **<800ms** | Perceived as natural conversational pause |

### 3.2 Voice Quality

- TTS voice is warm, professional, and consistent (patients should hear the "same person" every call).
- Configurable voice selection (male/female, accent, tone) per practice preference.
- Handles interruptions gracefully (barge-in detection — if the patient starts speaking, the system stops and listens).
- Natural filler responses during processing ("Let me check on that for you...") to avoid dead air.

### 3.3 Call Transfer

When the system needs to transfer to a human:

1. Warm transfer: System briefs the human team member (via screen pop or whisper channel) with the call context before connecting.
2. Cold transfer: System provides the patient with context about who they're being transferred to and why.
3. The system logs the reason for transfer (escalation trigger) for continuous improvement.

---

## 4. Imaging Pipeline Architecture

```
Image/Scan Acquired
(Sensor → DICOM/JPEG/STL)
        │
        ▼
┌───────────────────────────────────────────┐
│          IMAGE INGESTION PIPELINE          │
│                                           │
│  ┌─────────────┐    ┌─────────────────┐  │
│  │  Format     │    │  Quality Check  │  │
│  │  Detection  │───►│  (exposure,     │  │
│  │  & Parse    │    │  positioning,   │  │
│  └─────────────┘    │  artifacts)     │  │
│                     └───────┬─────────┘  │
│                             │             │
│                             ▼             │
│  ┌──────────────────────────────────────┐│
│  │       IMAGE ANALYSIS ENGINE          ││
│  │                                      ││
│  │  ┌────────────┐ ┌────────────────┐  ││
│  │  │  Detection │ │  Measurement   │  ││
│  │  │  Models    │ │  Models        │  ││
│  │  │  - Caries  │ │  - Bone levels │  ││
│  │  │  - Perio   │ │  - Lesion size │  ││
│  │  │  - Endo    │ │  - Airway vol  │  ││
│  │  │  - Pathol. │ │  - Distances   │  ││
│  │  └────────────┘ └────────────────┘  ││
│  │                                      ││
│  │  ┌────────────┐ ┌────────────────┐  ││
│  │  │ Comparison │ │  Report Gen    │  ││
│  │  │ Engine     │ │  (structured + │  ││
│  │  │ (longitudi-│ │   narrative)   │  ││
│  │  │  nal)      │ │                │  ││
│  │  └────────────┘ └────────────────┘  ││
│  └──────────────────────────────────────┘│
└───────────────────────┬───────────────────┘
                        │
                        ▼
┌───────────────────────────────────────────┐
│           OUTPUT GENERATION                │
│                                           │
│  ┌─────────────────┐ ┌─────────────────┐ │
│  │ Clinician View  │ │  Patient View   │ │
│  │ - Annotated img │ │ - Simplified    │ │
│  │ - Findings list │ │   annotations   │ │
│  │ - Confidence    │ │ - Plain-language │ │
│  │ - Measurements  │ │   explanations  │ │
│  │ - CDT codes     │ │ - Visual aids   │ │
│  └─────────────────┘ └─────────────────┘ │
└───────────────────────────────────────────┘
```

### 4.1 Imaging Model Approach

Two viable approaches, depending on the frontier lab's capabilities:

**Approach A: Unified Multimodal Model**
- Use the frontier model's native vision capabilities to analyze dental images directly.
- Advantages: Single model, unified reasoning across image and text, simpler architecture.
- Requirements: The model must demonstrate sufficient accuracy on dental imaging benchmarks. Current frontier models (GPT-4o, Gemini, Claude) show promising but not yet clinically validated performance on dental radiographs.

**Approach B: Specialized Vision Models + LLM Reasoning**
- Use purpose-trained dental imaging models (similar to Overjet, Pearl) for detection and measurement.
- Feed structured findings into the frontier LLM for clinical reasoning, report generation, and patient communication.
- Advantages: Higher accuracy on specific detection tasks (these models are FDA-cleared). Clear separation of concerns.
- Requirements: Integration with specialized imaging AI providers, or training custom detection models.

**Recommended: Hybrid approach.** Use the frontier model's vision for general image understanding, contextual analysis, and patient communication (showing and explaining images). Use specialized models (custom-trained or licensed) for quantitative detection tasks that require clinical-grade accuracy (caries detection, bone loss measurement). The frontier model serves as the reasoning and communication layer over specialized detection outputs.

### 4.2 CBCT Processing

CBCT volumes require special handling:

- Volumes are typically 200–600 slices, each 512x512 or higher resolution.
- The system extracts clinically relevant views (axial, coronal, sagittal, cross-sectional, panoramic reconstruction) automatically.
- 3D segmentation identifies anatomical structures (mandibular canal, maxillary sinus, teeth, bone) for implant planning and pathology localization.
- Airway volume measurement requires 3D segmentation of the pharyngeal airway from CBCT data — a specific capability for sleep apnea screening.

### 4.3 STL Processing

Digital impressions (STL/PLY files) are processed for:

- Margin detection and quality assessment (for crown/bridge preps).
- Occlusal analysis (virtual articulation if opposing arch is captured).
- Treatment simulation (virtual tooth movement for Invisalign planning, virtual wax-ups for veneers/crowns).
- Longitudinal comparison (tooth movement tracking, wear monitoring).

---

## 5. Data Architecture

### 5.1 Patient Data Model (FHIR-Based)

```
Patient
├── Demographics (FHIR Patient resource)
│   ├── Name, DOB, Contact info
│   ├── Preferred language
│   ├── Communication preferences
│   └── Insurance coverage (FHIR Coverage)
│
├── Medical History (FHIR Condition, AllergyIntolerance, MedicationStatement)
│   ├── Active conditions with onset dates
│   ├── Allergies with reaction details
│   ├── Current medications with dosages
│   ├── Surgical history
│   └── Family history
│
├── Dental History
│   ├── Tooth chart (FHIR Condition per tooth)
│   │   ├── Existing restorations (type, material, date, surface)
│   │   ├── Missing teeth (reason, date)
│   │   ├── Active pathology (caries, perio, endo)
│   │   └── Treatment history per tooth
│   ├── Periodontal charting (probing depths, BOP, recession)
│   ├── Occlusal analysis
│   └── TMJ/TMD findings
│
├── Imaging (FHIR ImagingStudy, linked to DICOM store)
│   ├── Radiographs (periapical, bitewing, pano, ceph)
│   ├── CBCT volumes
│   ├── Intraoral/extraoral photos
│   ├── STL scans
│   └── AI analysis results per image (FHIR DiagnosticReport)
│
├── Treatment Plans (FHIR CarePlan)
│   ├── AI-suggested items (with confidence scores)
│   ├── Clinician-confirmed items
│   ├── Patient acceptance status
│   ├── Scheduling status
│   └── Insurance predetermination status
│
├── Encounters (FHIR Encounter)
│   ├── Visit date, provider, procedures performed
│   ├── Clinical notes
│   ├── AI-generated summaries
│   └── Billing codes submitted
│
├── Communications Log
│   ├── Call recordings + transcripts (encrypted)
│   ├── SMS/email history
│   ├── Chat transcripts
│   └── AI interaction logs (which agent, what context, what decisions)
│
└── Consent Records
    ├── HIPAA acknowledgment
    ├── Treatment consent
    ├── AI-assisted analysis consent
    ├── Records release authorizations
    └── Communication preferences
```

### 5.2 Encryption and Access Control

**Data at Rest**
- All PHI encrypted with AES-256.
- Encryption keys managed by cloud KMS (AWS KMS, Google Cloud KMS, or Azure Key Vault) with hardware security modules.
- Database-level encryption (TDE) plus field-level encryption for highly sensitive fields (SSN, full medical history).

**Data in Transit**
- TLS 1.3 for all API communications.
- SRTP for voice streams.
- mTLS between internal services.

**Access Control**
- Role-based access control (RBAC) with principle of least privilege.
- Roles: Dentist (full access), Hygienist (clinical access, no billing), Front Desk (scheduling, demographics, insurance — no clinical notes), Billing (financial, insurance — no clinical details beyond procedure codes), AI Agent (scoped per agent type — the scheduling agent cannot access clinical notes; the clinical agent cannot access billing details beyond insurance coverage).
- All access logged with user identity, resource accessed, timestamp, and action taken.
- Break-glass procedure for emergencies with immediate notification to compliance officer.

### 5.3 Multi-Tenancy

Each dental practice is a completely isolated tenant:

- Separate encryption keys per tenant.
- Separate database schemas (or separate databases, depending on scale architecture).
- No cross-tenant data access, even by system administrators, without explicit authorization and audit trail.
- Practice-specific model context (knowledge base, fine-tuning, preferences) is isolated.

---

## 6. Integration Architecture

### 6.1 Practice Management System Integration

```
┌──────────────────┐         ┌──────────────────┐
│  The Dental      │  ◄───►  │  Practice Mgmt   │
│  Assistant       │  Sync   │  System (PMS)     │
│                  │         │  (Dentrix, etc.)  │
└──────────────────┘         └──────────────────┘
        │                            │
        │    ┌──────────────────┐    │
        └───►│  Integration     │◄───┘
             │  Middleware      │
             │                  │
             │  - HL7 v2 ADT   │
             │  - FHIR R4 API  │
             │  - Database      │
             │    bridge (for   │
             │    legacy PMS)   │
             │  - File-based    │
             │    sync (CSV)    │
             └──────────────────┘
```

Integration priority:

1. **Open Dental**: Open-source, API available, easiest integration path. Ideal for POC.
2. **Dentrix (Henry Schein)**: Largest market share. API available but restrictive. May require partnership or certified integration.
3. **Eaglesoft (Patterson)**: Second-largest. Similar API constraints to Dentrix.
4. **Curve Dental**: Cloud-native, modern API. Good early target.
5. **Other**: Each major PMS requires a dedicated integration adapter.

**Long-term vision**: The Dental Assistant becomes the PMS — eliminating the integration challenge entirely. The AI is not a layer on top of legacy software; it replaces it.

### 6.2 Phone System Integration

Two deployment models:

**Model A: SIP Trunk (Recommended)**
- The Dental Assistant operates its own SIP trunk, becoming the practice's phone system (or at least the first responder before routing to desk phones).
- Integrates with Twilio, Vonage, or similar for telephony infrastructure.
- Full control over call handling, recording, routing.

**Model B: API Integration with Existing Phone System**
- Integrates with Weave, Mango Voice, RingCentral, etc. via their APIs.
- The phone system routes calls to the AI agent based on configurable rules (after hours, overflow, new patient calls, etc.).
- Less control but easier adoption for practices that don't want to change their phone provider.

---

## 7. Deployment Architecture

### 7.1 Cloud Infrastructure

```
┌─────────────────────────────────────────────────────┐
│                  CLOUD PROVIDER                      │
│            (AWS / GCP / Azure)                       │
│          HIPAA-eligible region                       │
│                                                      │
│  ┌───────────────────────────────────────────────┐  │
│  │              VPC / Private Network             │  │
│  │                                                │  │
│  │  ┌─────────────┐  ┌─────────────────────────┐│  │
│  │  │  App Tier   │  │  Data Tier              ││  │
│  │  │  (K8s/ECS)  │  │                         ││  │
│  │  │             │  │  PostgreSQL (encrypted)  ││  │
│  │  │  - API GW   │  │  Redis (session/cache)  ││  │
│  │  │  - Agents   │  │  S3/GCS (imaging, DICOM)││  │
│  │  │  - Workers  │  │  Elasticsearch (search) ││  │
│  │  │  - Voice    │  │  Vector DB (embeddings) ││  │
│  │  │    Pipeline │  │                         ││  │
│  │  └─────────────┘  └─────────────────────────┘│  │
│  │                                                │  │
│  │  ┌─────────────────────────────────────────┐  │  │
│  │  │  Monitoring & Compliance                 │  │  │
│  │  │  - CloudTrail / Audit Logs               │  │  │
│  │  │  - CloudWatch / Stackdriver              │  │  │
│  │  │  - SIEM integration                      │  │  │
│  │  │  - Automated compliance checks           │  │  │
│  │  └─────────────────────────────────────────┘  │  │
│  └───────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────┘
```

### 7.2 Scalability

- Horizontal scaling: Each agent type scales independently based on demand.
- Voice pipeline scales per concurrent call (target: support 50+ concurrent calls per practice cluster).
- Imaging pipeline scales per volume (CBCT processing is GPU-intensive; use spot/preemptible instances for cost efficiency).
- Database scaling: Read replicas for query-heavy operations; connection pooling for write operations.

### 7.3 Availability

- **Target**: 99.95% uptime (no more than 4.38 hours downtime per year).
- Multi-AZ deployment within a region.
- Automated failover for all stateful components.
- Voice pipeline: Zero-downtime deployments using blue-green or canary strategy (patients cannot experience a call drop during deployment).
- Graceful degradation: If the AI model is temporarily unavailable, calls route to the practice's desk phones with a brief message ("We're experiencing a brief technical issue — let me connect you with a team member").

### 7.4 Disaster Recovery

- RPO (Recovery Point Objective): 1 hour (maximum data loss in a disaster).
- RTO (Recovery Time Objective): 4 hours (maximum time to restore service).
- Cross-region backup replication for all data.
- Regular DR drills (quarterly).

---

## 8. Development and Deployment Pipeline

### 8.1 Technology Stack (Recommended)

| Layer | Technology | Rationale |
|-------|-----------|-----------|
| Backend | Python (FastAPI) or Go | FastAPI for rapid development; Go for voice pipeline (low latency) |
| Agent Framework | LangGraph, CrewAI, or custom | Orchestration of multi-agent workflows with state management |
| Database | PostgreSQL + pgvector | HIPAA-compliant, mature, vector search for RAG |
| Cache | Redis | Session state, rate limiting, real-time data |
| Object Storage | S3 / GCS | DICOM images, call recordings, documents |
| Search | Elasticsearch / OpenSearch | Patient search, knowledge base search |
| Voice | Twilio Media Streams + custom pipeline | Real-time bidirectional audio with LLM |
| Frontend | React / Next.js | Clinician dashboard, patient portal |
| Mobile | React Native or Flutter | Patient app |
| Infrastructure | Terraform + Kubernetes | Reproducible, scalable deployment |
| CI/CD | GitHub Actions | Automated testing, security scanning, deployment |
| Monitoring | Datadog or Grafana + Prometheus | Application and infrastructure monitoring |
| SIEM | Splunk or Elastic SIEM | Security event monitoring (HIPAA requirement) |

### 8.2 Testing Strategy

- **Unit tests**: Every agent's tool functions, data transformations, and business logic.
- **Integration tests**: Agent-to-database, agent-to-agent, API endpoint tests.
- **Clinical accuracy tests**: Benchmark suite of dental images with ground-truth annotations (caries, bone loss, etc.) — the system must meet or exceed published accuracy thresholds.
- **Voice quality tests**: Automated call tests measuring latency, transcription accuracy, and response appropriateness.
- **Adversarial tests**: Attempts to extract PHI, bypass safety guardrails, or manipulate clinical suggestions.
- **Load tests**: Simulate peak concurrent usage (Monday morning at a busy DSO).
- **Compliance tests**: Automated checks for encryption, access control, audit logging.

### 8.3 Release Process

1. Feature development on feature branches.
2. Automated test suite on PR.
3. Security review for any changes touching PHI, authentication, or clinical logic.
4. Clinical review for any changes to clinical decision support, triage, or imaging analysis.
5. Staging deployment with synthetic data.
6. Canary deployment to a small percentage of production traffic.
7. Full rollout with monitoring and automatic rollback if error rates spike.
