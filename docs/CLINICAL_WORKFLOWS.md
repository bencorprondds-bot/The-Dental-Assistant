# Clinical Workflows

## 1. Overview

This document maps every clinical pathway the system supports — from first patient contact through post-treatment follow-up. Each workflow is described as a decision tree with explicit trigger conditions, agent handoffs, escalation criteria, and outcomes.

---

## 2. Workflow 1 — New Patient Acquisition

### 2.1 Trigger
A prospective patient contacts the practice via phone, web chat, website form, or referral.

### 2.2 Decision Flow

```
Prospective Patient Contacts Practice
              │
              ▼
   ┌─────────────────────┐
   │  Identify Channel    │
   │  (Phone/Chat/Web/    │
   │   Referral)          │
   └──────────┬──────────┘
              │
              ▼
   ┌─────────────────────┐
   │  Communications      │
   │  Agent Engages       │
   │                      │
   │  "Hi, thank you for  │
   │  calling [Practice]. │
   │  How can I help you?"│
   └──────────┬──────────┘
              │
              ▼
   ┌─────────────────────┐    YES    ┌─────────────────────┐
   │  Is this an existing │─────────►│  Look up patient     │
   │  patient?            │          │  record, route to    │
   │                      │          │  appropriate workflow │
   └──────────┬──────────┘          └─────────────────────┘
              │ NO
              ▼
   ┌─────────────────────┐
   │  Assess caller       │
   │  intent:             │
   │  □ Book appointment  │
   │  □ Insurance question│
   │  □ Pricing question  │
   │  □ Services question │
   │  □ Emergency         │
   │  □ Other             │
   └──────────┬──────────┘
              │
     ┌────────┼────────┬──────────┐
     ▼        ▼        ▼          ▼
  ┌──────┐ ┌──────┐ ┌──────┐ ┌───────┐
  │Book  │ │Answer│ │Answer│ │Route  │
  │Appt  │ │Ins.  │ │Price/│ │to     │
  │Flow  │ │Query │ │Svc Q │ │Triage │
  └──┬───┘ └──┬───┘ └──┬───┘ └───┬───┘
     │        │        │         │
     ▼        ▼        ▼         │
   ┌──────────────────────┐      │
   │  Collect basic info:  │      │
   │  - Full name          │      │
   │  - DOB                │      │
   │  - Phone / Email      │      │
   │  - Insurance (photo   │      │
   │    capture if web)    │      │
   │  - Preferred times    │      │
   │  - Chief complaint    │      │
   └──────────┬───────────┘      │
              │                   │
              ▼                   │
   ┌──────────────────────┐      │
   │  Scheduling Agent     │      │
   │  offers 2-3 slots     │      │
   │  matching:            │      │
   │  - Patient preference │      │
   │  - New patient exam   │      │
   │    duration           │      │
   │  - Provider avail.    │      │
   └──────────┬───────────┘      │
              │                   │
              ▼                   │
   ┌──────────────────────┐      │
   │  Patient selects slot │      │
   │  → Appointment booked │      │
   └──────────┬───────────┘      │
              │                   │
              ▼                   │
   ┌──────────────────────┐      │
   │  Send:                │      │
   │  - Confirmation       │      │
   │  - Welcome message    │      │
   │  - Link to online     │      │
   │    registration       │      │
   │  - Office directions  │      │
   └──────────────────────┘      │
              │                   │
              └────── COMPLETE ◄──┘
```

### 2.3 Conversion Optimization Points

At each stage, the system applies learned best practices:

- **Hold time elimination**: The AI answers instantly. The #1 reason prospective patients call a competitor is being put on hold. This never happens.
- **Insurance confirmation**: Before booking, the system verifies the practice accepts the patient's plan and provides a clear answer — not "you'll have to check with your insurance."
- **Urgency matching**: If the patient mentions pain or an urgent need, appointment slots are prioritized (emergency slots offered).
- **Objection handling**: If the patient hesitates ("Let me think about it"), the system offers to send the appointment hold details via text so they can confirm later, rather than losing the lead.
- **After-hours capture**: If the call comes after hours, the system still handles the entire flow — the patient doesn't hear "Please call back during business hours."

---

## 3. Workflow 2 — Pre-Visit Preparation

### 3.1 Trigger
Appointment is booked for any patient (new or existing).

### 3.2 Timeline

```
Appointment Booked
        │
        ▼
   ┌──────────────────────────────────────────────┐
   │  IMMEDIATELY (within 5 minutes)               │
   │                                                │
   │  □ Verify insurance eligibility (EDI 270/271) │
   │  □ Pull benefits breakdown                     │
   │  □ Flag any issues (inactive policy, exceeded │
   │    annual max, waiting period)                 │
   │  □ For new patients: send registration link    │
   │  □ For existing: check if health history       │
   │    update is due (>12 months since last)       │
   └──────────────────┬───────────────────────────┘
                      │
                      ▼
   ┌──────────────────────────────────────────────┐
   │  72 HOURS BEFORE APPOINTMENT                   │
   │                                                │
   │  □ First confirmation (SMS preferred):         │
   │    "Hi [Name], this is [Practice]. You have   │
   │     an appointment on [Day] at [Time] with    │
   │     [Provider]. Reply Y to confirm or call    │
   │     us to reschedule."                         │
   │  □ If registration incomplete: reminder        │
   │  □ If records request pending: follow up       │
   │    with prior provider                         │
   └──────────────────┬───────────────────────────┘
                      │
                      ▼
   ┌──────────────────────────────────────────────┐
   │  24 HOURS BEFORE APPOINTMENT                   │
   │                                                │
   │  □ Second confirmation if no response to first │
   │  □ Send:                                       │
   │    - Office address with map link              │
   │    - Parking instructions                      │
   │    - What to bring (ID, insurance card if      │
   │      not already captured)                     │
   │    - Pre-op instructions if applicable         │
   │      (e.g., take premedication, eat before     │
   │      sedation, arrange ride)                   │
   │  □ Verify premedication requirements:          │
   │    - Check medical history for indications     │
   │    - If needed: remind patient to take         │
   │      prescribed premedication 1 hour before    │
   └──────────────────┬───────────────────────────┘
                      │
                      ▼
   ┌──────────────────────────────────────────────┐
   │  2 HOURS BEFORE APPOINTMENT                    │
   │                                                │
   │  □ Final reminder (if not yet confirmed)       │
   │  □ If still unconfirmed: call attempt          │
   │  □ If confirmed no-show risk factors detected  │
   │    (history of no-shows, weather, etc.):       │
   │    proactive outreach + waitlist activation     │
   └──────────────────┬───────────────────────────┘
                      │
                      ▼
   ┌──────────────────────────────────────────────┐
   │  AT APPOINTMENT TIME                           │
   │                                                │
   │  □ Clinician dashboard ready:                  │
   │    - Patient summary card                      │
   │    - Medical alerts                            │
   │    - Insurance summary                         │
   │    - Outstanding treatment                     │
   │    - Any imaging AI analysis (if imaging       │
   │      already taken by assistant/hygienist)     │
   └──────────────────────────────────────────────┘
```

### 3.3 Premedication Logic

```
Patient Medical History
         │
         ▼
   ┌─────────────────────────────────┐
   │  Check AHA Premedication        │
   │  Indications:                   │
   │                                 │
   │  □ Prosthetic heart valve?      │
   │  □ Previous infective           │
   │    endocarditis?                │
   │  □ Certain congenital heart     │
   │    defects (unrepaired cyanotic,│
   │    repaired with residual       │
   │    defects, repaired <6 months)?│
   │  □ Cardiac transplant with      │
   │    valvulopathy?                │
   └──────────┬──────────────────────┘
              │
         ┌────┴────┐
         │         │
    YES  ▼    NO   ▼
   ┌──────────┐  ┌──────────────────┐
   │ Flag for │  │ Check orthopedic │
   │ premedi- │  │ joint replacement│
   │ cation   │  │ (NOTE: ADA/AAOS │
   │          │  │ no longer        │
   │ Amox 2g  │  │ routinely        │
   │ 30-60min │  │ recommend but    │
   │ before   │  │ some orthopedists│
   │          │  │ still request)   │
   │ Allergic │  └────────┬─────────┘
   │ to PCN?  │           │
   │ → Alt:   │      ┌────┴────┐
   │ Azithro  │    Letter  No letter
   │ 500mg    │    from      │
   │ or       │    ortho     │
   │ Clinda   │    │         ▼
   │ 600mg    │    ▼      No premed
   └──────────┘  Follow   needed
                 ortho
                 request
```

---

## 4. Workflow 3 — Clinical Visit (Comprehensive Exam)

### 4.1 Trigger
Patient arrives for comprehensive exam (new patient or periodic).

### 4.2 Sequence

```
Patient Seated in Operatory
              │
              ▼
┌──────────────────────────────────────────────────────┐
│  PHASE 1: IMAGING ACQUISITION                         │
│  (Performed by dental assistant or hygienist)         │
│                                                       │
│  Based on patient age, risk, and last imaging dates:  │
│                                                       │
│  Adult New Patient (typical):                         │
│  □ Full-mouth series (FMX) OR Panoramic + BWX        │
│  □ Intraoral photos (12-photo series)                │
│  □ Extraoral photos (3 views: frontal, profile, ¾)  │
│  □ CBCT if indicated (implant planning, endo,        │
│    complex pathology, impacted teeth)                 │
│  □ Digital impression (STL) if ortho consult or      │
│    restorative planning indicated                     │
│                                                       │
│  → All images immediately sent to Imaging Agent       │
│  → AI analysis begins in background                   │
└──────────────────────┬──────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────┐
│  PHASE 2: CLINICAL DATA COLLECTION                    │
│  (Performed by hygienist)                             │
│                                                       │
│  □ Blood pressure                                     │
│  □ Update medical/medication history                  │
│  □ Periodontal charting:                              │
│    - 6-point probing depths (all teeth)              │
│    - Bleeding on probing                              │
│    - Recession measurements                           │
│    - Furcation involvement                            │
│    - Mobility                                         │
│    - Mucogingival defects                             │
│  □ Oral cancer screening (visual + palpation)        │
│  □ TMJ evaluation (ROM, deviation, crepitus, pain)   │
│  □ Existing restoration assessment                    │
│  □ Chief complaint exploration                        │
│                                                       │
│  → Data entered into system in real time              │
│  → Combined with imaging AI results                   │
└──────────────────────┬──────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────┐
│  PHASE 3: AI SYNTHESIS (happens during Phase 2)       │
│                                                       │
│  The Clinical Decision Agent combines:                │
│  - Imaging analysis (Module 5 findings)               │
│  - Periodontal charting data                          │
│  - Medical history alerts                             │
│  - Prior dental history and treatment                 │
│  - Patient-reported symptoms                          │
│  - Insurance coverage                                 │
│                                                       │
│  Generates:                                           │
│  ┌──────────────────────────────────────────────┐    │
│  │  TREATMENT SUGGESTION DASHBOARD               │    │
│  │                                                │    │
│  │  URGENT:                                       │    │
│  │  ● #14 MO caries → D2392 (composite)         │    │
│  │    Confidence: 0.94 | Insurance: 80% covered  │    │
│  │                                                │    │
│  │  ● #30 periapical radiolucency → Endo eval   │    │
│  │    Confidence: 0.88 | Refer to endodontist?   │    │
│  │                                                │    │
│  │  RECOMMENDED:                                  │    │
│  │  ● Perio: Stage II, Grade B → D4341 x4 quads │    │
│  │    BOP 35%, avg probing 4-5mm, bone loss 15%  │    │
│  │                                                │    │
│  │  ● Night guard → D9944                        │    │
│  │    Wear pattern detected on #3,14,19,30       │    │
│  │                                                │    │
│  │  SCREENING:                                    │    │
│  │  ● Sleep apnea risk: MODERATE                 │    │
│  │    BMI 31, reports snoring, CBCT airway 8.2cc │    │
│  │    → Discuss sleep study referral              │    │
│  │                                                │    │
│  │  ● Ortho: Mild lower anterior crowding (4mm) │    │
│  │    Patient previously expressed interest       │    │
│  │    → Discuss Invisalign                        │    │
│  │                                                │    │
│  │  ALERTS:                                       │    │
│  │  ⚠ Patient on Fosamax (alendronate) x 4 yrs  │    │
│  │    MRONJ risk if extraction needed             │    │
│  │  ⚠ Dental anxiety: 6/10 — consider longer     │    │
│  │    appointment times, calming communication    │    │
│  └──────────────────────────────────────────────┘    │
└──────────────────────┬──────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────┐
│  PHASE 4: DENTIST EXAMINATION                         │
│                                                       │
│  Dentist reviews AI dashboard, then examines patient: │
│                                                       │
│  □ Confirm/modify/reject each AI finding             │
│  □ Additional findings from clinical exam             │
│  □ Finalize treatment plan                            │
│  □ Prioritize treatment sequence                      │
│                                                       │
│  For each item, the dentist either:                   │
│  ✓ Accepts AI suggestion as-is                       │
│  ✎ Modifies (different treatment, different tooth)   │
│  ✗ Rejects (with optional reason)                    │
│  + Adds new finding not detected by AI               │
│                                                       │
│  System logs every decision for learning.             │
└──────────────────────┬──────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────┐
│  PHASE 5: PATIENT PRESENTATION                        │
│                                                       │
│  The Education Agent generates a patient-facing       │
│  presentation of the confirmed treatment plan:        │
│                                                       │
│  For each item:                                       │
│  □ Show the patient their own image/radiograph       │
│    with the finding highlighted                       │
│  □ Explain what it is (at their literacy level,      │
│    in their language)                                 │
│  □ Explain why treatment is needed                    │
│  □ Explain what happens if deferred                   │
│  □ Show treatment options with pros/cons             │
│  □ Show insurance coverage and out-of-pocket cost    │
│  □ Show payment plan options if applicable            │
│                                                       │
│  Patient decides on each item:                        │
│  ✓ Accept — schedule                                 │
│  ⏸ Defer — system schedules follow-up monitoring     │
│  ✗ Decline — documented with patient's reasoning     │
└──────────────────────┬──────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────┐
│  PHASE 6: SCHEDULING & INSURANCE                      │
│                                                       │
│  □ Accepted treatment scheduled (optimal sequencing) │
│  □ Predeterminations submitted for major treatment   │
│  □ Patient receives treatment plan summary (email/   │
│    portal) with all explanations and images          │
│  □ If referrals needed: referral letters generated   │
│    and sent to specialists with imaging and notes    │
└──────────────────────────────────────────────────────┘
```

---

## 5. Workflow 4 — Emergency Triage

### 5.1 Trigger
Patient contacts practice reporting pain, trauma, swelling, or other urgent dental concern.

### 5.2 Decision Flow

```
Patient Reports Emergency
              │
              ▼
   ┌─────────────────────────┐
   │  Triage Agent activates  │
   │                          │
   │  "I understand you're    │
   │  having a dental         │
   │  emergency. I'm going    │
   │  to ask you a few        │
   │  questions to help us    │
   │  get you the right care  │
   │  as quickly as possible."│
   └──────────┬──────────────┘
              │
              ▼
   ┌─────────────────────────┐
   │  CRITICAL SCREEN:        │
   │                          │
   │  □ Difficulty breathing? │──YES──► "Call 911 immediately.
   │  □ Difficulty swallowing?│         Stay on the line, I'll
   │  □ Uncontrolled bleeding │         help until they arrive."
   │    (>20 min with         │         → Notify on-call provider
   │    pressure)?            │
   │  □ Facial trauma with    │
   │    possible fracture?    │
   │  □ Loss of consciousness?│
   └──────────┬──────────────┘
              │ NO to all
              ▼
   ┌─────────────────────────┐
   │  SYMPTOM ASSESSMENT:     │
   │                          │
   │  Pain:                   │
   │  □ Location (tooth #,    │
   │    area, or "not sure")  │
   │  □ Severity (0-10)       │
   │  □ Character (sharp,     │
   │    dull, throbbing,      │
   │    electrical)           │
   │  □ Onset (sudden/gradual)│
   │  □ Duration              │
   │  □ Triggers (hot, cold,  │
   │    biting, spontaneous)  │
   │  □ What makes it better? │
   │                          │
   │  Swelling:               │
   │  □ Location              │
   │  □ Size (getting bigger?)│
   │  □ Warmth / redness      │
   │  □ Fever?                │
   │                          │
   │  Trauma:                 │
   │  □ How did it happen?    │
   │  □ When?                 │
   │  □ Teeth involved?       │
   │  □ Tooth knocked out?    │
   │  □ Fragments saved?      │
   └──────────┬──────────────┘
              │
              ▼
   ┌─────────────────────────────────────────┐
   │  CLASSIFICATION:                         │
   │                                          │
   │  Based on symptoms, classify urgency:    │
   │                                          │
   │  Level 1 — IMMEDIATE (30 min)            │
   │  • Avulsed permanent tooth               │
   │  • Uncontrolled hemorrhage               │
   │  • Jaw fracture                          │
   │  • Ludwig's angina signs                 │
   │                                          │
   │  Level 2 — URGENT (same day)             │
   │  • Acute abscess with facial swelling    │
   │  • Pulp exposure from fracture           │
   │  • Severe, uncontrolled pain             │
   │  • Post-surgical complication            │
   │  • Luxated/intruded tooth                │
   │                                          │
   │  Level 3 — SOON (24-48 hours)            │
   │  • Lost restoration with sensitivity     │
   │  • Moderate pain controlled by OTC       │
   │  • Broken appliance causing soft tissue  │
   │    injury                                │
   │  • Dry socket symptoms                   │
   │                                          │
   │  Level 4 — SCHEDULED (routine)           │
   │  • Chipped tooth, no pain                │
   │  • Lost retainer                         │
   │  • Cosmetic concern                      │
   └──────────┬──────────────────────────────┘
              │
              ▼
   ┌─────────────────────────────────────────┐
   │  RESPONSE BY LEVEL:                      │
   │                                          │
   │  Level 1:                                │
   │  → Schedule in next available emergency  │
   │    slot (or open office if after hours)  │
   │  → Notify on-call dentist immediately    │
   │  → Provide critical interim instructions │
   │    (replant tooth in socket, apply       │
   │    pressure, etc.)                       │
   │                                          │
   │  Level 2:                                │
   │  → Schedule same-day emergency           │
   │  → If after hours: contact on-call for   │
   │    decision to open office               │
   │  → Provide pain management guidance      │
   │  → Prescribe antibiotics if indicated    │
   │    (dentist approval via notification)   │
   │                                          │
   │  Level 3:                                │
   │  → Schedule next available appointment   │
   │  → Provide detailed self-care            │
   │    instructions                          │
   │  → OTC pain management guidance          │
   │  → "If symptoms worsen, call back        │
   │    immediately"                          │
   │                                          │
   │  Level 4:                                │
   │  → Schedule routine appointment          │
   │  → Reassurance                           │
   │  → Home care guidance if applicable      │
   └──────────┬──────────────────────────────┘
              │
              ▼
   ┌─────────────────────────────────────────┐
   │  DOCUMENTATION:                          │
   │                                          │
   │  □ Full triage transcript logged         │
   │  □ Triage classification with rationale  │
   │  □ Instructions given to patient         │
   │  □ Provider notification sent            │
   │  □ Follow-up scheduled (if not seen      │
   │    same day, check-in call next morning) │
   └─────────────────────────────────────────┘
```

### 5.3 Avulsed Tooth Protocol (Detail)

This is the highest-stakes dental emergency the system may handle:

```
"My tooth got knocked out"
         │
         ▼
   ┌────────────────────────────────────────┐
   │  IMMEDIATE QUESTIONS:                   │
   │  □ Is it a baby tooth or permanent?    │
   │    (Age of patient helps determine)     │
   │  □ How long ago?                        │
   │  □ Do you have the tooth?               │
   │  □ Where is the tooth right now?        │
   └──────────┬─────────────────────────────┘
              │
         ┌────┴────┐
    Permanent    Baby tooth
    tooth        │
    │            ▼
    │         "Baby teeth are not
    │          replanted. Come in
    │          and we'll make sure
    │          everything is OK with
    │          the permanent tooth
    │          underneath."
    │          → Schedule same-day
    ▼
   ┌────────────────────────────────────────┐
   │  TIME-CRITICAL INSTRUCTIONS:            │
   │                                         │
   │  "This is very time-sensitive. The      │
   │  sooner we can get the tooth back in,   │
   │  the better the chance of saving it."   │
   │                                         │
   │  If tooth is available:                 │
   │  1. "Pick it up by the crown — the     │
   │     white part you see when you smile.  │
   │     Do NOT touch the root."             │
   │  2. "If the root looks clean, try      │
   │     gently placing it back in the       │
   │     socket. Bite on a cloth to hold     │
   │     it in place."                       │
   │  3. "If you can't put it back in,      │
   │     place it in a glass of milk. If     │
   │     no milk is available, put it        │
   │     between your cheek and gum."        │
   │  4. "Do NOT scrub the tooth or let     │
   │     it dry out."                        │
   │  5. "Come to the office immediately.   │
   │     We are expecting you."              │
   │                                         │
   │  If tooth is lost:                      │
   │  "Come in immediately so we can         │
   │  evaluate. Check the ground where it    │
   │  happened. If you find it, follow the   │
   │  instructions I'll text you."           │
   │                                         │
   │  → Send written instructions via SMS    │
   │  → Schedule Level 1 emergency           │
   │  → Notify dentist with triage summary   │
   └────────────────────────────────────────┘
```

---

## 6. Workflow 5 — Periodontal Pathway

### 6.1 Trigger
Periodontal charting and/or radiographic findings indicate periodontal disease.

### 6.2 Classification (AAP/EFP 2017)

```
Periodontal Assessment Data
(Probing depths, BOP, bone loss, risk factors)
              │
              ▼
   ┌─────────────────────────────────────────┐
   │  STAGING (Severity & Complexity):        │
   │                                          │
   │  Stage I:  Mild periodontitis           │
   │  - CAL 1-2mm                             │
   │  - Bone loss: coronal third (<15%)       │
   │  - Max probing depth ≤4mm               │
   │  - No tooth loss due to perio            │
   │                                          │
   │  Stage II: Moderate periodontitis        │
   │  - CAL 3-4mm                             │
   │  - Bone loss: coronal third (15-33%)     │
   │  - Max probing depth ≤5mm               │
   │  - No tooth loss due to perio            │
   │                                          │
   │  Stage III: Severe periodontitis         │
   │  - CAL ≥5mm                             │
   │  - Bone loss extending to mid-third      │
   │    or beyond                              │
   │  - Probing depths ≥6mm                  │
   │  - Tooth loss ≤4 teeth due to perio     │
   │  - Complexity: Class II/III furcations,  │
   │    vertical bone defects ≥3mm           │
   │                                          │
   │  Stage IV: Advanced periodontitis        │
   │  - CAL ≥5mm                             │
   │  - Bone loss extending to mid-third      │
   │    or beyond                              │
   │  - Tooth loss ≥5 teeth due to perio     │
   │  - Complexity: masticatory dysfunction,  │
   │    secondary occlusal trauma, bite       │
   │    collapse, drifting, flaring           │
   └──────────┬──────────────────────────────┘
              │
              ▼
   ┌─────────────────────────────────────────┐
   │  GRADING (Rate of Progression & Risk):   │
   │                                          │
   │  Grade A: Slow rate                      │
   │  - No bone loss over 5 years             │
   │  - Heavy biofilm, low destruction        │
   │  - Non-smoker, no diabetes               │
   │                                          │
   │  Grade B: Moderate rate                  │
   │  - Bone loss <2mm over 5 years           │
   │  - Destruction commensurate with biofilm │
   │  - Smoker <10/day, A1C <7%              │
   │                                          │
   │  Grade C: Rapid rate                     │
   │  - Bone loss ≥2mm over 5 years          │
   │  - Destruction exceeds biofilm levels    │
   │  - Smoker ≥10/day, A1C ≥7%             │
   └──────────┬──────────────────────────────┘
              │
              ▼
   ┌─────────────────────────────────────────┐
   │  TREATMENT PATHWAY:                      │
   │                                          │
   │  Stage I-II:                             │
   │  → Scaling and root planing (D4341/42)  │
   │  → Re-evaluation at 4-6 weeks           │
   │  → Perio maintenance every 3-4 months   │
   │    (D4910)                               │
   │  → Risk factor management (smoking      │
   │    cessation, diabetes control)          │
   │                                          │
   │  Stage III:                              │
   │  → SRP + possible surgical intervention │
   │  → Possible referral to periodontist    │
   │  → Adjunctive therapy (local            │
   │    antibiotics, laser)                   │
   │  → 3-month perio maintenance            │
   │                                          │
   │  Stage IV:                               │
   │  → Periodontist referral                │
   │  → Comprehensive rehabilitation plan    │
   │  → Possible extractions + replacement   │
   │  → Ongoing perio maintenance            │
   └─────────────────────────────────────────┘
```

---

## 7. Workflow 6 — Sleep Apnea Screening

### 7.1 Trigger
Any of the following flags the sleep apnea screening pathway:

- Patient reports snoring, witnessed apneas, or excessive daytime sleepiness.
- CBCT airway volume measurement below threshold (<10cc).
- BMI >30.
- Mallampati score III or IV.
- Large neck circumference (>17" male, >16" female).
- Patient medical history includes hypertension, type 2 diabetes, or atrial fibrillation (comorbidities associated with OSA).
- Scalloped tongue (observed in intraoral photos or clinical exam).

### 7.2 Screening Flow

```
Sleep Apnea Risk Flag Triggered
              │
              ▼
   ┌─────────────────────────────────────────┐
   │  STOP-BANG Questionnaire:                │
   │  (Administered by system or clinician)   │
   │                                          │
   │  S - Snoring: Loud snoring?             │
   │  T - Tired: Daytime fatigue/sleepiness? │
   │  O - Observed: Witnessed apneas?        │
   │  P - Pressure: Treated for high BP?     │
   │  B - BMI: >35?                          │
   │  A - Age: >50?                          │
   │  N - Neck: Circumference >40cm?        │
   │  G - Gender: Male?                      │
   │                                          │
   │  Score: 0-2 Low | 3-4 Intermediate |    │
   │         5-8 High                         │
   └──────────┬──────────────────────────────┘
              │
         ┌────┴──────────┐
    Score ≥3         Score <3
         │               │
         ▼               ▼
   ┌──────────────┐  ┌──────────────┐
   │  Discuss with │  │  Document    │
   │  patient:     │  │  low risk.   │
   │               │  │  Reassess at │
   │  "Based on    │  │  next visit  │
   │  several      │  │  if symptoms │
   │  factors from │  │  change.     │
   │  your health  │  └──────────────┘
   │  history and  │
   │  our exam,    │
   │  there are    │
   │  signs that   │
   │  you might    │
   │  benefit from │
   │  a sleep      │
   │  evaluation." │
   └──────┬───────┘
          │
          ▼
   ┌──────────────────────────────────┐
   │  PATHWAY OPTIONS:                 │
   │                                   │
   │  A) Refer for sleep study (PSG)  │
   │     → Generate referral letter   │
   │     → Include: STOP-BANG score,  │
   │       CBCT airway measurement,   │
   │       relevant medical history,  │
   │       clinical findings          │
   │                                   │
   │  B) Home sleep test (HST)        │
   │     → If practice provides HST   │
   │       devices, schedule fitting  │
   │     → If not, refer for HST     │
   │                                   │
   │  C) Patient declines             │
   │     → Document refusal           │
   │     → Educate on risks           │
   │     → Revisit at next visit      │
   └──────────────────────────────────┘
          │
          ▼ (if diagnosed with OSA)
   ┌──────────────────────────────────┐
   │  DENTAL TREATMENT OPTIONS:        │
   │                                   │
   │  □ Mandibular advancement device │
   │    (MAD) fabrication              │
   │    → D5999 or specific MAD codes │
   │    → Requires sleep physician Rx │
   │    → Digital impression (STL)    │
   │      for custom fabrication      │
   │                                   │
   │  □ Combination therapy           │
   │    (CPAP + oral appliance)       │
   │                                   │
   │  □ Follow-up sleep test with     │
   │    appliance in place to verify  │
   │    efficacy                       │
   │                                   │
   │  □ Ongoing monitoring:           │
   │    - Appliance adjustment visits │
   │    - Annual sleep study follow-up│
   │    - TMJ monitoring (MADs can    │
   │      cause TMJ changes)          │
   └──────────────────────────────────┘
```

---

## 8. Workflow 7 — Post-Treatment Follow-Up

### 8.1 Trigger
Any dental procedure is completed.

### 8.2 Follow-Up Protocol

```
Procedure Completed
         │
         ▼
   ┌─────────────────────────────────────────┐
   │  IMMEDIATELY POST-OP:                    │
   │                                          │
   │  □ Post-op instructions generated:       │
   │    - Procedure-specific                  │
   │    - Medication-aware (e.g., "Do NOT     │
   │      take aspirin" if patient is on      │
   │      warfarin and ibuprofen would        │
   │      compound bleeding risk)             │
   │    - Literacy-level appropriate           │
   │    - In patient's preferred language     │
   │  □ Sent via SMS + email + patient portal │
   │  □ Include: emergency contact number     │
   └──────────┬──────────────────────────────┘
              │
              ▼
   ┌─────────────────────────────────────────┐
   │  24 HOURS POST-OP (Automated check-in): │
   │                                          │
   │  Extraction / Surgical:                  │
   │  "Hi [Name], how are you feeling after  │
   │  your procedure yesterday? On a scale    │
   │  of 0-10, what is your pain level?"     │
   │                                          │
   │  Based on response:                      │
   │  Pain ≤4: "That's normal. Continue      │
   │   your medications as directed."         │
   │  Pain 5-7: "Let's make sure everything  │
   │   is healing well. [Specific guidance].  │
   │   If pain increases, please call us."    │
   │  Pain ≥8: "I'm sorry you're in that    │
   │   much pain. Let me connect you with     │
   │   [Provider] to discuss."                │
   │   → Escalate to provider                 │
   │                                          │
   │  Additional questions:                   │
   │  □ Any bleeding? (Expected: minimal)    │
   │  □ Any swelling? (Expected post-surg)   │
   │  □ Fever? (Potential infection sign)     │
   │  □ Difficulty opening mouth?             │
   │  □ Numbness that hasn't resolved?       │
   │    (>24 hrs → potential nerve issue)     │
   └──────────┬──────────────────────────────┘
              │
              ▼
   ┌─────────────────────────────────────────┐
   │  72 HOURS POST-OP:                       │
   │  (For surgical procedures only)          │
   │                                          │
   │  Brief check-in: pain trending down?     │
   │  If symptoms worsening → schedule        │
   │  follow-up appointment                   │
   │                                          │
   │  Dry socket screen (extractions):        │
   │  "Is the pain getting WORSE instead of   │
   │  better? Do you have a bad taste in      │
   │  your mouth?" → If yes, schedule         │
   │  same-day appointment                    │
   └──────────┬──────────────────────────────┘
              │
              ▼
   ┌─────────────────────────────────────────┐
   │  1 WEEK POST-OP:                         │
   │  (For implant placement, surgical endo,  │
   │   bone grafts, periodontal surgery)      │
   │                                          │
   │  "How is your healing going? Any         │
   │  concerns?" + specific questions per     │
   │  procedure type.                         │
   │                                          │
   │  Implant specific:                       │
   │  □ Any looseness or movement?           │
   │  □ Gum tissue healing over the site?    │
   │  □ Any discharge from the area?         │
   └──────────┬──────────────────────────────┘
              │
              ▼
   ┌─────────────────────────────────────────┐
   │  RESTORATION DELIVERY FOLLOW-UP:         │
   │  (Crown, bridge, denture, Invisalign)    │
   │                                          │
   │  24-48 hours after delivery:             │
   │  "How does your new [crown/bridge/       │
   │  denture] feel? Is your bite             │
   │  comfortable? Any sensitivity?"          │
   │                                          │
   │  High bite → schedule adjustment         │
   │  Sensitivity → monitor, reassess in      │
   │  1-2 weeks                               │
   │  Denture sore spot → schedule adjustment │
   └─────────────────────────────────────────┘
```

---

## 9. Workflow 8 — Recall and Recare

### 9.1 Recall Schedule Management

```
Patient Last Visit Completed
              │
              ▼
   ┌─────────────────────────────────────────┐
   │  DETERMINE RECALL INTERVAL:              │
   │                                          │
   │  Based on:                               │
   │  □ Periodontal status                   │
   │    - Healthy: 6 months (D1110 prophy)   │
   │    - Perio maintenance: 3-4 months      │
   │      (D4910)                             │
   │    - Active perio: per treatment plan    │
   │  □ Caries risk                          │
   │    - Low: 6 months                       │
   │    - Moderate: 6 months + fluoride       │
   │    - High: 3-4 months + fluoride         │
   │  □ Clinician override                   │
   │    - Any custom interval set by provider │
   │  □ Insurance frequency limitations      │
   │    - Some plans: 2 cleanings/year       │
   │    - Some plans: 1 every 6 months        │
   │    - System optimizes timing to maximize │
   │      insurance utilization               │
   └──────────┬──────────────────────────────┘
              │
              ▼
   ┌─────────────────────────────────────────┐
   │  PRE-SCHEDULING:                         │
   │                                          │
   │  Ideally, next recall is scheduled       │
   │  before the patient leaves the office.   │
   │                                          │
   │  If pre-scheduled: confirmation sequence │
   │  begins at -72 hours (Workflow 2)        │
   │                                          │
   │  If NOT pre-scheduled: outreach sequence │
   │  begins when recall is due               │
   └──────────┬──────────────────────────────┘
              │
              ▼
   ┌─────────────────────────────────────────┐
   │  RECALL OUTREACH SEQUENCE:               │
   │  (For patients without pre-scheduled     │
   │   appointments)                          │
   │                                          │
   │  Due date:                               │
   │  → SMS: "Hi [Name], it's time for your │
   │    cleaning at [Practice]. Tap here to   │
   │    book: [link]"                         │
   │                                          │
   │  Due + 2 weeks (if no response):         │
   │  → Email: Longer message with oral       │
   │    health tips + booking link            │
   │                                          │
   │  Due + 4 weeks (if no response):         │
   │  → Phone call: Conversational outreach  │
   │    "We noticed it's been a while since   │
   │    your last visit. Would you like to    │
   │    schedule?"                            │
   │                                          │
   │  Due + 8 weeks (if no response):         │
   │  → SMS: "We miss you at [Practice].     │
   │    Your oral health matters to us."      │
   │                                          │
   │  Due + 12 weeks (if no response):        │
   │  → Physical mailer (generated by system, │
   │    printed and mailed by vendor)         │
   │                                          │
   │  Due + 6 months (if no response):        │
   │  → Flag as "at risk of attrition"       │
   │  → Final outreach attempt with special   │
   │    messaging or offer                    │
   │                                          │
   │  Due + 12 months:                        │
   │  → Move to "inactive" with annual        │
   │    reactivation attempt                  │
   │                                          │
   │  At any point: patient responds →        │
   │  schedule immediately, reset sequence    │
   └─────────────────────────────────────────┘
```

---

## 10. Workflow 9 — Referral Management

### 10.1 Trigger
Clinician determines a patient needs specialist care (endodontist, periodontist, oral surgeon, orthodontist, sleep medicine, ENT, etc.).

### 10.2 Referral Flow

```
Referral Decision Made
              │
              ▼
   ┌─────────────────────────────────────────┐
   │  REFERRAL PACKAGE GENERATION:            │
   │                                          │
   │  The system automatically assembles:     │
   │                                          │
   │  □ Referral letter (AI-generated,       │
   │    clinician-reviewed):                  │
   │    - Patient demographics                │
   │    - Reason for referral                 │
   │    - Relevant medical history            │
   │    - Relevant dental history             │
   │    - Current medications                 │
   │    - Allergies                            │
   │    - Referring clinician's findings      │
   │    - Specific questions for specialist   │
   │                                          │
   │  □ Relevant imaging (DICOM files or     │
   │    high-res exports)                     │
   │                                          │
   │  □ Relevant clinical records            │
   │                                          │
   │  □ Insurance information                │
   └──────────┬──────────────────────────────┘
              │
              ▼
   ┌─────────────────────────────────────────┐
   │  SPECIALIST SELECTION:                   │
   │                                          │
   │  System suggests specialists based on:   │
   │  □ Practice's preferred referral list   │
   │  □ Patient's insurance network          │
   │  □ Proximity to patient                 │
   │  □ Specialty match (e.g., endodontist   │
   │    who handles retreatments vs.          │
   │    standard RCT)                         │
   │  □ Historical referral patterns         │
   │                                          │
   │  Clinician selects or overrides          │
   └──────────┬──────────────────────────────┘
              │
              ▼
   ┌─────────────────────────────────────────┐
   │  REFERRAL TRANSMISSION:                  │
   │                                          │
   │  □ Electronic: Secure message/fax to    │
   │    specialist office with full package   │
   │  □ Patient notification: "We've sent    │
   │    your referral to [Specialist].        │
   │    Their office will contact you to      │
   │    schedule, or you can call them at     │
   │    [number]."                            │
   │  □ If specialist office is also on the  │
   │    system: direct data sharing within    │
   │    the platform                          │
   └──────────┬──────────────────────────────┘
              │
              ▼
   ┌─────────────────────────────────────────┐
   │  TRACKING:                               │
   │                                          │
   │  □ 1 week: Has patient scheduled with   │
   │    specialist? If not, reminder to       │
   │    patient.                              │
   │  □ After specialist visit: Request      │
   │    consult report from specialist        │
   │  □ Integrate specialist findings into   │
   │    patient record                        │
   │  □ Schedule follow-up with referring     │
   │    dentist if needed                     │
   │  □ Close referral loop when treatment   │
   │    is complete                           │
   └─────────────────────────────────────────┘
```

---

## 11. Cross-Workflow Intelligence

The system's unique value is that these workflows don't operate in isolation. Cross-workflow intelligence emerges:

- **Triage → Clinical**: Emergency triage data informs the clinical visit — the dentist sees the patient's self-reported symptoms alongside imaging.
- **Imaging → Education**: Imaging findings are automatically translated into patient-facing explanations without the dentist having to explain from scratch.
- **Clinical → Insurance**: Treatment plans automatically generate predeterminations and coverage estimates.
- **Recall → Scheduling**: Recall intelligence feeds the scheduler's optimization engine.
- **Communications → Knowledge Base**: Every patient interaction trains the system's understanding of the practice.
- **Post-Op → Triage**: Post-op check-in responses that indicate complications are automatically routed to the triage agent.
- **Referral → Records**: When a patient returns from a specialist, the system proactively requests the consult report.

This interconnection is what no current dental software achieves. Each module learns from and enhances the others.
