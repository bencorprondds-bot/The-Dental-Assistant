"""Tests for database layer."""

import pytest
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
import tempfile

from src.core.encryption import EncryptionService
from src.database.connection import Database
from src.database.repositories import (
    PatientRepository,
    PayerRepository,
    InsurancePlanRepository,
    VerificationRepository,
)
from src.models.patient import PatientCreate
from src.models.insurance import PayerCreate, InsurancePlanCreate
from src.models.verification import VerificationCreate
from src.models.benefits import Benefits
from src.config.constants import VerificationMethod, MFAType


@pytest.fixture
async def database():
    """Create a temporary test database."""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test.db"
        db = Database(database_path=db_path)
        await db.initialize()
        yield db
        await db.close()


@pytest.fixture
def encryption():
    """Create encryption service with test key."""
    key = EncryptionService.generate_key()
    return EncryptionService(key)


class TestPatientRepository:
    """Tests for PatientRepository."""

    @pytest.mark.asyncio
    async def test_create_and_get_patient(self, database, encryption):
        """Should create and retrieve a patient with encrypted fields."""
        async with database.session() as session:
            repo = PatientRepository(session, encryption)

            patient_data = PatientCreate(
                first_name="John",
                last_name="Doe",
                date_of_birth=date(1985, 3, 15),
                ssn_last_four="1234",
                external_id="PMS001",
            )

            created = await repo.create(patient_data)

            assert created.id is not None
            assert created.first_name == "John"
            assert created.last_name == "Doe"
            assert created.date_of_birth == date(1985, 3, 15)
            assert created.ssn_last_four == "1234"
            assert created.external_id == "PMS001"

    @pytest.mark.asyncio
    async def test_get_by_external_id(self, database, encryption):
        """Should retrieve patient by external ID."""
        async with database.session() as session:
            repo = PatientRepository(session, encryption)

            patient_data = PatientCreate(
                first_name="Jane",
                last_name="Smith",
                date_of_birth=date(1990, 7, 22),
                external_id="PMS002",
            )

            created = await repo.create(patient_data)
            retrieved = await repo.get_by_external_id("PMS002")

            assert retrieved is not None
            assert retrieved.id == created.id
            assert retrieved.first_name == "Jane"

    @pytest.mark.asyncio
    async def test_search_patients(self, database, encryption):
        """Should search patients by name."""
        async with database.session() as session:
            repo = PatientRepository(session, encryption)

            # Create test patients
            await repo.create(PatientCreate(
                first_name="Alice",
                last_name="Johnson",
                date_of_birth=date(1988, 1, 1),
            ))
            await repo.create(PatientCreate(
                first_name="Bob",
                last_name="Johnson",
                date_of_birth=date(1990, 2, 2),
            ))
            await repo.create(PatientCreate(
                first_name="Charlie",
                last_name="Brown",
                date_of_birth=date(1985, 3, 3),
            ))

            # Search by last name
            results = await repo.search(last_name="Johnson")
            assert len(results) == 2

            # Search by first name
            results = await repo.search(first_name="Alice")
            assert len(results) == 1
            assert results[0].first_name == "Alice"


class TestPayerRepository:
    """Tests for PayerRepository."""

    @pytest.mark.asyncio
    async def test_create_and_get_payer(self, database, encryption):
        """Should create and retrieve a payer."""
        async with database.session() as session:
            repo = PayerRepository(session, encryption)

            payer_data = PayerCreate(
                name="Delta Dental",
                payer_id_edi="DELTA001",
                portal_url="https://provider.deltadental.com",
                verification_method=VerificationMethod.HYBRID,
                edi_reliability_score=60,
                requires_mfa=True,
                mfa_type=MFAType.TOTP,
            )

            created = await repo.create(payer_data)

            assert created.id is not None
            assert created.name == "Delta Dental"
            assert created.payer_id_edi == "DELTA001"
            assert created.verification_method == VerificationMethod.HYBRID
            assert created.requires_mfa is True

    @pytest.mark.asyncio
    async def test_get_all_payers(self, database, encryption):
        """Should retrieve all payers ordered by name."""
        async with database.session() as session:
            repo = PayerRepository(session, encryption)

            await repo.create(PayerCreate(name="Cigna"))
            await repo.create(PayerCreate(name="Aetna"))
            await repo.create(PayerCreate(name="MetLife"))

            payers = await repo.get_all()

            assert len(payers) == 3
            # Should be alphabetically ordered
            assert payers[0].name == "Aetna"
            assert payers[1].name == "Cigna"
            assert payers[2].name == "MetLife"


class TestInsurancePlanRepository:
    """Tests for InsurancePlanRepository."""

    @pytest.mark.asyncio
    async def test_create_insurance_plan(self, database, encryption):
        """Should create an insurance plan with encrypted subscriber ID."""
        async with database.session() as session:
            # Create patient and payer first
            patient_repo = PatientRepository(session, encryption)
            payer_repo = PayerRepository(session, encryption)
            plan_repo = InsurancePlanRepository(session, encryption)

            patient = await patient_repo.create(PatientCreate(
                first_name="Test",
                last_name="Patient",
                date_of_birth=date(1980, 1, 1),
            ))

            payer = await payer_repo.create(PayerCreate(name="Test Payer"))

            plan = await plan_repo.create(InsurancePlanCreate(
                patient_id=patient.id,
                payer_id=payer.id,
                subscriber_id="ABC123456",
                group_number="GRP001",
                is_primary=True,
            ))

            assert plan.id is not None
            assert plan.subscriber_id == "ABC123456"
            assert plan.group_number == "GRP001"
            assert plan.is_primary is True
            assert plan.payer is not None
            assert plan.payer.name == "Test Payer"


class TestVerificationRepository:
    """Tests for VerificationRepository."""

    @pytest.mark.asyncio
    async def test_create_verification_and_save_benefits(self, database, encryption):
        """Should create verification and save benefits."""
        async with database.session() as session:
            # Setup
            patient_repo = PatientRepository(session, encryption)
            payer_repo = PayerRepository(session, encryption)
            plan_repo = InsurancePlanRepository(session, encryption)
            verification_repo = VerificationRepository(session, encryption)

            patient = await patient_repo.create(PatientCreate(
                first_name="Test",
                last_name="Patient",
                date_of_birth=date(1980, 1, 1),
            ))

            payer = await payer_repo.create(PayerCreate(name="Test Payer"))

            plan = await plan_repo.create(InsurancePlanCreate(
                patient_id=patient.id,
                payer_id=payer.id,
                subscriber_id="SUB123",
            ))

            # Create verification
            verification = await verification_repo.create(VerificationCreate(
                patient_id=patient.id,
                insurance_plan_id=plan.id,
            ))

            assert verification.id is not None
            assert verification.status.value == "pending"

            # Save benefits
            benefits = Benefits(
                annual_max_total=Decimal("1500.00"),
                annual_max_remaining=Decimal("1200.00"),
                deductible_individual_total=Decimal("50.00"),
                deductible_individual_remaining=Decimal("50.00"),
                coverage_preventive=100,
                coverage_basic=80,
                coverage_major=50,
                missing_tooth_clause=True,
            )

            updated = await verification_repo.save_benefits(verification.id, benefits)

            assert updated.benefits is not None
            assert updated.benefits.annual_max_total == Decimal("1500.00")
            assert updated.benefits.annual_max_remaining == Decimal("1200.00")
            assert updated.benefits.coverage_preventive == 100
            assert updated.benefits.missing_tooth_clause is True
