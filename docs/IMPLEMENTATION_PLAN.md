# Dental Insurance Verification Platform - Implementation Plan

## Project Overview

This document outlines a comprehensive 20-step implementation plan for building an automated dental insurance verification platform. The platform will evolve from a secure local MVP to a commercial-grade SaaS solution capable of handling complex payer portals.

**Primary Goal**: Reduce manual verification time from 12-15 minutes per patient to under 1 minute while capturing granular benefit details that standard EDI transactions miss.

**Architecture Philosophy**: Hybrid Data Acquisition Model combining EDI 270/271 API transactions for speed with advanced browser automation for depth.

---

## Phase 1: Foundation & Compliance (Steps 1-4)

### Step 1: Legal Framework & Business Associate Agreement

**Objective**: Establish the legal foundation for handling Protected Health Information (PHI).

**Deliverables**:
- Draft and execute Business Associate Agreement (BAA) between development entity and dental practice
- Document permitted uses and disclosures for PHI
- Define breach notification protocols (10-15 day window per Texas HB 300)
- Establish subcontractor liability chain for any third-party services

**Key Requirements**:
- BAA must explicitly permit use of PHI for "proper management and administration"
- Include provisions for downstream agents (AWS, clearinghouses, API providers)
- Define financial responsibility for breach notification costs

**Acceptance Criteria**:
- [ ] Signed BAA on file
- [ ] Subcontractor agreements documented
- [ ] Breach response procedure documented

---

### Step 2: Development Environment Security Setup

**Objective**: Configure a HIPAA-compliant development environment.

**Deliverables**:
- Encrypted development workstation configuration
- Secure credential management system
- Audit logging infrastructure
- Development security policies

**Technical Implementation**:
```
Security Stack:
├── Full-disk encryption (BitLocker/FileVault)
├── Python keyring library for credential storage
├── Git-crypt for repository secrets
└── Pre-commit hooks for PHI detection
```

**Key Requirements**:
- All development machines must use full-disk encryption
- No PHI in source control (use environment variables/secure vaults)
- Implement `.gitignore` patterns for sensitive files
- Configure pre-commit hooks to scan for potential PHI leaks

**Acceptance Criteria**:
- [ ] Encrypted development environment verified
- [ ] Keyring integration tested
- [ ] Pre-commit hooks preventing sensitive data commits
- [ ] Security checklist completed and documented

---

### Step 3: Project Structure & Core Dependencies

**Objective**: Establish the foundational project architecture and dependency management.

**Deliverables**:
- Python project structure following best practices
- Dependency management with version pinning
- Configuration management system
- Logging infrastructure

**Project Structure**:
```
dental-assistant/
├── src/
│   ├── __init__.py
│   ├── main.py
│   ├── config/
│   │   ├── __init__.py
│   │   ├── settings.py
│   │   └── constants.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── encryption.py
│   │   └── audit.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── patient.py
│   │   ├── insurance.py
│   │   ├── verification.py
│   │   └── benefits.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── edi/
│   │   ├── scraping/
│   │   └── pms/
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── main_window.py
│   │   └── widgets/
│   └── utils/
│       ├── __init__.py
│       ├── parsing.py
│       └── validators.py
├── tests/
├── docs/
├── scripts/
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml
└── README.md
```

**Core Dependencies**:
```
# requirements.txt
PySide6>=6.5.0           # Qt GUI framework
pysqlcipher3>=1.2.0      # Encrypted SQLite
playwright>=1.40.0        # Browser automation
keyring>=24.0.0          # Secure credential storage
httpx>=0.25.0            # Async HTTP client
pydantic>=2.5.0          # Data validation
python-dotenv>=1.0.0     # Environment configuration
structlog>=23.2.0        # Structured logging
cryptography>=41.0.0     # Encryption utilities
pyotp>=2.9.0             # TOTP for MFA automation
```

**Acceptance Criteria**:
- [ ] Project structure created
- [ ] Virtual environment configured
- [ ] All dependencies installed and tested
- [ ] Basic logging operational

---

### Step 4: Encrypted Database Schema Design

**Objective**: Design and implement the SQLite database with SQLCipher encryption for secure PHI storage.

**Deliverables**:
- Complete database schema for dental benefits
- SQLCipher integration with AES-256 encryption
- Migration system for schema updates
- Database access layer with audit logging

**Schema Design**:

```sql
-- Core Tables

CREATE TABLE patients (
    id TEXT PRIMARY KEY,  -- UUID
    external_id TEXT,     -- PMS patient ID
    first_name_encrypted BLOB NOT NULL,
    last_name_encrypted BLOB NOT NULL,
    dob_encrypted BLOB NOT NULL,
    ssn_last_four_encrypted BLOB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE insurance_plans (
    id TEXT PRIMARY KEY,
    patient_id TEXT NOT NULL REFERENCES patients(id),
    payer_id TEXT NOT NULL REFERENCES payers(id),
    subscriber_id_encrypted BLOB NOT NULL,
    group_number_encrypted BLOB,
    relationship TEXT CHECK(relationship IN ('self', 'spouse', 'child', 'other')),
    is_primary BOOLEAN DEFAULT TRUE,
    effective_date DATE,
    termination_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id)
);

CREATE TABLE payers (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    payer_id_edi TEXT,        -- EDI payer identifier
    portal_url TEXT,
    verification_method TEXT CHECK(verification_method IN ('edi', 'scrape', 'hybrid', 'manual')),
    edi_reliability_score INTEGER DEFAULT 50,  -- 0-100
    requires_mfa BOOLEAN DEFAULT FALSE,
    mfa_type TEXT CHECK(mfa_type IN ('totp', 'email', 'sms', 'none')),
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE verifications (
    id TEXT PRIMARY KEY,
    patient_id TEXT NOT NULL,
    insurance_plan_id TEXT NOT NULL,
    verification_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status TEXT CHECK(status IN ('pending', 'verified', 'partial', 'inactive', 'error')),
    source TEXT CHECK(source IN ('edi', 'scraper', 'manual', 'hybrid')),
    eligibility_status TEXT CHECK(eligibility_status IN ('active', 'inactive', 'unknown')),
    coverage_effective_date DATE,
    coverage_termination_date DATE,
    raw_response_encrypted BLOB,  -- Store raw EDI/HTML for audit
    error_message TEXT,
    verified_by TEXT,  -- User or 'system'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id),
    FOREIGN KEY (insurance_plan_id) REFERENCES insurance_plans(id)
);

CREATE TABLE benefits (
    id TEXT PRIMARY KEY,
    verification_id TEXT NOT NULL,
    plan_year_start DATE,
    plan_year_end DATE,

    -- Deductibles
    deductible_individual_total DECIMAL(10,2),
    deductible_individual_remaining DECIMAL(10,2),
    deductible_individual_met DECIMAL(10,2),
    deductible_family_total DECIMAL(10,2),
    deductible_family_remaining DECIMAL(10,2),
    deductible_applies_to_preventive BOOLEAN DEFAULT FALSE,

    -- Maximums
    annual_max_total DECIMAL(10,2),
    annual_max_remaining DECIMAL(10,2),
    annual_max_used DECIMAL(10,2),

    -- Orthodontic Benefits
    ortho_lifetime_max DECIMAL(10,2),
    ortho_lifetime_remaining DECIMAL(10,2),
    ortho_coverage_percent INTEGER,
    ortho_age_limit INTEGER,

    -- Coverage Percentages by Category
    coverage_preventive INTEGER,      -- D0100-D1999
    coverage_basic INTEGER,           -- D2000-D2999
    coverage_major INTEGER,           -- D5000-D6999
    coverage_periodontics INTEGER,    -- D4000-D4999
    coverage_endodontics INTEGER,     -- D3000-D3999
    coverage_oral_surgery INTEGER,    -- D7000-D7999
    coverage_implants INTEGER,

    -- Important Clauses
    missing_tooth_clause BOOLEAN,
    waiting_period_basic_months INTEGER,
    waiting_period_major_months INTEGER,
    waiting_period_ortho_months INTEGER,

    -- Network Information
    in_network BOOLEAN,
    ppo_fee_schedule TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (verification_id) REFERENCES verifications(id)
);

CREATE TABLE benefit_limitations (
    id TEXT PRIMARY KEY,
    benefit_id TEXT NOT NULL,
    category TEXT NOT NULL,          -- 'prophy', 'fmx', 'bwx', 'fluoride', 'sealants', 'srp', 'crowns', 'perio_maint'
    cdt_code_pattern TEXT,           -- e.g., 'D0120', 'D1110', 'D4341-D4342'
    frequency_rule TEXT,             -- e.g., '2 per calendar year', '1 per 60 months'
    frequency_months INTEGER,        -- Normalized to months for calculation
    frequency_count INTEGER,         -- Number allowed in frequency period
    age_limit_min INTEGER,
    age_limit_max INTEGER,
    tooth_specific BOOLEAN DEFAULT FALSE,
    last_service_date DATE,
    next_eligible_date DATE,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (benefit_id) REFERENCES benefits(id)
);

CREATE TABLE service_history (
    id TEXT PRIMARY KEY,
    patient_id TEXT NOT NULL,
    insurance_plan_id TEXT NOT NULL,
    cdt_code TEXT NOT NULL,
    service_date DATE NOT NULL,
    tooth_number TEXT,
    quadrant TEXT,
    provider_name TEXT,
    claim_status TEXT,
    source TEXT CHECK(source IN ('edi', 'scraper', 'manual', 'pms')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id),
    FOREIGN KEY (insurance_plan_id) REFERENCES insurance_plans(id)
);

-- Audit & Compliance Tables

CREATE TABLE audit_log (
    id TEXT PRIMARY KEY,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    user_id TEXT,
    action TEXT NOT NULL,           -- 'view', 'verify', 'export', 'login', 'scrape'
    resource_type TEXT,             -- 'patient', 'verification', 'benefit'
    resource_id TEXT,
    ip_address TEXT,
    details_encrypted BLOB,         -- JSON with additional context
    success BOOLEAN DEFAULT TRUE
);

CREATE TABLE portal_credentials (
    id TEXT PRIMARY KEY,
    payer_id TEXT NOT NULL,
    username_encrypted BLOB NOT NULL,
    -- Password stored in OS keyring, not database
    totp_secret_encrypted BLOB,     -- For TOTP MFA automation
    last_login TIMESTAMP,
    login_failures INTEGER DEFAULT 0,
    is_locked BOOLEAN DEFAULT FALSE,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (payer_id) REFERENCES payers(id)
);

CREATE TABLE scraper_sessions (
    id TEXT PRIMARY KEY,
    payer_id TEXT NOT NULL,
    session_start TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    session_end TIMESTAMP,
    status TEXT CHECK(status IN ('active', 'completed', 'failed', 'timeout')),
    verifications_attempted INTEGER DEFAULT 0,
    verifications_successful INTEGER DEFAULT 0,
    error_log TEXT,
    cookies_path TEXT,              -- Path to persistent browser context
    FOREIGN KEY (payer_id) REFERENCES payers(id)
);

-- Indexes for Performance

CREATE INDEX idx_patients_external_id ON patients(external_id);
CREATE INDEX idx_verifications_patient ON verifications(patient_id);
CREATE INDEX idx_verifications_date ON verifications(verification_date);
CREATE INDEX idx_verifications_status ON verifications(status);
CREATE INDEX idx_benefits_verification ON benefits(verification_id);
CREATE INDEX idx_limitations_benefit ON benefit_limitations(benefit_id);
CREATE INDEX idx_service_history_patient ON service_history(patient_id);
CREATE INDEX idx_audit_timestamp ON audit_log(timestamp);
CREATE INDEX idx_audit_resource ON audit_log(resource_type, resource_id);
```

**Acceptance Criteria**:
- [ ] Schema implemented with SQLCipher
- [ ] Encryption/decryption functions working
- [ ] Migration system operational
- [ ] Audit logging capturing all PHI access

---

## Phase 2: EDI Integration Layer (Steps 5-7)

### Step 5: Clearinghouse API Integration

**Objective**: Implement connection to EDI clearinghouse for 270/271 eligibility transactions.

**Deliverables**:
- Clearinghouse API client (DentalXChange or similar)
- Request/response handling for eligibility checks
- Error handling and retry logic
- Rate limiting compliance

**Recommended Provider**: DentalXChange XConnect API
- REST/JSON wrapper over EDI infrastructure
- Dental-specific with good coverage
- Reasonable pricing for small practices

**Implementation Architecture**:
```python
# services/edi/clearinghouse.py

class EDIClient:
    """
    Handles communication with EDI clearinghouse for 270/271 transactions.
    """

    async def check_eligibility(
        self,
        subscriber_id: str,
        patient_dob: date,
        patient_first_name: str,
        patient_last_name: str,
        payer_id: str,
        provider_npi: str,
        service_date: date = None
    ) -> EligibilityResponse:
        """
        Submit 270 eligibility inquiry and return parsed 271 response.
        """
        pass

    async def batch_check_eligibility(
        self,
        requests: list[EligibilityRequest]
    ) -> list[EligibilityResponse]:
        """
        Process multiple eligibility checks efficiently.
        """
        pass
```

**Key Service Type Codes to Parse**:
| Code | Description | Priority |
|------|-------------|----------|
| 35 | Dental Care (General) | High |
| 23 | Diagnostic | High |
| 24 | Periodontics | High |
| 25 | Restorative | High |
| 26 | Endodontics | Medium |
| 27 | Prosthodontics | Medium |
| 36 | Orthodontics | Medium |

**Acceptance Criteria**:
- [ ] API authentication working
- [ ] Single eligibility check functional
- [ ] Batch processing implemented
- [ ] Rate limiting respected
- [ ] Error responses handled gracefully

---

### Step 6: EDI 271 Response Parser

**Objective**: Build a dental-specific parser for 271 eligibility responses that extracts maximum benefit detail.

**Deliverables**:
- Complete 271 segment parser
- Dental-specific benefit extraction
- Handling of MSG segments for hidden limitations
- Structured output mapping to database schema

**Critical Parsing Logic**:

```python
# services/edi/parser.py

class Dental271Parser:
    """
    Parses EDI 271 responses with dental-specific logic.
    """

    # EB01 Eligibility/Benefit Information Codes
    COVERAGE_CODES = {
        '1': 'active_coverage',
        '6': 'inactive',
        'I': 'non_covered',
        'C': 'deductible',
        'G': 'out_of_pocket_max',
        'F': 'limitations',
        'B': 'co_payment',
        'A': 'co_insurance'
    }

    # Service Type Codes for Dental
    DENTAL_SERVICE_TYPES = {
        '35': 'dental_general',
        '23': 'diagnostic',
        '24': 'periodontics',
        '25': 'restorative',
        '26': 'endodontics',
        '27': 'prosthodontics',
        '36': 'orthodontics',
        '37': 'dental_accident',
        '38': 'dental_crowns'
    }

    def parse_response(self, raw_271: str) -> ParsedEligibility:
        """
        Parse complete 271 response into structured format.
        """
        pass

    def extract_remaining_benefits(self, eb_segments: list) -> dict:
        """
        Extract remaining dollar amounts from EB07 fields.
        Critical for annual max remaining calculation.
        """
        pass

    def parse_msg_segments(self, msg_segments: list) -> list[str]:
        """
        Extract free-text limitations often hidden in MSG segments.
        Look for: 'WAITING PERIOD', 'MISSING TOOTH', 'FREQUENCY'
        """
        pass

    def detect_missing_tooth_clause(self, segments: list) -> bool:
        """
        Scan for missing tooth clause indicators.
        """
        keywords = [
            'missing tooth',
            'prosthetic replacement',
            'teeth missing prior',
            'pre-existing condition'
        ]
        pass
```

**Acceptance Criteria**:
- [ ] All EB segments correctly parsed
- [ ] Dollar amounts extracted accurately
- [ ] Free-text limitations captured
- [ ] Missing tooth clause detected
- [ ] Waiting periods identified
- [ ] Test suite with sample 271s passing

---

### Step 7: EDI Reliability Scoring & Fallback Logic

**Objective**: Implement intelligence to determine when EDI data is sufficient vs. when scraping is needed.

**Deliverables**:
- Payer reliability scoring system
- Completeness assessment for EDI responses
- Automatic fallback triggering to scraper
- Historical accuracy tracking

**Scoring Algorithm**:

```python
# services/edi/reliability.py

class EDIReliabilityScorer:
    """
    Determines if EDI response contains sufficient detail
    or if scraping fallback is needed.
    """

    # Weights for completeness scoring
    FIELD_WEIGHTS = {
        'eligibility_status': 20,        # Must have
        'annual_max_total': 15,
        'annual_max_remaining': 15,      # Critical
        'deductible_remaining': 10,
        'coverage_percentages': 15,
        'frequency_limitations': 15,     # Often missing
        'service_history': 10            # Rarely in EDI
    }

    def score_response(self, parsed: ParsedEligibility) -> int:
        """
        Returns 0-100 completeness score.
        Below 70 triggers scraping fallback.
        """
        pass

    def update_payer_reliability(
        self,
        payer_id: str,
        response_score: int
    ) -> None:
        """
        Track historical reliability by payer to optimize routing.
        """
        pass

    def get_verification_strategy(
        self,
        payer_id: str
    ) -> VerificationStrategy:
        """
        Returns: 'edi_only', 'scrape_only', or 'edi_then_scrape'
        based on historical payer reliability.
        """
        pass
```

**Acceptance Criteria**:
- [ ] Scoring algorithm implemented
- [ ] Fallback logic triggering correctly
- [ ] Payer reliability tracking functional
- [ ] Strategy selection optimizing verification time

---

## Phase 3: Browser Automation Engine (Steps 8-12)

### Step 8: Playwright Stealth Infrastructure

**Objective**: Build the anti-detection browser automation framework capable of bypassing WAFs.

**Deliverables**:
- Playwright setup with stealth plugins
- Browser fingerprint management
- Persistent context handling for session reuse
- Detection evasion for Akamai, Imperva, Shape Security

**Technical Stack**:
```
Browser Automation:
├── playwright (Microsoft)
├── playwright-stealth (anti-detection patches)
├── Browser contexts with persistent storage
└── Residential proxy integration (future)
```

**Implementation**:

```python
# services/scraping/browser.py

from playwright.async_api import async_playwright
from playwright_stealth import stealth_async

class StealthBrowser:
    """
    Manages stealth browser instances for portal scraping.
    """

    def __init__(self, user_data_dir: Path):
        self.user_data_dir = user_data_dir
        self.browser = None
        self.context = None

    async def launch(self, headless: bool = True) -> None:
        """
        Launch browser with stealth configuration.
        """
        self.playwright = await async_playwright().start()

        self.browser = await self.playwright.chromium.launch(
            headless=headless,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--no-sandbox'
            ]
        )

        # Persistent context for cookie/session reuse
        self.context = await self.browser.new_context(
            user_agent=self._get_realistic_user_agent(),
            viewport={'width': 1920, 'height': 1080'},
            locale='en-US',
            timezone_id='America/Chicago',
            storage_state=self._get_storage_state_path()
        )

        # Apply stealth patches
        page = await self.context.new_page()
        await stealth_async(page)

        return page

    async def save_session(self) -> None:
        """
        Persist cookies and local storage for future sessions.
        """
        await self.context.storage_state(
            path=self._get_storage_state_path()
        )

    def _get_realistic_user_agent(self) -> str:
        """
        Return current Chrome user agent string.
        """
        return (
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
            'AppleWebKit/537.36 (KHTML, like Gecko) '
            'Chrome/120.0.0.0 Safari/537.36'
        )
```

**Anti-Detection Measures**:
1. **Navigator patching**: Hide `webdriver` property
2. **WebGL spoofing**: Randomize GPU fingerprint
3. **Canvas fingerprint**: Add noise to canvas operations
4. **Plugin/MIME arrays**: Populate with realistic values
5. **Language/timezone**: Match expected locale

**Acceptance Criteria**:
- [ ] Browser launches with stealth config
- [ ] Passes bot detection tests (bot.sannysoft.com)
- [ ] Session persistence working
- [ ] Context isolation between payers

---

### Step 9: MFA Automation System

**Objective**: Implement automated handling of Multi-Factor Authentication across different methods.

**Deliverables**:
- TOTP code generation from stored secrets
- Email MFA code extraction via IMAP
- SMS handling strategy (manual fallback)
- Graceful degradation for unsupported MFA

**Implementation**:

```python
# services/scraping/mfa.py

import pyotp
import imaplib
import email
import re
from datetime import datetime, timedelta

class MFAHandler:
    """
    Handles various MFA methods for portal authentication.
    """

    async def handle_mfa(
        self,
        payer_id: str,
        mfa_type: str,
        page: Page
    ) -> bool:
        """
        Route to appropriate MFA handler.
        Returns True if MFA completed successfully.
        """
        handlers = {
            'totp': self._handle_totp,
            'email': self._handle_email_mfa,
            'sms': self._handle_sms_mfa
        }

        handler = handlers.get(mfa_type)
        if handler:
            return await handler(payer_id, page)
        return False

    async def _handle_totp(self, payer_id: str, page: Page) -> bool:
        """
        Generate and enter TOTP code.
        """
        # Retrieve encrypted TOTP secret from database
        secret = await self._get_totp_secret(payer_id)

        # Generate current code
        totp = pyotp.TOTP(secret)
        code = totp.now()

        # Enter code (selector varies by portal)
        await page.fill('[data-testid="mfa-code"]', code)
        await page.click('[data-testid="mfa-submit"]')

        return True

    async def _handle_email_mfa(self, payer_id: str, page: Page) -> bool:
        """
        Poll email inbox for MFA code.
        """
        email_config = await self._get_email_config()

        # Connect to IMAP
        mail = imaplib.IMAP4_SSL(email_config['server'])
        mail.login(email_config['username'], email_config['password'])
        mail.select('inbox')

        # Search for recent verification emails
        since_date = (datetime.now() - timedelta(minutes=5)).strftime('%d-%b-%Y')
        _, messages = mail.search(None, f'(SINCE {since_date} SUBJECT "verification code")')

        if messages[0]:
            # Get most recent email
            latest_id = messages[0].split()[-1]
            _, msg_data = mail.fetch(latest_id, '(RFC822)')
            email_body = email.message_from_bytes(msg_data[0][1])

            # Extract code with regex
            body_text = self._get_email_body(email_body)
            code_match = re.search(r'\b(\d{6})\b', body_text)

            if code_match:
                code = code_match.group(1)
                await page.fill('[name="otp"]', code)
                return True

        return False

    async def _handle_sms_mfa(self, payer_id: str, page: Page) -> bool:
        """
        SMS MFA requires manual intervention.
        Pause and prompt user.
        """
        # Emit signal to UI for manual code entry
        raise MFAManualInterventionRequired(
            "SMS MFA code required. Please enter the code."
        )
```

**TOTP Setup Workflow**:
1. User logs into portal manually
2. Navigates to MFA setup, selects "Authenticator App"
3. **Instead of scanning QR**, clicks "Can't scan? Enter manually"
4. Copies the secret key (e.g., `JBSWY3DPEHPK3PXP`)
5. Enters secret into dental assistant app
6. App stores encrypted secret and generates codes automatically

**Acceptance Criteria**:
- [ ] TOTP generation matching Google Authenticator
- [ ] Email polling and parsing working
- [ ] Manual intervention flow for SMS
- [ ] Timeout handling for MFA screens

---

### Step 10: Portal-Specific Scraper Modules

**Objective**: Build scraper modules for the highest-priority payer portals.

**Deliverables**:
- Base scraper class with common functionality
- Delta Dental scraper (high priority)
- MetLife scraper
- United Concordia scraper
- Cigna scraper
- CAPTCHA solving integration

**Architecture**:

```python
# services/scraping/base.py

from abc import ABC, abstractmethod

class BasePortalScraper(ABC):
    """
    Base class for all payer portal scrapers.
    """

    def __init__(self, browser: StealthBrowser, mfa_handler: MFAHandler):
        self.browser = browser
        self.mfa_handler = mfa_handler
        self.page = None

    @abstractmethod
    async def login(self) -> bool:
        """Portal-specific login flow."""
        pass

    @abstractmethod
    async def search_member(
        self,
        subscriber_id: str,
        patient_dob: date,
        patient_name: str
    ) -> bool:
        """Navigate to member's benefit page."""
        pass

    @abstractmethod
    async def extract_benefits(self) -> ScrapedBenefits:
        """Extract all available benefit information."""
        pass

    @abstractmethod
    async def extract_service_history(self) -> list[ServiceRecord]:
        """Extract procedure history if available."""
        pass

    async def verify_member(
        self,
        subscriber_id: str,
        patient_dob: date,
        patient_name: str
    ) -> VerificationResult:
        """
        Complete verification workflow.
        """
        try:
            if not await self.login():
                return VerificationResult(status='login_failed')

            if not await self.search_member(subscriber_id, patient_dob, patient_name):
                return VerificationResult(status='member_not_found')

            benefits = await self.extract_benefits()
            history = await self.extract_service_history()

            return VerificationResult(
                status='verified',
                benefits=benefits,
                service_history=history
            )
        except CaptchaDetected:
            return await self._handle_captcha()
        except Exception as e:
            return VerificationResult(status='error', error=str(e))
```

**Delta Dental Scraper Example**:

```python
# services/scraping/portals/delta_dental.py

class DeltaDentalScraper(BasePortalScraper):
    """
    Scraper for Delta Dental provider portals.
    Handles rigorous CAPTCHA challenges.
    """

    PORTAL_URL = "https://www.deltadental.com/providers"

    async def login(self) -> bool:
        self.page = await self.browser.launch()
        await self.page.goto(self.PORTAL_URL)

        # Check for existing session
        if await self._is_logged_in():
            return True

        # Get credentials from secure storage
        creds = await self._get_credentials('delta_dental')

        await self.page.fill('#username', creds.username)
        await self.page.fill('#password', creds.password)
        await self.page.click('#loginButton')

        # Handle MFA if triggered
        if await self._mfa_required():
            await self.mfa_handler.handle_mfa('delta_dental', 'totp', self.page)

        # Handle CAPTCHA if triggered
        if await self._captcha_detected():
            await self._solve_captcha()

        return await self._is_logged_in()

    async def extract_benefits(self) -> ScrapedBenefits:
        """
        Extract benefits from Delta Dental portal.
        Uses resilient text-based selectors.
        """
        benefits = ScrapedBenefits()

        # Navigate to benefits summary
        await self.page.click('text=Benefits Summary')
        await self.page.wait_for_load_state('networkidle')

        # Extract annual maximum
        max_element = await self.page.query_selector(
            'text=Annual Maximum >> xpath=../following-sibling::*'
        )
        if max_element:
            benefits.annual_max_total = await self._parse_currency(
                await max_element.text_content()
            )

        # Extract remaining benefits
        remaining_element = await self.page.query_selector(
            'text=Remaining Benefits >> xpath=../following-sibling::*'
        )
        if remaining_element:
            benefits.annual_max_remaining = await self._parse_currency(
                await remaining_element.text_content()
            )

        # Extract coverage percentages by category
        benefits.coverage_preventive = await self._extract_coverage('Preventive')
        benefits.coverage_basic = await self._extract_coverage('Basic')
        benefits.coverage_major = await self._extract_coverage('Major')

        # Check for missing tooth clause
        page_text = await self.page.content()
        benefits.missing_tooth_clause = 'missing tooth' in page_text.lower()

        # Extract frequency limitations
        benefits.limitations = await self._extract_limitations()

        return benefits

    async def _solve_captcha(self) -> None:
        """
        Integrate with CAPTCHA solving service.
        """
        site_key = await self.page.eval_on_selector(
            '.g-recaptcha',
            'el => el.getAttribute("data-sitekey")'
        )

        # Send to solving service (e.g., 2Captcha)
        solver = CaptchaSolver(api_key=config.CAPTCHA_API_KEY)
        solution = await solver.solve_recaptcha(
            site_key=site_key,
            page_url=self.page.url
        )

        # Inject solution
        await self.page.evaluate(
            f'document.getElementById("g-recaptcha-response").innerHTML = "{solution}"'
        )
        await self.page.click('#captcha-submit')
```

**Acceptance Criteria**:
- [ ] Delta Dental scraper functional
- [ ] MetLife scraper functional
- [ ] United Concordia scraper functional
- [ ] CAPTCHA solving integrated
- [ ] All scrapers extract: eligibility, maximums, deductibles, coverage %, limitations
- [ ] Service history extraction where available

---

### Step 11: Scraper Orchestration & Queue Management

**Objective**: Build the system that manages parallel scraping operations efficiently.

**Deliverables**:
- Async task queue for scraping jobs
- Concurrency management (respect rate limits)
- Session pooling for each payer
- Retry logic with exponential backoff
- Progress tracking and cancellation

**Implementation**:

```python
# services/scraping/orchestrator.py

import asyncio
from dataclasses import dataclass
from typing import Callable

@dataclass
class ScrapingJob:
    id: str
    patient_id: str
    payer_id: str
    subscriber_id: str
    patient_dob: date
    patient_name: str
    priority: int = 0
    retries: int = 0
    max_retries: int = 3

class ScrapingOrchestrator:
    """
    Manages parallel scraping operations with rate limiting.
    """

    # Concurrency limits per payer (respect their servers)
    PAYER_CONCURRENCY = {
        'delta_dental': 2,
        'metlife': 3,
        'united_concordia': 2,
        'cigna': 3,
        'default': 2
    }

    def __init__(self):
        self.queues: dict[str, asyncio.Queue] = {}
        self.workers: dict[str, list[asyncio.Task]] = {}
        self.results: dict[str, VerificationResult] = {}
        self.progress_callback: Callable = None

    async def enqueue_batch(self, jobs: list[ScrapingJob]) -> None:
        """
        Add multiple jobs to appropriate payer queues.
        """
        for job in jobs:
            payer_id = job.payer_id
            if payer_id not in self.queues:
                self.queues[payer_id] = asyncio.Queue()
                await self._start_workers(payer_id)

            await self.queues[payer_id].put(job)

    async def _start_workers(self, payer_id: str) -> None:
        """
        Start worker tasks for a payer queue.
        """
        concurrency = self.PAYER_CONCURRENCY.get(
            payer_id,
            self.PAYER_CONCURRENCY['default']
        )

        self.workers[payer_id] = [
            asyncio.create_task(self._worker(payer_id, i))
            for i in range(concurrency)
        ]

    async def _worker(self, payer_id: str, worker_id: int) -> None:
        """
        Process jobs from queue.
        """
        scraper = self._get_scraper(payer_id)

        while True:
            job = await self.queues[payer_id].get()

            try:
                result = await scraper.verify_member(
                    job.subscriber_id,
                    job.patient_dob,
                    job.patient_name
                )

                self.results[job.id] = result

                if self.progress_callback:
                    self.progress_callback(job.id, result.status)

            except Exception as e:
                if job.retries < job.max_retries:
                    job.retries += 1
                    await asyncio.sleep(2 ** job.retries)  # Exponential backoff
                    await self.queues[payer_id].put(job)
                else:
                    self.results[job.id] = VerificationResult(
                        status='error',
                        error=str(e)
                    )
            finally:
                self.queues[payer_id].task_done()

    async def wait_for_completion(self) -> dict[str, VerificationResult]:
        """
        Wait for all queued jobs to complete.
        """
        for queue in self.queues.values():
            await queue.join()
        return self.results
```

**Acceptance Criteria**:
- [ ] Jobs queue by payer
- [ ] Concurrent workers respect limits
- [ ] Retry logic functional
- [ ] Progress callbacks firing
- [ ] Graceful shutdown on cancellation

---

### Step 12: Raw Data Storage & Audit Trail

**Objective**: Implement storage of raw responses for compliance auditing and debugging.

**Deliverables**:
- Encrypted storage of raw EDI responses
- Encrypted storage of scraped HTML
- Retrieval system for audit queries
- Data retention policy enforcement

**Implementation**:

```python
# services/audit/raw_storage.py

class RawResponseStorage:
    """
    Stores raw verification responses for audit compliance.
    """

    def __init__(self, db: Database, encryption: EncryptionService):
        self.db = db
        self.encryption = encryption

    async def store_edi_response(
        self,
        verification_id: str,
        raw_271: str
    ) -> None:
        """
        Store encrypted EDI 271 response.
        """
        encrypted = self.encryption.encrypt(raw_271.encode())

        await self.db.execute(
            """
            UPDATE verifications
            SET raw_response_encrypted = ?
            WHERE id = ?
            """,
            (encrypted, verification_id)
        )

    async def store_scraped_html(
        self,
        verification_id: str,
        html_content: str,
        screenshot: bytes = None
    ) -> None:
        """
        Store encrypted HTML snapshot and optional screenshot.
        """
        payload = {
            'html': html_content,
            'screenshot_b64': base64.b64encode(screenshot).decode() if screenshot else None,
            'captured_at': datetime.utcnow().isoformat()
        }

        encrypted = self.encryption.encrypt(
            json.dumps(payload).encode()
        )

        await self.db.execute(
            """
            UPDATE verifications
            SET raw_response_encrypted = ?
            WHERE id = ?
            """,
            (encrypted, verification_id)
        )

    async def retrieve_for_audit(
        self,
        verification_id: str
    ) -> dict:
        """
        Retrieve and decrypt raw response for audit review.
        Logs access in audit trail.
        """
        await self._log_audit_access(verification_id)

        row = await self.db.fetchone(
            "SELECT raw_response_encrypted FROM verifications WHERE id = ?",
            (verification_id,)
        )

        if row and row['raw_response_encrypted']:
            decrypted = self.encryption.decrypt(row['raw_response_encrypted'])
            return json.loads(decrypted)

        return None
```

**Acceptance Criteria**:
- [ ] Raw EDI responses stored encrypted
- [ ] Raw HTML snapshots stored encrypted
- [ ] Screenshots captured on scrape
- [ ] Audit access logging functional
- [ ] Retrieval working for debugging

---

## Phase 4: Desktop Application (Steps 13-15)

### Step 13: PySide6 Main Application Shell

**Objective**: Build the desktop application framework with proper threading for background operations.

**Deliverables**:
- Main window with navigation
- Thread-safe architecture for scraping
- System tray integration
- Settings management UI

**Application Architecture**:

```python
# ui/main_window.py

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QStackedWidget, QListWidget, QStatusBar, QSystemTrayIcon
)
from PySide6.QtCore import QThread, Signal

class VerificationWorker(QThread):
    """
    Background worker for running verifications.
    Keeps UI responsive during long operations.
    """
    progress = Signal(str, str)  # job_id, status
    completed = Signal(dict)     # results
    error = Signal(str)          # error message

    def __init__(self, orchestrator: ScrapingOrchestrator, jobs: list):
        super().__init__()
        self.orchestrator = orchestrator
        self.jobs = jobs

    def run(self):
        """Execute verifications in background thread."""
        import asyncio

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

        try:
            self.orchestrator.progress_callback = self._emit_progress

            loop.run_until_complete(
                self.orchestrator.enqueue_batch(self.jobs)
            )

            results = loop.run_until_complete(
                self.orchestrator.wait_for_completion()
            )

            self.completed.emit(results)
        except Exception as e:
            self.error.emit(str(e))
        finally:
            loop.close()

    def _emit_progress(self, job_id: str, status: str):
        self.progress.emit(job_id, status)


class MainWindow(QMainWindow):
    """
    Main application window.
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Dental Insurance Verification Assistant")
        self.setMinimumSize(1200, 800)

        self._setup_ui()
        self._setup_tray()
        self._load_settings()

    def _setup_ui(self):
        """Initialize UI components."""
        central = QWidget()
        self.setCentralWidget(central)

        layout = QHBoxLayout(central)

        # Navigation sidebar
        self.nav_list = QListWidget()
        self.nav_list.addItems([
            "Dashboard",
            "Batch Verification",
            "Patient Lookup",
            "Payer Settings",
            "Reports",
            "Settings"
        ])
        self.nav_list.setMaximumWidth(200)
        self.nav_list.currentRowChanged.connect(self._navigate)

        # Content area
        self.content_stack = QStackedWidget()
        self.content_stack.addWidget(DashboardWidget())
        self.content_stack.addWidget(BatchVerificationWidget())
        self.content_stack.addWidget(PatientLookupWidget())
        self.content_stack.addWidget(PayerSettingsWidget())
        self.content_stack.addWidget(ReportsWidget())
        self.content_stack.addWidget(SettingsWidget())

        layout.addWidget(self.nav_list)
        layout.addWidget(self.content_stack)

        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

    def _setup_tray(self):
        """Setup system tray for background operation."""
        self.tray = QSystemTrayIcon(self)
        self.tray.setToolTip("Dental Verification Assistant")
        # Add tray menu and icon
```

**Acceptance Criteria**:
- [ ] Main window renders correctly
- [ ] Navigation between views working
- [ ] Background workers not freezing UI
- [ ] System tray functional
- [ ] Application state persists

---

### Step 14: Batch Verification Interface

**Objective**: Build the primary workflow screen for processing patient lists.

**Deliverables**:
- CSV import functionality
- Patient list display with status indicators
- Real-time progress updates
- Export to PDF/printable format

**UI Components**:

```python
# ui/widgets/batch_verification.py

class BatchVerificationWidget(QWidget):
    """
    Main interface for batch verification workflow.
    """

    def __init__(self):
        super().__init__()
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)

        # Import section
        import_section = QHBoxLayout()
        self.import_btn = QPushButton("Import Patient List")
        self.import_btn.clicked.connect(self._import_csv)
        import_section.addWidget(self.import_btn)

        self.schedule_label = QLabel("No file loaded")
        import_section.addWidget(self.schedule_label)
        import_section.addStretch()

        layout.addLayout(import_section)

        # Patient table
        self.patient_table = QTableWidget()
        self.patient_table.setColumnCount(7)
        self.patient_table.setHorizontalHeaderLabels([
            "Status", "Patient Name", "DOB", "Payer",
            "Subscriber ID", "Annual Max Remaining", "Action"
        ])
        self.patient_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.patient_table)

        # Control buttons
        controls = QHBoxLayout()

        self.verify_btn = QPushButton("Start Verification")
        self.verify_btn.clicked.connect(self._start_verification)
        self.verify_btn.setEnabled(False)

        self.stop_btn = QPushButton("Stop")
        self.stop_btn.clicked.connect(self._stop_verification)
        self.stop_btn.setEnabled(False)

        self.export_btn = QPushButton("Export Results")
        self.export_btn.clicked.connect(self._export_results)
        self.export_btn.setEnabled(False)

        controls.addWidget(self.verify_btn)
        controls.addWidget(self.stop_btn)
        controls.addStretch()
        controls.addWidget(self.export_btn)

        layout.addLayout(controls)

        # Progress bar
        self.progress = QProgressBar()
        layout.addWidget(self.progress)

    def _import_csv(self):
        """Handle CSV file import."""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Import Patient Schedule", "",
            "CSV Files (*.csv);;All Files (*)"
        )

        if file_path:
            self._load_patients(file_path)

    def _update_row_status(self, row: int, status: str):
        """Update visual status indicator for a row."""
        status_colors = {
            'pending': '#FFA500',    # Orange
            'verifying': '#4169E1',  # Blue
            'verified': '#32CD32',   # Green
            'partial': '#FFD700',    # Yellow
            'error': '#DC143C',      # Red
            'inactive': '#808080'    # Gray
        }

        status_item = self.patient_table.item(row, 0)
        status_item.setBackground(QColor(status_colors.get(status, '#FFFFFF')))
        status_item.setText(status.title())
```

**CSV Import Format**:
```csv
patient_id,first_name,last_name,dob,payer_name,subscriber_id,group_number
12345,John,Smith,1985-03-15,Delta Dental,ABC123456,GRP001
12346,Jane,Doe,1990-07-22,MetLife,XYZ789012,GRP002
```

**Acceptance Criteria**:
- [ ] CSV import parsing patient data
- [ ] Table displaying all patients
- [ ] Status colors updating in real-time
- [ ] Progress bar accurate
- [ ] Export generating usable output

---

### Step 15: Verification Detail View & Manual Override

**Objective**: Build the detailed view for individual verification results with manual editing capability.

**Deliverables**:
- Comprehensive benefit display
- Frequency limitation breakdown
- Service history view
- Manual data entry/correction
- Notes and flags

**UI Design**:

```python
# ui/widgets/verification_detail.py

class VerificationDetailWidget(QWidget):
    """
    Detailed view of verification results.
    Allows manual review and correction.
    """

    def __init__(self):
        super().__init__()
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)

        # Patient header
        self.patient_header = PatientHeaderWidget()
        layout.addWidget(self.patient_header)

        # Tab widget for different sections
        tabs = QTabWidget()

        # Coverage tab
        coverage_tab = QWidget()
        coverage_layout = QFormLayout(coverage_tab)

        self.eligibility_status = QLabel()
        coverage_layout.addRow("Eligibility:", self.eligibility_status)

        self.annual_max_total = QLineEdit()
        coverage_layout.addRow("Annual Maximum:", self.annual_max_total)

        self.annual_max_remaining = QLineEdit()
        self.annual_max_remaining.setStyleSheet("font-weight: bold; font-size: 14px;")
        coverage_layout.addRow("Remaining:", self.annual_max_remaining)

        self.deductible_total = QLineEdit()
        coverage_layout.addRow("Deductible:", self.deductible_total)

        self.deductible_remaining = QLineEdit()
        coverage_layout.addRow("Deductible Remaining:", self.deductible_remaining)

        # Coverage percentages
        coverage_layout.addRow(QLabel("Coverage by Category:"))
        self.coverage_preventive = QSpinBox()
        self.coverage_preventive.setSuffix("%")
        coverage_layout.addRow("  Preventive:", self.coverage_preventive)

        self.coverage_basic = QSpinBox()
        self.coverage_basic.setSuffix("%")
        coverage_layout.addRow("  Basic:", self.coverage_basic)

        self.coverage_major = QSpinBox()
        self.coverage_major.setSuffix("%")
        coverage_layout.addRow("  Major:", self.coverage_major)

        # Important flags
        self.missing_tooth_clause = QCheckBox("Missing Tooth Clause")
        coverage_layout.addRow(self.missing_tooth_clause)

        tabs.addTab(coverage_tab, "Coverage")

        # Limitations tab
        limitations_tab = QWidget()
        limitations_layout = QVBoxLayout(limitations_tab)

        self.limitations_table = QTableWidget()
        self.limitations_table.setColumnCount(4)
        self.limitations_table.setHorizontalHeaderLabels([
            "Procedure", "Frequency", "Last Service", "Next Eligible"
        ])
        limitations_layout.addWidget(self.limitations_table)

        tabs.addTab(limitations_tab, "Limitations")

        # History tab
        history_tab = QWidget()
        history_layout = QVBoxLayout(history_tab)

        self.history_table = QTableWidget()
        self.history_table.setColumnCount(4)
        self.history_table.setHorizontalHeaderLabels([
            "Date", "CDT Code", "Description", "Provider"
        ])
        history_layout.addWidget(self.history_table)

        tabs.addTab(history_tab, "Service History")

        # Raw data tab (for debugging/audit)
        raw_tab = QWidget()
        raw_layout = QVBoxLayout(raw_tab)

        self.raw_data_view = QTextEdit()
        self.raw_data_view.setReadOnly(True)
        raw_layout.addWidget(self.raw_data_view)

        tabs.addTab(raw_tab, "Raw Data")

        layout.addWidget(tabs)

        # Action buttons
        actions = QHBoxLayout()

        self.save_btn = QPushButton("Save Changes")
        self.save_btn.clicked.connect(self._save_changes)

        self.reverify_btn = QPushButton("Re-Verify")
        self.reverify_btn.clicked.connect(self._reverify)

        self.print_btn = QPushButton("Print Summary")
        self.print_btn.clicked.connect(self._print_summary)

        actions.addWidget(self.save_btn)
        actions.addWidget(self.reverify_btn)
        actions.addStretch()
        actions.addWidget(self.print_btn)

        layout.addLayout(actions)
```

**Acceptance Criteria**:
- [ ] All benefit fields displayed
- [ ] Limitations table populated
- [ ] Service history shown
- [ ] Manual edits saving to database
- [ ] Print/export generating clean output
- [ ] Raw data viewable for debugging

---

## Phase 5: PMS Integration (Steps 16-17)

### Step 16: Open Dental Database Integration

**Objective**: Implement read access to Open Dental for automatic schedule ingestion.

**Deliverables**:
- MySQL/MariaDB connection to Open Dental
- Appointment query for specified date ranges
- Patient and insurance data extraction
- Real-time schedule sync option

**Implementation**:

```python
# services/pms/open_dental.py

import mysql.connector
from datetime import date, datetime

class OpenDentalConnector:
    """
    Read-only connection to Open Dental database.
    """

    def __init__(self, host: str, database: str, user: str, password: str):
        self.connection_params = {
            'host': host,
            'database': database,
            'user': user,
            'password': password,
            'port': 3306
        }

    def get_appointments(
        self,
        start_date: date,
        end_date: date = None
    ) -> list[dict]:
        """
        Retrieve appointments for date range with patient and insurance info.
        """
        if end_date is None:
            end_date = start_date

        query = """
            SELECT
                a.AptNum,
                a.AptDateTime,
                a.AptStatus,
                p.PatNum,
                p.LName,
                p.FName,
                p.Birthdate,
                ip.PlanNum,
                ip.SubscriberID,
                ip.GroupNum,
                c.CarrierName,
                c.ElectID
            FROM appointment a
            INNER JOIN patient p ON a.PatNum = p.PatNum
            LEFT JOIN patplan pp ON p.PatNum = pp.PatNum AND pp.Ordinal = 1
            LEFT JOIN inssub sub ON pp.InsSubNum = sub.InsSubNum
            LEFT JOIN insplan ip ON sub.PlanNum = ip.PlanNum
            LEFT JOIN carrier c ON ip.CarrierNum = c.CarrierNum
            WHERE DATE(a.AptDateTime) BETWEEN %s AND %s
            AND a.AptStatus IN (1, 2, 4)  -- Scheduled, Complete, ASAP
            ORDER BY a.AptDateTime
        """

        with mysql.connector.connect(**self.connection_params) as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(query, (start_date, end_date))
            return cursor.fetchall()

    def get_patient_insurance(self, patient_id: int) -> list[dict]:
        """
        Get all insurance plans for a patient.
        """
        query = """
            SELECT
                pp.Ordinal,
                sub.SubscriberID,
                ip.GroupNum,
                ip.PlanNum,
                c.CarrierName,
                c.ElectID,
                c.Phone
            FROM patplan pp
            INNER JOIN inssub sub ON pp.InsSubNum = sub.InsSubNum
            INNER JOIN insplan ip ON sub.PlanNum = ip.PlanNum
            INNER JOIN carrier c ON ip.CarrierNum = c.CarrierNum
            WHERE pp.PatNum = %s
            ORDER BY pp.Ordinal
        """

        with mysql.connector.connect(**self.connection_params) as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(query, (patient_id,))
            return cursor.fetchall()

    def get_procedure_history(
        self,
        patient_id: int,
        months_back: int = 24
    ) -> list[dict]:
        """
        Get procedure history for frequency checking.
        """
        query = """
            SELECT
                pl.ProcDate,
                pl.CodeNum,
                pc.ProcCode,
                pc.Descript,
                pl.ToothNum,
                pl.Surf
            FROM procedurelog pl
            INNER JOIN procedurecode pc ON pl.CodeNum = pc.CodeNum
            WHERE pl.PatNum = %s
            AND pl.ProcDate >= DATE_SUB(CURDATE(), INTERVAL %s MONTH)
            AND pl.ProcStatus = 2  -- Completed
            ORDER BY pl.ProcDate DESC
        """

        with mysql.connector.connect(**self.connection_params) as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(query, (patient_id, months_back))
            return cursor.fetchall()
```

**Acceptance Criteria**:
- [ ] Connection to Open Dental working
- [ ] Appointment query returning correct data
- [ ] Patient insurance info retrieved
- [ ] Procedure history accessible
- [ ] Error handling for connection issues

---

### Step 17: PMS Write-Back via UI Automation

**Objective**: Implement safe write-back of verification results to PMS using UI automation.

**Deliverables**:
- PyAutoGUI/PyWinAuto integration
- Open Dental window detection and focus
- Automated note entry workflow
- Verification status update macro

**Implementation**:

```python
# services/pms/ui_automation.py

import pyautogui
import pywinauto
from pywinauto import Application
import time

class OpenDentalUIAutomation:
    """
    Automates data entry into Open Dental via UI simulation.
    Safer than direct database writes.
    """

    WINDOW_TITLE = "Open Dental"

    def __init__(self):
        self.app = None
        self.main_window = None

    def connect(self) -> bool:
        """
        Connect to running Open Dental instance.
        """
        try:
            self.app = Application(backend='uia').connect(
                title_re=f".*{self.WINDOW_TITLE}.*"
            )
            self.main_window = self.app.window(title_re=f".*{self.WINDOW_TITLE}.*")
            return True
        except Exception as e:
            print(f"Could not connect to Open Dental: {e}")
            return False

    def paste_verification_note(
        self,
        patient_id: str,
        verification_summary: str
    ) -> bool:
        """
        Navigate to patient and paste verification note.
        """
        if not self.main_window:
            if not self.connect():
                return False

        try:
            # Bring window to foreground
            self.main_window.set_focus()
            time.sleep(0.5)

            # Open patient search (Ctrl+P in Open Dental)
            pyautogui.hotkey('ctrl', 'p')
            time.sleep(0.3)

            # Type patient ID
            pyautogui.typewrite(patient_id, interval=0.05)
            pyautogui.press('enter')
            time.sleep(0.5)

            # Navigate to Account module (common location for notes)
            pyautogui.hotkey('ctrl', 'a')  # Account module shortcut
            time.sleep(0.3)

            # Open commlog/notes
            # This varies by Open Dental version - may need adjustment
            pyautogui.hotkey('ctrl', 'shift', 'c')  # Commlog
            time.sleep(0.3)

            # Paste verification summary
            pyperclip.copy(verification_summary)
            pyautogui.hotkey('ctrl', 'v')

            # Save
            pyautogui.hotkey('ctrl', 's')
            time.sleep(0.2)

            return True

        except Exception as e:
            print(f"UI automation error: {e}")
            return False

    def generate_verification_summary(
        self,
        verification: VerificationResult
    ) -> str:
        """
        Generate formatted text summary for PMS note.
        """
        summary = f"""
=== INSURANCE VERIFICATION ===
Date: {datetime.now().strftime('%m/%d/%Y %I:%M %p')}
Source: {verification.source}

ELIGIBILITY: {verification.eligibility_status.upper()}

BENEFITS:
- Annual Maximum: ${verification.benefits.annual_max_total:,.2f}
- Remaining: ${verification.benefits.annual_max_remaining:,.2f}
- Deductible: ${verification.benefits.deductible_individual_total:,.2f}
- Ded. Remaining: ${verification.benefits.deductible_individual_remaining:,.2f}

COVERAGE:
- Preventive: {verification.benefits.coverage_preventive}%
- Basic: {verification.benefits.coverage_basic}%
- Major: {verification.benefits.coverage_major}%

{"⚠️ MISSING TOOTH CLAUSE APPLIES" if verification.benefits.missing_tooth_clause else ""}

LIMITATIONS:
"""
        for limit in verification.benefits.limitations:
            summary += f"- {limit.category}: {limit.frequency_rule}\n"
            if limit.next_eligible_date:
                summary += f"  Next eligible: {limit.next_eligible_date}\n"

        summary += "\n=== END VERIFICATION ==="

        return summary
```

**Acceptance Criteria**:
- [ ] Can connect to running Open Dental
- [ ] Patient lookup working
- [ ] Note entry automation functional
- [ ] Summary format clear and complete
- [ ] Fallback to manual when automation fails

---

## Phase 6: Reporting & Analytics (Steps 18-19)

### Step 18: Verification Reports & Export

**Objective**: Build comprehensive reporting for daily operations and compliance.

**Deliverables**:
- Daily verification summary report
- Patient benefit summary (printable)
- Verification history reports
- Compliance audit export

**Report Types**:

```python
# services/reporting/reports.py

from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

class ReportGenerator:
    """
    Generates various reports for verification operations.
    """

    def generate_daily_summary(
        self,
        date: date,
        verifications: list[Verification]
    ) -> bytes:
        """
        Generate PDF summary of day's verifications.
        """
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        styles = getSampleStyleSheet()
        elements = []

        # Header
        elements.append(Paragraph(
            f"Insurance Verification Summary - {date.strftime('%B %d, %Y')}",
            styles['Heading1']
        ))

        # Summary statistics
        total = len(verifications)
        verified = sum(1 for v in verifications if v.status == 'verified')
        errors = sum(1 for v in verifications if v.status == 'error')
        inactive = sum(1 for v in verifications if v.eligibility_status == 'inactive')

        stats_data = [
            ['Total Patients', str(total)],
            ['Verified', str(verified)],
            ['Errors', str(errors)],
            ['Inactive Coverage', str(inactive)]
        ]

        stats_table = Table(stats_data)
        elements.append(stats_table)

        # Patient details
        elements.append(Paragraph("Patient Details", styles['Heading2']))

        patient_data = [['Patient', 'Payer', 'Status', 'Remaining', 'Notes']]
        for v in verifications:
            patient_data.append([
                v.patient_name,
                v.payer_name,
                v.status,
                f"${v.benefits.annual_max_remaining:,.2f}" if v.benefits else "N/A",
                v.notes or ""
            ])

        patient_table = Table(patient_data)
        elements.append(patient_table)

        doc.build(elements)
        return buffer.getvalue()

    def generate_patient_benefit_card(
        self,
        patient: Patient,
        verification: Verification
    ) -> bytes:
        """
        Generate printable benefit card for patient chart.
        """
        # Single-page benefit summary suitable for printing
        pass

    def generate_audit_export(
        self,
        start_date: date,
        end_date: date
    ) -> bytes:
        """
        Generate compliance audit export with full audit trail.
        """
        # CSV export of all verifications with audit log entries
        pass
```

**Acceptance Criteria**:
- [ ] Daily summary PDF generating
- [ ] Patient benefit cards printable
- [ ] Audit export complete and accurate
- [ ] Reports display correctly across systems

---

### Step 19: Expected Reimbursement Calculator

**Objective**: Implement fee schedule comparison for patient payment estimation.

**Deliverables**:
- Fee schedule management (UCR and contracted)
- Treatment plan cost calculator
- Patient portion estimator
- Insurance portion estimator

**Implementation**:

```python
# services/finance/reimbursement.py

class ReimbursementCalculator:
    """
    Calculates expected reimbursement based on benefits and fee schedules.
    """

    def __init__(self, db: Database):
        self.db = db

    async def calculate_treatment_estimate(
        self,
        patient_id: str,
        procedures: list[PlannedProcedure],
        use_contracted_fees: bool = True
    ) -> TreatmentEstimate:
        """
        Calculate estimated insurance payment and patient portion.
        """
        # Get patient's current benefits
        verification = await self._get_latest_verification(patient_id)
        if not verification or verification.status != 'verified':
            raise ValueError("No valid verification found")

        benefits = verification.benefits

        estimate = TreatmentEstimate(
            patient_id=patient_id,
            procedures=[],
            total_fee=Decimal('0'),
            insurance_estimate=Decimal('0'),
            patient_estimate=Decimal('0'),
            deductible_applies=Decimal('0')
        )

        remaining_max = benefits.annual_max_remaining
        remaining_deductible = benefits.deductible_individual_remaining

        for proc in procedures:
            # Get fee for procedure
            fee = await self._get_procedure_fee(
                proc.cdt_code,
                verification.payer_id if use_contracted_fees else None
            )

            # Determine coverage category
            category = self._get_procedure_category(proc.cdt_code)
            coverage_percent = self._get_coverage_percent(benefits, category)

            # Check if deductible applies
            deductible_amount = Decimal('0')
            if not benefits.deductible_applies_to_preventive or category != 'preventive':
                if remaining_deductible > 0:
                    deductible_amount = min(remaining_deductible, fee)
                    remaining_deductible -= deductible_amount

            # Calculate insurance portion
            covered_amount = fee - deductible_amount
            insurance_pays = covered_amount * (coverage_percent / 100)

            # Apply annual max limit
            if insurance_pays > remaining_max:
                insurance_pays = remaining_max
            remaining_max -= insurance_pays

            # Patient pays the rest
            patient_pays = fee - insurance_pays

            proc_estimate = ProcedureEstimate(
                cdt_code=proc.cdt_code,
                description=proc.description,
                fee=fee,
                coverage_percent=coverage_percent,
                deductible_applied=deductible_amount,
                insurance_pays=insurance_pays,
                patient_pays=patient_pays
            )

            estimate.procedures.append(proc_estimate)
            estimate.total_fee += fee
            estimate.insurance_estimate += insurance_pays
            estimate.patient_estimate += patient_pays
            estimate.deductible_applies += deductible_amount

        return estimate

    def _get_procedure_category(self, cdt_code: str) -> str:
        """
        Map CDT code to coverage category.
        """
        code_num = int(cdt_code[1:])  # Remove 'D' prefix

        if 0 <= code_num < 2000:
            return 'preventive'  # D0xxx-D1xxx: Diagnostic & Preventive
        elif 2000 <= code_num < 3000:
            return 'basic'       # D2xxx: Restorative
        elif 3000 <= code_num < 4000:
            return 'major'       # D3xxx: Endodontics
        elif 4000 <= code_num < 5000:
            return 'periodontics'  # D4xxx
        elif 5000 <= code_num < 7000:
            return 'major'       # D5xxx-D6xxx: Prosthodontics
        elif 7000 <= code_num < 8000:
            return 'major'       # D7xxx: Oral Surgery
        elif code_num >= 8000:
            return 'orthodontics'  # D8xxx

        return 'basic'  # Default
```

**Database Addition - Fee Schedules**:

```sql
CREATE TABLE fee_schedules (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,           -- 'UCR 2024', 'Delta PPO', 'MetLife Standard'
    payer_id TEXT,                -- NULL for UCR (office fees)
    effective_date DATE,
    expiration_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (payer_id) REFERENCES payers(id)
);

CREATE TABLE fee_schedule_entries (
    id TEXT PRIMARY KEY,
    fee_schedule_id TEXT NOT NULL,
    cdt_code TEXT NOT NULL,
    fee DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (fee_schedule_id) REFERENCES fee_schedules(id),
    UNIQUE(fee_schedule_id, cdt_code)
);
```

**Acceptance Criteria**:
- [ ] Fee schedule import working
- [ ] Treatment estimate calculating correctly
- [ ] Deductible logic accurate
- [ ] Annual max limits applied
- [ ] Coverage percentages by category working

---

## Phase 7: Production Readiness (Step 20)

### Step 20: Testing, Documentation & Deployment

**Objective**: Prepare the application for production use with comprehensive testing and documentation.

**Deliverables**:
- Unit test suite (>80% coverage)
- Integration tests for EDI and scraping
- User documentation
- Installation package
- Deployment automation

**Testing Strategy**:

```python
# tests/test_edi_parser.py

import pytest
from services.edi.parser import Dental271Parser

class TestDental271Parser:
    """
    Tests for EDI 271 response parsing.
    """

    @pytest.fixture
    def sample_271_active(self):
        """Sample 271 with active coverage."""
        return """
        ISA*00*...*~
        EB*1**35*MA*Active*~
        EB*C*IND*35**25.00*~
        EB*G*IND*35**1500.00*~
        EB*B*IND*23**0*~
        EB*B*IND*25**20*~
        EB*B*IND*27**50*~
        MSG*MISSING TOOTH CLAUSE APPLIES*~
        """

    def test_parses_active_coverage(self, sample_271_active):
        parser = Dental271Parser()
        result = parser.parse_response(sample_271_active)

        assert result.eligibility_status == 'active'

    def test_extracts_deductible(self, sample_271_active):
        parser = Dental271Parser()
        result = parser.parse_response(sample_271_active)

        assert result.deductible_individual_total == 25.00

    def test_extracts_annual_max(self, sample_271_active):
        parser = Dental271Parser()
        result = parser.parse_response(sample_271_active)

        assert result.annual_max_total == 1500.00

    def test_detects_missing_tooth_clause(self, sample_271_active):
        parser = Dental271Parser()
        result = parser.parse_response(sample_271_active)

        assert result.missing_tooth_clause is True

    def test_extracts_coverage_percentages(self, sample_271_active):
        parser = Dental271Parser()
        result = parser.parse_response(sample_271_active)

        assert result.coverage_preventive == 100
        assert result.coverage_basic == 80
        assert result.coverage_major == 50
```

**Documentation Structure**:

```
docs/
├── user-guide/
│   ├── getting-started.md
│   ├── importing-schedules.md
│   ├── running-verifications.md
│   ├── interpreting-results.md
│   ├── manual-verification.md
│   └── troubleshooting.md
├── admin-guide/
│   ├── installation.md
│   ├── pms-integration.md
│   ├── portal-credentials.md
│   ├── mfa-setup.md
│   └── backup-recovery.md
├── compliance/
│   ├── hipaa-controls.md
│   ├── audit-procedures.md
│   └── incident-response.md
└── technical/
    ├── architecture.md
    ├── database-schema.md
    ├── api-reference.md
    └── adding-new-payers.md
```

**Deployment Package**:

```python
# setup.py / pyproject.toml configuration

[build-system]
requires = ["setuptools>=61.0", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "dental-insurance-verifier"
version = "1.0.0"
description = "HIPAA-compliant dental insurance verification platform"
requires-python = ">=3.10"
dependencies = [
    "PySide6>=6.5.0",
    "pysqlcipher3>=1.2.0",
    "playwright>=1.40.0",
    "keyring>=24.0.0",
    "httpx>=0.25.0",
    "pydantic>=2.5.0",
    "python-dotenv>=1.0.0",
    "structlog>=23.2.0",
    "cryptography>=41.0.0",
    "pyotp>=2.9.0",
    "reportlab>=4.0.0"
]

[project.gui-scripts]
dental-verifier = "dental_assistant.main:main"
```

**Acceptance Criteria**:
- [ ] Unit tests passing with >80% coverage
- [ ] Integration tests for major workflows
- [ ] User guide complete
- [ ] Admin guide complete
- [ ] Installation package building
- [ ] Application launches successfully from package

---

## Appendix A: Priority Payer Matrix

| Payer | EDI Reliability | Scraper Priority | MFA Type | Notes |
|-------|-----------------|------------------|----------|-------|
| Delta Dental | Low (60%) | High | TOTP/Email | Requires CAPTCHA solving |
| MetLife | Medium (75%) | High | TOTP | Good EDI but missing frequencies |
| United Concordia | Low (55%) | High | Email | Complex SRP history navigation |
| Cigna | High (85%) | Medium | TOTP | EDI usually sufficient |
| Aetna | High (90%) | Low | SSO | Strong EDI implementation |
| Guardian | Medium (70%) | Medium | Email | Inconsistent EDI responses |
| Principal | Medium (65%) | Medium | TOTP | Limited frequency data in EDI |

---

## Appendix B: Key CDT Code Categories

| Category | Code Range | Common Procedures |
|----------|------------|-------------------|
| Diagnostic | D0100-D0999 | Exams (D0120, D0150), X-rays (D0210, D0274, D0330) |
| Preventive | D1000-D1999 | Prophy (D1110), Fluoride (D1206), Sealants (D1351) |
| Restorative | D2000-D2999 | Fillings (D2140-D2394), Crowns (D2740-D2792) |
| Endodontics | D3000-D3999 | Root Canals (D3310-D3330) |
| Periodontics | D4000-D4999 | SRP (D4341-D4342), Perio Maint (D4910) |
| Prosthodontics | D5000-D6999 | Dentures, Implants, Bridges |
| Oral Surgery | D7000-D7999 | Extractions (D7140, D7210) |
| Orthodontics | D8000-D8999 | Braces, Aligners |

---

## Appendix C: Compliance Checklist

### HIPAA Security Rule Requirements

- [ ] Access Controls (§164.312(a)(1))
  - [ ] Unique user identification
  - [ ] Emergency access procedure
  - [ ] Automatic logoff
  - [ ] Encryption/decryption

- [ ] Audit Controls (§164.312(b))
  - [ ] Activity logging implemented
  - [ ] Log review procedures documented

- [ ] Integrity (§164.312(c)(1))
  - [ ] Data validation on input
  - [ ] Hash verification for stored data

- [ ] Transmission Security (§164.312(e)(1))
  - [ ] Encryption for data in transit (TLS 1.3)
  - [ ] Integrity controls for transmitted data

### Texas HB 300 Additional Requirements

- [ ] Training documentation (within 90 days)
- [ ] 15-day patient access compliance
- [ ] No sale of PHI provisions
- [ ] Enhanced breach notification (shorter timeline)

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | January 2026 | Initial implementation plan |
