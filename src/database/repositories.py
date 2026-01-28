"""
Repository classes for database operations.

These classes handle the translation between encrypted database records
and decrypted application models, providing a clean API for data access.
"""

from datetime import date, datetime
from typing import List, Optional, Sequence
from uuid import uuid4

from sqlalchemy import select, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.core.encryption import EncryptionService
from src.core.logging import get_logger
from src.database.models import (
    PatientModel,
    PayerModel,
    InsurancePlanModel,
    VerificationModel,
    BenefitsModel,
    BenefitLimitationModel,
    ServiceHistoryModel,
    AuditLogModel,
)
from src.models.patient import Patient, PatientCreate, PatientUpdate
from src.models.insurance import Payer, PayerCreate, InsurancePlan, InsurancePlanCreate
from src.models.verification import Verification, VerificationCreate
from src.models.benefits import Benefits, BenefitLimitation

logger = get_logger(__name__)


class BaseRepository:
    """Base class for all repositories."""

    def __init__(self, session: AsyncSession, encryption: EncryptionService):
        """
        Initialize repository.

        Args:
            session: SQLAlchemy async session.
            encryption: Encryption service for PHI fields.
        """
        self.session = session
        self.encryption = encryption


class PatientRepository(BaseRepository):
    """
    Repository for patient records.

    Handles encryption/decryption of PHI fields transparently.
    """

    async def create(self, patient: PatientCreate) -> Patient:
        """
        Create a new patient record.

        Args:
            patient: Patient data to create.

        Returns:
            Created patient with ID.
        """
        patient_id = str(uuid4())

        model = PatientModel(
            id=patient_id,
            external_id=patient.external_id,
            first_name_encrypted=self.encryption.encrypt(patient.first_name),
            last_name_encrypted=self.encryption.encrypt(patient.last_name),
            dob_encrypted=self.encryption.encrypt(patient.date_of_birth.isoformat()),
            ssn_last_four_encrypted=(
                self.encryption.encrypt(patient.ssn_last_four)
                if patient.ssn_last_four
                else None
            ),
        )

        self.session.add(model)
        await self.session.flush()

        logger.info("Created patient", patient_id=patient_id)
        return await self.get_by_id(patient_id)

    async def get_by_id(self, patient_id: str) -> Optional[Patient]:
        """
        Get a patient by ID.

        Args:
            patient_id: Patient UUID.

        Returns:
            Patient if found, None otherwise.
        """
        result = await self.session.execute(
            select(PatientModel).where(PatientModel.id == patient_id)
        )
        model = result.scalar_one_or_none()

        if model is None:
            return None

        return self._to_domain(model)

    async def get_by_external_id(self, external_id: str) -> Optional[Patient]:
        """
        Get a patient by their PMS external ID.

        Args:
            external_id: External ID from Practice Management System.

        Returns:
            Patient if found, None otherwise.
        """
        result = await self.session.execute(
            select(PatientModel).where(PatientModel.external_id == external_id)
        )
        model = result.scalar_one_or_none()

        if model is None:
            return None

        return self._to_domain(model)

    async def search(
        self,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        dob: Optional[date] = None,
        limit: int = 50,
    ) -> List[Patient]:
        """
        Search for patients.

        Note: Since PHI fields are encrypted, we can only search by
        external_id efficiently. This method loads all patients and
        filters in memory, which is only suitable for small datasets.

        For production with large datasets, consider a separate
        search index with tokenized/hashed values.

        Args:
            first_name: First name to search (partial match).
            last_name: Last name to search (partial match).
            dob: Date of birth to match.
            limit: Maximum results to return.

        Returns:
            List of matching patients.
        """
        # Load all patients (for MVP with small dataset)
        result = await self.session.execute(select(PatientModel).limit(limit * 10))
        models = result.scalars().all()

        # Filter in memory (decrypting each record)
        patients = []
        for model in models:
            patient = self._to_domain(model)

            # Apply filters
            if first_name and first_name.lower() not in patient.first_name.lower():
                continue
            if last_name and last_name.lower() not in patient.last_name.lower():
                continue
            if dob and patient.date_of_birth != dob:
                continue

            patients.append(patient)

            if len(patients) >= limit:
                break

        return patients

    async def update(self, patient_id: str, updates: PatientUpdate) -> Optional[Patient]:
        """
        Update a patient record.

        Args:
            patient_id: Patient UUID.
            updates: Fields to update.

        Returns:
            Updated patient if found, None otherwise.
        """
        result = await self.session.execute(
            select(PatientModel).where(PatientModel.id == patient_id)
        )
        model = result.scalar_one_or_none()

        if model is None:
            return None

        if updates.first_name is not None:
            model.first_name_encrypted = self.encryption.encrypt(updates.first_name)
        if updates.last_name is not None:
            model.last_name_encrypted = self.encryption.encrypt(updates.last_name)
        if updates.date_of_birth is not None:
            model.dob_encrypted = self.encryption.encrypt(
                updates.date_of_birth.isoformat()
            )
        if updates.ssn_last_four is not None:
            model.ssn_last_four_encrypted = self.encryption.encrypt(
                updates.ssn_last_four
            )
        if updates.external_id is not None:
            model.external_id = updates.external_id

        await self.session.flush()
        logger.info("Updated patient", patient_id=patient_id)
        return self._to_domain(model)

    async def delete(self, patient_id: str) -> bool:
        """
        Delete a patient record.

        Args:
            patient_id: Patient UUID.

        Returns:
            True if deleted, False if not found.
        """
        result = await self.session.execute(
            select(PatientModel).where(PatientModel.id == patient_id)
        )
        model = result.scalar_one_or_none()

        if model is None:
            return False

        await self.session.delete(model)
        await self.session.flush()
        logger.info("Deleted patient", patient_id=patient_id)
        return True

    def _to_domain(self, model: PatientModel) -> Patient:
        """Convert database model to domain model with decryption."""
        return Patient(
            id=model.id,
            external_id=model.external_id,
            first_name=self.encryption.decrypt(model.first_name_encrypted),
            last_name=self.encryption.decrypt(model.last_name_encrypted),
            date_of_birth=date.fromisoformat(
                self.encryption.decrypt(model.dob_encrypted)
            ),
            ssn_last_four=(
                self.encryption.decrypt(model.ssn_last_four_encrypted)
                if model.ssn_last_four_encrypted
                else None
            ),
            created_at=model.created_at,
            updated_at=model.updated_at,
        )


class PayerRepository(BaseRepository):
    """Repository for payer (insurance carrier) records."""

    async def create(self, payer: PayerCreate) -> Payer:
        """Create a new payer."""
        payer_id = str(uuid4())

        model = PayerModel(
            id=payer_id,
            name=payer.name,
            payer_id_edi=payer.payer_id_edi,
            portal_url=payer.portal_url,
            verification_method=payer.verification_method.value,
            edi_reliability_score=payer.edi_reliability_score,
            requires_mfa=payer.requires_mfa,
            mfa_type=payer.mfa_type.value,
            notes=payer.notes,
        )

        self.session.add(model)
        await self.session.flush()

        logger.info("Created payer", payer_id=payer_id, name=payer.name)
        return await self.get_by_id(payer_id)

    async def get_by_id(self, payer_id: str) -> Optional[Payer]:
        """Get a payer by ID."""
        result = await self.session.execute(
            select(PayerModel).where(PayerModel.id == payer_id)
        )
        model = result.scalar_one_or_none()

        if model is None:
            return None

        return self._to_domain(model)

    async def get_by_name(self, name: str) -> Optional[Payer]:
        """Get a payer by name (case-insensitive)."""
        result = await self.session.execute(
            select(PayerModel).where(PayerModel.name.ilike(name))
        )
        model = result.scalar_one_or_none()

        if model is None:
            return None

        return self._to_domain(model)

    async def get_all(self) -> List[Payer]:
        """Get all payers."""
        result = await self.session.execute(
            select(PayerModel).order_by(PayerModel.name)
        )
        models = result.scalars().all()
        return [self._to_domain(m) for m in models]

    async def get_by_edi_id(self, payer_id_edi: str) -> Optional[Payer]:
        """Get a payer by EDI payer ID."""
        result = await self.session.execute(
            select(PayerModel).where(PayerModel.payer_id_edi == payer_id_edi)
        )
        model = result.scalar_one_or_none()

        if model is None:
            return None

        return self._to_domain(model)

    def _to_domain(self, model: PayerModel) -> Payer:
        """Convert database model to domain model."""
        from src.config.constants import MFAType, VerificationMethod

        return Payer(
            id=model.id,
            name=model.name,
            payer_id_edi=model.payer_id_edi,
            portal_url=model.portal_url,
            verification_method=VerificationMethod(model.verification_method),
            edi_reliability_score=model.edi_reliability_score,
            requires_mfa=model.requires_mfa,
            mfa_type=MFAType(model.mfa_type),
            notes=model.notes,
            created_at=model.created_at,
        )


class InsurancePlanRepository(BaseRepository):
    """Repository for insurance plan records."""

    async def create(self, plan: InsurancePlanCreate) -> InsurancePlan:
        """Create a new insurance plan."""
        plan_id = str(uuid4())

        model = InsurancePlanModel(
            id=plan_id,
            patient_id=plan.patient_id,
            payer_id=plan.payer_id,
            subscriber_id_encrypted=self.encryption.encrypt(plan.subscriber_id),
            group_number_encrypted=(
                self.encryption.encrypt(plan.group_number) if plan.group_number else None
            ),
            relationship=plan.relationship,
            is_primary=plan.is_primary,
            effective_date=plan.effective_date,
            termination_date=plan.termination_date,
        )

        self.session.add(model)
        await self.session.flush()

        logger.info("Created insurance plan", plan_id=plan_id, patient_id=plan.patient_id)
        return await self.get_by_id(plan_id)

    async def get_by_id(self, plan_id: str) -> Optional[InsurancePlan]:
        """Get an insurance plan by ID."""
        result = await self.session.execute(
            select(InsurancePlanModel)
            .options(selectinload(InsurancePlanModel.payer))
            .where(InsurancePlanModel.id == plan_id)
        )
        model = result.scalar_one_or_none()

        if model is None:
            return None

        return self._to_domain(model)

    async def get_by_patient(self, patient_id: str) -> List[InsurancePlan]:
        """Get all insurance plans for a patient."""
        result = await self.session.execute(
            select(InsurancePlanModel)
            .options(selectinload(InsurancePlanModel.payer))
            .where(InsurancePlanModel.patient_id == patient_id)
            .order_by(InsurancePlanModel.is_primary.desc())
        )
        models = result.scalars().all()
        return [self._to_domain(m) for m in models]

    async def get_primary_for_patient(self, patient_id: str) -> Optional[InsurancePlan]:
        """Get the primary insurance plan for a patient."""
        result = await self.session.execute(
            select(InsurancePlanModel)
            .options(selectinload(InsurancePlanModel.payer))
            .where(
                and_(
                    InsurancePlanModel.patient_id == patient_id,
                    InsurancePlanModel.is_primary == True,
                )
            )
        )
        model = result.scalar_one_or_none()

        if model is None:
            return None

        return self._to_domain(model)

    def _to_domain(self, model: InsurancePlanModel) -> InsurancePlan:
        """Convert database model to domain model with decryption."""
        payer_repo = PayerRepository(self.session, self.encryption)

        return InsurancePlan(
            id=model.id,
            patient_id=model.patient_id,
            payer_id=model.payer_id,
            subscriber_id=self.encryption.decrypt(model.subscriber_id_encrypted),
            group_number=(
                self.encryption.decrypt(model.group_number_encrypted)
                if model.group_number_encrypted
                else None
            ),
            relationship=model.relationship,
            is_primary=model.is_primary,
            effective_date=model.effective_date,
            termination_date=model.termination_date,
            created_at=model.created_at,
            payer=payer_repo._to_domain(model.payer) if model.payer else None,
        )


class VerificationRepository(BaseRepository):
    """Repository for verification records."""

    async def create(self, verification: VerificationCreate) -> Verification:
        """Create a new verification record."""
        from src.config.constants import VerificationStatus, VerificationSource, EligibilityStatus

        verification_id = str(uuid4())

        model = VerificationModel(
            id=verification_id,
            patient_id=verification.patient_id,
            insurance_plan_id=verification.insurance_plan_id,
            status=VerificationStatus.PENDING.value,
            source=VerificationSource.MANUAL.value,
            eligibility_status=EligibilityStatus.UNKNOWN.value,
        )

        self.session.add(model)
        await self.session.flush()

        logger.info(
            "Created verification",
            verification_id=verification_id,
            patient_id=verification.patient_id,
        )
        return await self.get_by_id(verification_id)

    async def get_by_id(self, verification_id: str) -> Optional[Verification]:
        """Get a verification by ID."""
        result = await self.session.execute(
            select(VerificationModel)
            .options(selectinload(VerificationModel.benefits))
            .where(VerificationModel.id == verification_id)
        )
        model = result.scalar_one_or_none()

        if model is None:
            return None

        return self._to_domain(model)

    async def get_latest_for_patient(
        self, patient_id: str, insurance_plan_id: Optional[str] = None
    ) -> Optional[Verification]:
        """Get the most recent verification for a patient."""
        query = (
            select(VerificationModel)
            .options(selectinload(VerificationModel.benefits))
            .where(VerificationModel.patient_id == patient_id)
        )

        if insurance_plan_id:
            query = query.where(VerificationModel.insurance_plan_id == insurance_plan_id)

        query = query.order_by(VerificationModel.verification_date.desc()).limit(1)

        result = await self.session.execute(query)
        model = result.scalar_one_or_none()

        if model is None:
            return None

        return self._to_domain(model)

    async def get_by_date_range(
        self,
        start_date: datetime,
        end_date: datetime,
        status: Optional[str] = None,
    ) -> List[Verification]:
        """Get verifications within a date range."""
        query = (
            select(VerificationModel)
            .options(selectinload(VerificationModel.benefits))
            .where(
                and_(
                    VerificationModel.verification_date >= start_date,
                    VerificationModel.verification_date <= end_date,
                )
            )
        )

        if status:
            query = query.where(VerificationModel.status == status)

        query = query.order_by(VerificationModel.verification_date.desc())

        result = await self.session.execute(query)
        models = result.scalars().all()
        return [self._to_domain(m) for m in models]

    async def update_status(
        self,
        verification_id: str,
        status: str,
        eligibility_status: Optional[str] = None,
        error_message: Optional[str] = None,
    ) -> Optional[Verification]:
        """Update verification status."""
        result = await self.session.execute(
            select(VerificationModel).where(VerificationModel.id == verification_id)
        )
        model = result.scalar_one_or_none()

        if model is None:
            return None

        model.status = status
        if eligibility_status:
            model.eligibility_status = eligibility_status
        if error_message:
            model.error_message = error_message

        await self.session.flush()
        return await self.get_by_id(verification_id)

    async def save_benefits(
        self, verification_id: str, benefits: Benefits
    ) -> Verification:
        """Save benefits to a verification."""
        # Get existing benefits or create new
        result = await self.session.execute(
            select(BenefitsModel).where(BenefitsModel.verification_id == verification_id)
        )
        existing = result.scalar_one_or_none()

        if existing:
            # Update existing
            self._update_benefits_model(existing, benefits)
        else:
            # Create new
            benefits_model = BenefitsModel(
                id=str(uuid4()),
                verification_id=verification_id,
            )
            self._update_benefits_model(benefits_model, benefits)
            self.session.add(benefits_model)

        await self.session.flush()
        return await self.get_by_id(verification_id)

    def _update_benefits_model(self, model: BenefitsModel, benefits: Benefits) -> None:
        """Update a BenefitsModel from a Benefits domain object."""
        model.plan_year_start = benefits.plan_year_start
        model.plan_year_end = benefits.plan_year_end
        model.deductible_individual_total = benefits.deductible_individual_total
        model.deductible_individual_remaining = benefits.deductible_individual_remaining
        model.deductible_individual_met = benefits.deductible_individual_met
        model.deductible_family_total = benefits.deductible_family_total
        model.deductible_family_remaining = benefits.deductible_family_remaining
        model.deductible_applies_to_preventive = benefits.deductible_applies_to_preventive
        model.annual_max_total = benefits.annual_max_total
        model.annual_max_remaining = benefits.annual_max_remaining
        model.annual_max_used = benefits.annual_max_used
        model.ortho_lifetime_max = benefits.ortho_lifetime_max
        model.ortho_lifetime_remaining = benefits.ortho_lifetime_remaining
        model.ortho_coverage_percent = benefits.ortho_coverage_percent
        model.ortho_age_limit = benefits.ortho_age_limit
        model.coverage_preventive = benefits.coverage_preventive
        model.coverage_basic = benefits.coverage_basic
        model.coverage_major = benefits.coverage_major
        model.coverage_periodontics = benefits.coverage_periodontics
        model.coverage_endodontics = benefits.coverage_endodontics
        model.coverage_oral_surgery = benefits.coverage_oral_surgery
        model.coverage_implants = benefits.coverage_implants
        model.missing_tooth_clause = benefits.missing_tooth_clause
        model.waiting_period_basic_months = benefits.waiting_period_basic_months
        model.waiting_period_major_months = benefits.waiting_period_major_months
        model.waiting_period_ortho_months = benefits.waiting_period_ortho_months
        model.in_network = benefits.in_network
        model.ppo_fee_schedule = benefits.ppo_fee_schedule

    def _to_domain(self, model: VerificationModel) -> Verification:
        """Convert database model to domain model."""
        from src.config.constants import VerificationStatus, VerificationSource, EligibilityStatus

        benefits = None
        if model.benefits:
            benefits = Benefits(
                id=model.benefits.id,
                verification_id=model.benefits.verification_id,
                plan_year_start=model.benefits.plan_year_start,
                plan_year_end=model.benefits.plan_year_end,
                deductible_individual_total=model.benefits.deductible_individual_total,
                deductible_individual_remaining=model.benefits.deductible_individual_remaining,
                deductible_individual_met=model.benefits.deductible_individual_met,
                deductible_family_total=model.benefits.deductible_family_total,
                deductible_family_remaining=model.benefits.deductible_family_remaining,
                deductible_applies_to_preventive=model.benefits.deductible_applies_to_preventive,
                annual_max_total=model.benefits.annual_max_total,
                annual_max_remaining=model.benefits.annual_max_remaining,
                annual_max_used=model.benefits.annual_max_used,
                ortho_lifetime_max=model.benefits.ortho_lifetime_max,
                ortho_lifetime_remaining=model.benefits.ortho_lifetime_remaining,
                ortho_coverage_percent=model.benefits.ortho_coverage_percent,
                ortho_age_limit=model.benefits.ortho_age_limit,
                coverage_preventive=model.benefits.coverage_preventive,
                coverage_basic=model.benefits.coverage_basic,
                coverage_major=model.benefits.coverage_major,
                coverage_periodontics=model.benefits.coverage_periodontics,
                coverage_endodontics=model.benefits.coverage_endodontics,
                coverage_oral_surgery=model.benefits.coverage_oral_surgery,
                coverage_implants=model.benefits.coverage_implants,
                missing_tooth_clause=model.benefits.missing_tooth_clause,
                waiting_period_basic_months=model.benefits.waiting_period_basic_months,
                waiting_period_major_months=model.benefits.waiting_period_major_months,
                waiting_period_ortho_months=model.benefits.waiting_period_ortho_months,
                in_network=model.benefits.in_network,
                ppo_fee_schedule=model.benefits.ppo_fee_schedule,
            )

        return Verification(
            id=model.id,
            patient_id=model.patient_id,
            insurance_plan_id=model.insurance_plan_id,
            verification_date=model.verification_date,
            status=VerificationStatus(model.status),
            source=VerificationSource(model.source),
            eligibility_status=EligibilityStatus(model.eligibility_status),
            coverage_effective_date=model.coverage_effective_date,
            coverage_termination_date=model.coverage_termination_date,
            error_message=model.error_message,
            verified_by=model.verified_by,
            created_at=model.created_at,
            benefits=benefits,
        )


class AuditLogRepository:
    """
    Repository for audit log entries.

    Note: This is append-only - no update or delete methods.
    """

    def __init__(self, session: AsyncSession, encryption: Optional[EncryptionService] = None):
        self.session = session
        self.encryption = encryption

    async def write(
        self,
        entry_id: str,
        timestamp: datetime,
        user_id: str,
        action: str,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        ip_address: Optional[str] = None,
        details_encrypted: Optional[bytes] = None,
        success: bool = True,
    ) -> None:
        """Write an audit log entry."""
        model = AuditLogModel(
            id=entry_id,
            timestamp=timestamp,
            user_id=user_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            ip_address=ip_address,
            details_encrypted=details_encrypted,
            success=success,
        )

        self.session.add(model)
        await self.session.flush()

    async def get_by_date_range(
        self,
        start_date: datetime,
        end_date: datetime,
        user_id: Optional[str] = None,
        action: Optional[str] = None,
        limit: int = 1000,
    ) -> Sequence[AuditLogModel]:
        """Query audit logs by date range."""
        query = select(AuditLogModel).where(
            and_(
                AuditLogModel.timestamp >= start_date,
                AuditLogModel.timestamp <= end_date,
            )
        )

        if user_id:
            query = query.where(AuditLogModel.user_id == user_id)
        if action:
            query = query.where(AuditLogModel.action == action)

        query = query.order_by(AuditLogModel.timestamp.desc()).limit(limit)

        result = await self.session.execute(query)
        return result.scalars().all()

    async def get_by_resource(
        self,
        resource_type: str,
        resource_id: str,
        limit: int = 100,
    ) -> Sequence[AuditLogModel]:
        """Get audit logs for a specific resource."""
        result = await self.session.execute(
            select(AuditLogModel)
            .where(
                and_(
                    AuditLogModel.resource_type == resource_type,
                    AuditLogModel.resource_id == resource_id,
                )
            )
            .order_by(AuditLogModel.timestamp.desc())
            .limit(limit)
        )
        return result.scalars().all()
