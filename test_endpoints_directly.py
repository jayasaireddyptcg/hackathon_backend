"""
Test endpoints directly to see actual errors
"""
import asyncio
from datetime import datetime, timezone
import uuid

from app.infrastructure.database.session import AsyncSessionLocal
from app.api.doctor.dashboard_routes import get_dashboard_overview
from app.api.doctor.discharge_routes import generate_discharge_summary
from app.api.doctor.prior_auth_routes import initiate_prior_auth
from app.api.admin.audit_routes import get_audit_logs
from app.api.admin.analytics_routes import get_analytics


async def test_endpoints():
    """Test endpoints directly"""
    
    async with AsyncSessionLocal() as db:
        current_user = {
            "id": "37826dab-eed6-4200-a7e7-21b872463495",
            "tenant_id": "default-clinic",
            "role": "doctor"
        }
        
        print("=== Testing Dashboard ===")
        try:
            result = await get_dashboard_overview(db=db, current_user=current_user)
            print(f"✓ Dashboard works: {result}")
        except Exception as e:
            print(f"✗ Dashboard error: {e}")
            import traceback
            traceback.print_exc()
        
        print("\n=== Testing Discharge Generate ===")
        try:
            payload = {"encounter_id": "test-encounter-001"}
            result = await generate_discharge_summary(payload=payload, db=db, current_user=current_user)
            print(f"✓ Discharge works: {result}")
        except Exception as e:
            print(f"✗ Discharge error: {e}")
            import traceback
            traceback.print_exc()
        
        print("\n=== Testing Prior Auth ===")
        try:
            payload = {
                "encounter_id": "test-encounter-001",
                "patient_name": "Test Patient",
                "insurance_provider": "Test Insurance",
                "procedure_code": "99213",
                "procedure_description": "Office visit",
                "clinical_rationale": "Medical necessity"
            }
            result = await initiate_prior_auth(payload=payload, db=db, current_user=current_user)
            print(f"✓ Prior Auth works: {result}")
        except Exception as e:
            print(f"✗ Prior Auth error: {e}")
            import traceback
            traceback.print_exc()
        
        print("\n=== Testing Admin Audit ===")
        admin_user = {
            "id": "admin-id",
            "tenant_id": "default-clinic",
            "role": "admin"
        }
        try:
            result = await get_audit_logs(db=db, current_user=admin_user)
            print(f"✓ Audit works: {result}")
        except Exception as e:
            print(f"✗ Audit error: {e}")
            import traceback
            traceback.print_exc()
        
        print("\n=== Testing Admin Analytics ===")
        try:
            result = await get_analytics(db=db, current_user=admin_user)
            print(f"✓ Analytics works: {result}")
        except Exception as e:
            print(f"✗ Analytics error: {e}")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_endpoints())
