#!/usr/bin/env python
"""
Initialize the database with schema and seed data.

Usage:
    python scripts/init_db.py
    python scripts/init_db.py --seed  # Include sample payers
"""

import asyncio
import argparse
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config.settings import get_settings
from src.core.logging import setup_logging, get_logger
from src.core.encryption import get_or_create_key_from_keyring, EncryptionService
from src.database.connection import Database
from src.database.repositories import PayerRepository
from src.models.insurance import PayerCreate
from src.config.constants import VerificationMethod, MFAType


logger = get_logger(__name__)


SEED_PAYERS = [
    PayerCreate(
        name="Delta Dental",
        payer_id_edi="DELTA01",
        portal_url="https://www.deltadental.com/providers",
        verification_method=VerificationMethod.HYBRID,
        edi_reliability_score=60,
        requires_mfa=True,
        mfa_type=MFAType.TOTP,
        notes="Requires CAPTCHA solving. High priority scraper target.",
    ),
    PayerCreate(
        name="MetLife",
        payer_id_edi="METLI01",
        portal_url="https://provider.metlife.com",
        verification_method=VerificationMethod.HYBRID,
        edi_reliability_score=75,
        requires_mfa=True,
        mfa_type=MFAType.TOTP,
        notes="Good EDI but missing frequencies.",
    ),
    PayerCreate(
        name="Cigna",
        payer_id_edi="CIGNA01",
        portal_url="https://cignaforhcp.cigna.com",
        verification_method=VerificationMethod.EDI,
        edi_reliability_score=85,
        requires_mfa=True,
        mfa_type=MFAType.TOTP,
        notes="Strong EDI implementation.",
    ),
    PayerCreate(
        name="Aetna",
        payer_id_edi="AETNA01",
        portal_url="https://navinet.navimedix.com",
        verification_method=VerificationMethod.EDI,
        edi_reliability_score=90,
        requires_mfa=False,
        mfa_type=MFAType.NONE,
        notes="Excellent EDI. SSO login.",
    ),
    PayerCreate(
        name="United Concordia",
        payer_id_edi="UNCON01",
        portal_url="https://www.unitedconcordia.com/providers",
        verification_method=VerificationMethod.HYBRID,
        edi_reliability_score=55,
        requires_mfa=True,
        mfa_type=MFAType.EMAIL,
        notes="Complex SRP history navigation.",
    ),
    PayerCreate(
        name="Guardian",
        payer_id_edi="GUARD01",
        portal_url="https://www.guardiananytime.com/provider",
        verification_method=VerificationMethod.HYBRID,
        edi_reliability_score=70,
        requires_mfa=True,
        mfa_type=MFAType.EMAIL,
        notes="Inconsistent EDI responses.",
    ),
    PayerCreate(
        name="Principal",
        payer_id_edi="PRINC01",
        portal_url="https://secure02.principal.com",
        verification_method=VerificationMethod.HYBRID,
        edi_reliability_score=65,
        requires_mfa=True,
        mfa_type=MFAType.TOTP,
        notes="Limited frequency data in EDI.",
    ),
    PayerCreate(
        name="Humana",
        payer_id_edi="HUMAN01",
        portal_url="https://www.humana.com/provider",
        verification_method=VerificationMethod.EDI,
        edi_reliability_score=80,
        requires_mfa=False,
        mfa_type=MFAType.NONE,
        notes="Good EDI coverage.",
    ),
]


async def init_database(seed: bool = False) -> None:
    """Initialize database with schema and optional seed data."""
    settings = get_settings()
    setup_logging(log_level=settings.log_level)

    logger.info("Initializing database", path=str(settings.get_database_path()))

    # Get or create encryption key
    logger.info("Retrieving encryption key from keyring")
    encryption_key = get_or_create_key_from_keyring()
    encryption = EncryptionService(encryption_key)

    # Initialize database
    db = Database(settings.get_database_path())
    await db.initialize()

    logger.info("Database schema created successfully")

    if seed:
        logger.info("Seeding database with payers")
        async with db.session() as session:
            payer_repo = PayerRepository(session, encryption)

            for payer_data in SEED_PAYERS:
                existing = await payer_repo.get_by_name(payer_data.name)
                if existing:
                    logger.info("Payer already exists", name=payer_data.name)
                else:
                    await payer_repo.create(payer_data)
                    logger.info("Created payer", name=payer_data.name)

        logger.info("Seeded %d payers", len(SEED_PAYERS))

    await db.close()
    logger.info("Database initialization complete")


def main():
    parser = argparse.ArgumentParser(description="Initialize the database")
    parser.add_argument(
        "--seed",
        action="store_true",
        help="Seed database with sample payers",
    )
    args = parser.parse_args()

    asyncio.run(init_database(seed=args.seed))


if __name__ == "__main__":
    main()
