#!/usr/bin/env python3
"""
Test script to verify that the NeonDB SSL configuration fix works properly.
This script tests the database connection and authentication functionality.
"""

import asyncio
import os
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database import get_session, engine
from app.api.auth import authenticate_user, get_password_hash
from app.models.user import User, UserCreate
from sqlmodel import select
from app.config import settings

async def test_database_connection():
    """Test if the database connection works without SSL errors."""
    print("Testing database connection...")
    try:
        async with AsyncSession(engine) as session:
            # Simple query to test connection
            result = await session.execute(select(1))
            value = result.scalar()
            print(f"[SUCCESS] Database connection successful! Query result: {value}")
            return True
    except Exception as e:
        print(f"[FAILED] Database connection failed: {str(e)}")
        return False

async def test_user_operations():
    """Test user creation and authentication."""
    print("\nTesting user operations...")
    try:
        async with AsyncSession(engine) as session:
            # Check if test user already exists
            existing_user_result = await session.execute(
                select(User).where(User.username == "testuser")
            )
            existing_user = existing_user_result.scalar_one_or_none()

            if existing_user:
                print("Test user already exists, skipping creation...")
            else:
                # Create a test user
                hashed_pw = get_password_hash("testpassword")
                test_user = User(
                    username="testuser",
                    email="test@example.com",
                    first_name="Test",
                    last_name="User",
                    hashed_password=hashed_pw
                )

                session.add(test_user)
                await session.commit()
                print("[SUCCESS] Test user created successfully!")

            # Try to authenticate the user
            authenticated_user = await authenticate_user(session, "testuser", "testpassword")
            if authenticated_user:
                print("[SUCCESS] User authentication successful!")
                return True
            else:
                print("[FAILED] User authentication failed!")
                return False

    except Exception as e:
        print(f"[FAILED] User operations failed: {str(e)}")
        return False

async def main():
    print("NeonDB SSL Configuration Test")
    print("=" * 40)

    # Check if DATABASE_URL is configured
    if not settings.database_url:
        print("[FAILED] DATABASE_URL not configured in settings!")
        return

    print(f"Database URL: {settings.database_url}")
    print()

    # Test database connection
    db_success = await test_database_connection()

    if db_success:
        # Test user operations
        auth_success = await test_user_operations()

        if auth_success:
            print("\n[SUCCESS] All tests passed! NeonDB SSL configuration is working correctly.")
        else:
            print("\n[FAILED] Authentication tests failed.")
    else:
        print("\n[FAILED] Database connection tests failed.")

if __name__ == "__main__":
    asyncio.run(main())