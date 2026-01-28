# The Dental Assistant

A HIPAA-compliant automated dental insurance verification platform designed to reduce manual verification time from 12-15 minutes per patient to under 1 minute.

## Overview

This platform uses a **Hybrid Data Acquisition Model** combining:
- **EDI 270/271 API transactions** for fast, standardized eligibility checks
- **Advanced browser automation** for extracting detailed benefit information from payer portals

## Features

- **Batch Verification**: Import patient schedules and verify insurance for all patients automatically
- **Real-time Eligibility**: Check patient coverage status instantly
- **Detailed Benefits**: Extract annual maximums, remaining benefits, deductibles, and coverage percentages
- **Frequency Limitations**: Track procedure history and eligibility dates
- **Missing Tooth Clause Detection**: Automatically identify coverage restrictions
- **HIPAA Compliant**: AES-256 encryption, audit logging, and secure credential storage
- **PMS Integration**: Connect to Open Dental, Dentrix, and other practice management systems

## Technology Stack

- **Language**: Python 3.10+
- **GUI Framework**: PySide6 (Qt)
- **Browser Automation**: Playwright with stealth plugins
- **Database**: SQLite with encryption (SQLCipher)
- **Security**: AES-256-GCM encryption, OS keyring for credentials

## Project Structure

```
dental-assistant/
├── src/
│   ├── config/          # Settings and constants
│   ├── core/            # Encryption, audit logging, security
│   ├── models/          # Data models (Patient, Insurance, Benefits)
│   ├── services/
│   │   ├── edi/         # EDI 270/271 integration
│   │   ├── scraping/    # Browser automation
│   │   └── pms/         # Practice Management System integration
│   ├── ui/              # PySide6 GUI components
│   └── utils/           # Parsing and validation utilities
├── tests/               # Test suite
├── docs/                # Documentation
└── scripts/             # Utility scripts
```

## Installation

### Prerequisites

- Python 3.10 or higher
- Windows 10/11 (primary), macOS, or Linux

### Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/your-org/dental-assistant.git
   cd dental-assistant
   ```

2. Create a virtual environment:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows
   # or
   source .venv/bin/activate  # macOS/Linux
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Install Playwright browsers:
   ```bash
   playwright install chromium
   ```

5. Copy the environment template:
   ```bash
   copy .env.example .env  # Windows
   # or
   cp .env.example .env    # macOS/Linux
   ```

6. Configure your settings in `.env`

### Development Setup

```bash
pip install -r requirements-dev.txt
pre-commit install
```

## Usage

### Running the Application

```bash
python -m src.main
```

### Running Tests

```bash
pytest
```

## Security & Compliance

This application is designed for HIPAA compliance:

- **Encryption at Rest**: All PHI is encrypted using AES-256-GCM
- **Encryption in Transit**: All API calls use TLS 1.3
- **Audit Logging**: All PHI access is logged with timestamps and user identification
- **Credential Security**: Passwords stored in OS keyring, never in code or config
- **Session Management**: Automatic timeout after inactivity
- **Texas HB 300 Compliant**: Meets stricter Texas state requirements

### Required Agreements

Before handling real patient data:
1. Execute a Business Associate Agreement (BAA)
2. Complete HIPAA training
3. Document your security procedures

## Configuration

See `.env.example` for all configuration options. Key settings:

| Setting | Description | Default |
|---------|-------------|---------|
| `DATABASE_PATH` | Path to SQLite database | `data/dental_verifier.db` |
| `EDI_PROVIDER` | EDI clearinghouse provider | `mock` |
| `BROWSER_HEADLESS` | Run browser automation headless | `true` |
| `PMS_TYPE` | Practice Management System type | `none` |

## Roadmap

- [x] Project structure and core dependencies
- [ ] Encrypted database schema
- [ ] EDI 270/271 integration
- [ ] Browser automation engine
- [ ] Desktop application UI
- [ ] PMS integration (Open Dental)
- [ ] Reporting and analytics
- [ ] Expected reimbursement calculator

## Contributing

This is a private project. Please contact the maintainers for contribution guidelines.

## License

Proprietary - All rights reserved.
