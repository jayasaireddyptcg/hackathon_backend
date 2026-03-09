"""
Check what's causing the 500 errors
"""
import asyncio
import sys
from sqlalchemy import select

from app.infrastructure.database.session import AsyncSessionLocal
from app.models.patient import Patient
from app.models.encounter import Encounter
from app.models.note import Note
from app.models.coding import Coding
from app.models.discharge_summary import DischargeSummary
from app.models.prior_auth import PriorAuth
from app.models.audit_log import AuditLog


async def check_models():
    """Check model attributes"""
    
    print("=== Checking Model Attributes ===\n")
    
    # Check Patient model
    print("Patient model columns:")
    for col in Patient.__table__.columns:
        print(f"  - {col.name}: {col.type}")
    
    print("\nEncounter model columns:")
    for col in Encounter.__table__.columns:
        print(f"  - {col.name}: {col.type}")
    
    print("\nNote model columns:")
    for col in Note.__table__.columns:
        print(f"  - {col.name}: {col.type}")
    
    print("\nCoding model columns:")
    for col in Coding.__table__.columns:
        print(f"  - {col.name}: {col.type}")
    
    print("\nDischargeSummary model columns:")
    for col in DischargeSummary.__table__.columns:
        print(f"  - {col.name}: {col.type}")
    
    print("\nPriorAuth model columns:")
    for col in PriorAuth.__table__.columns:
        print(f"  - {col.name}: {col.type}")
    
    print("\nAuditLog model columns:")
    for col in AuditLog.__table__.columns:
        print(f"  - {col.name}: {col.type}")


if __name__ == "__main__":
    asyncio.run(check_models())
