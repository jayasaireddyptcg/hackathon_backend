"""
Check which tables exist in the database
"""
import asyncio
from sqlalchemy import text

from app.infrastructure.database.session import AsyncSessionLocal


async def check_tables():
    """Check existing tables"""
    
    async with AsyncSessionLocal() as db:
        result = await db.execute(text("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name
        """))
        
        tables = result.fetchall()
        
        print("=== Existing Tables ===")
        for table in tables:
            print(f"  - {table[0]}")


if __name__ == "__main__":
    asyncio.run(check_tables())
