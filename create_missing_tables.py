"""
Create missing database tables
"""
import asyncio
from sqlalchemy import text

from app.infrastructure.database.session import AsyncSessionLocal


async def create_tables():
    """Create missing tables"""
    
    async with AsyncSessionLocal() as db:
        print("=== Creating Missing Tables ===\n")
        
        # Create codings table
        print("1. Creating codings table...")
        await db.execute(text("""
            CREATE TABLE IF NOT EXISTS codings (
                id VARCHAR PRIMARY KEY,
                note_id VARCHAR NOT NULL REFERENCES notes(id),
                code_type VARCHAR NOT NULL,
                code VARCHAR NOT NULL,
                description VARCHAR NOT NULL,
                confidence VARCHAR NOT NULL,
                created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL
            )
        """))
        print("   ✓ Codings table created")
        
        # Create discharge_summaries table
        print("\n2. Creating discharge_summaries table...")
        await db.execute(text("""
            CREATE TABLE IF NOT EXISTS discharge_summaries (
                id VARCHAR PRIMARY KEY,
                encounter_id VARCHAR NOT NULL REFERENCES encounters(id),
                doctor_id VARCHAR NOT NULL REFERENCES users(id),
                tenant_id VARCHAR NOT NULL,
                status VARCHAR NOT NULL,
                admission_date TIMESTAMP WITHOUT TIME ZONE,
                discharge_date TIMESTAMP WITHOUT TIME ZONE,
                chief_complaint TEXT,
                hospital_course TEXT,
                discharge_diagnosis TEXT,
                discharge_condition VARCHAR,
                discharge_disposition VARCHAR,
                discharge_instructions TEXT,
                medications JSON,
                created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
                updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL
            )
        """))
        print("   ✓ Discharge summaries table created")
        
        # Create prior_auth table
        print("\n3. Creating prior_auth table...")
        await db.execute(text("""
            CREATE TABLE IF NOT EXISTS prior_auth (
                id VARCHAR PRIMARY KEY,
                encounter_id VARCHAR REFERENCES encounters(id),
                doctor_id VARCHAR NOT NULL REFERENCES users(id),
                tenant_id VARCHAR NOT NULL,
                patient_name VARCHAR NOT NULL,
                patient_dob VARCHAR,
                insurance_provider VARCHAR NOT NULL,
                insurance_member_id VARCHAR,
                procedure_code VARCHAR,
                procedure_description TEXT,
                diagnosis_codes JSON,
                clinical_rationale TEXT,
                status VARCHAR NOT NULL,
                generated_letter TEXT,
                created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
                updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL
            )
        """))
        print("   ✓ Prior auth table created")
        
        # Create audit_logs table
        print("\n4. Creating audit_logs table...")
        await db.execute(text("""
            CREATE TABLE IF NOT EXISTS audit_logs (
                id VARCHAR PRIMARY KEY,
                user_id VARCHAR NOT NULL,
                action VARCHAR NOT NULL,
                resource_type VARCHAR NOT NULL,
                resource_id VARCHAR NOT NULL,
                created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL
            )
        """))
        print("   ✓ Audit logs table created")
        
        await db.commit()
        print("\n=== All Tables Created Successfully ===")


if __name__ == "__main__":
    asyncio.run(create_tables())
