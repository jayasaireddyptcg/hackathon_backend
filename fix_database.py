"""
Fix database issues for MedAI platform
"""
import asyncio
from sqlalchemy import select
from passlib.context import CryptContext
from datetime import datetime
import uuid

from app.infrastructure.database.session import AsyncSessionLocal
from app.models.user import User
from app.models.patient import Patient
from app.models.encounter import Encounter

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


async def fix_database():
    """Fix all database issues"""
    
    async with AsyncSessionLocal() as db:
        print("=== Checking Database ===\n")
        
        # 1. Check and create admin user
        print("1. Checking admin user...")
        admin_result = await db.execute(
            select(User).where(User.email == "admin@medai.com")
        )
        admin = admin_result.scalar_one_or_none()
        
        if not admin:
            print("   Creating admin user...")
            admin = User(
                id=str(uuid.uuid4()),
                tenant_id="default-clinic",
                email="admin@medai.com",
                password_hash=pwd_context.hash("password123"),
                first_name="Admin",
                last_name="User",
                role="admin",
                npi_number=None,
                is_active=True,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )
            db.add(admin)
            await db.commit()
            print("   ✓ Admin user created")
        else:
            print(f"   ✓ Admin user exists: {admin.email}")
        
        # 2. Check doctor user
        print("\n2. Checking doctor user...")
        doctor_result = await db.execute(
            select(User).where(User.email == "jay@ptcg.in")
        )
        doctor = doctor_result.scalar_one_or_none()
        
        if doctor:
            print(f"   ✓ Doctor user exists: {doctor.email} (ID: {doctor.id})")
            doctor_id = doctor.id
        else:
            print("   ✗ Doctor user not found")
            doctor_id = None
        
        # 3. Check if doctor has patients
        if doctor_id:
            print("\n3. Checking patients...")
            patients_result = await db.execute(
                select(Patient).where(Patient.tenant_id == "default-clinic")
            )
            patients = patients_result.scalars().all()
            print(f"   Found {len(patients)} patients")
            
            if len(patients) == 0:
                print("   Creating test patient...")
                patient = Patient(
                    id=str(uuid.uuid4()),
                    tenant_id="default-clinic",
                    mrn="MRN-001",
                    first_name="John",
                    last_name="Doe",
                    gender="male",
                    date_of_birth="1980-01-01",
                    phone="555-0100",
                    email="john.doe@example.com",
                    created_at=datetime.now(timezone.utc),
                    updated_at=datetime.now(timezone.utc),
                )
                db.add(patient)
                await db.commit()
                await db.refresh(patient)
                print(f"   ✓ Test patient created (ID: {patient.id})")
                patient_id = patient.id
            else:
                patient_id = patients[0].id
                print(f"   ✓ Using patient ID: {patient_id}")
            
            # 4. Check encounters
            print("\n4. Checking encounters...")
            encounters_result = await db.execute(
                select(Encounter).where(Encounter.doctor_id == doctor_id)
            )
            encounters = encounters_result.scalars().all()
            print(f"   Found {len(encounters)} encounters")
            
            if len(encounters) == 0:
                print("   Creating test encounter...")
                encounter = Encounter(
                    id="test-encounter-001",
                    tenant_id="default-clinic",
                    patient_id=patient_id,
                    doctor_id=doctor_id,
                    encounter_type="outpatient",
                    status="completed",
                    started_at=datetime.utcnow(),
                    ended_at=datetime.utcnow(),
                    created_at=datetime.utcnow(),
                )
                db.add(encounter)
                await db.commit()
                print("   ✓ Test encounter created")
            else:
                print(f"   ✓ Encounters exist")
        
        print("\n=== Database Fix Complete ===")


if __name__ == "__main__":
    asyncio.run(fix_database())
