#!/usr/bin/env python3
"""
Test script to verify that the Todo API endpoints are accessible without 404 errors.
"""

import asyncio
import sys
import os

# Add the app directory to the path so we can import modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

try:
    from fastapi.testclient import TestClient
    from app.main import app

    def test_api_routes():
        """Test if the API routes are properly registered."""
        print("Testing API routes...")

        # Create a test client
        client = TestClient(app)

        # Test the root endpoint
        response = client.get("/")
        print(f"Root endpoint: {response.status_code} - {response.json()}")

        # Test the health endpoint
        response = client.get("/health")
        print(f"Health endpoint: {response.status_code} - {response.json()}")

        # Test the todos endpoint (without authentication to see if route exists)
        # This will likely return 401 (Unauthorized) if route exists but auth fails
        # Or 404 if route doesn't exist
        response = client.get("/api/v1/todos/")
        print(f"Todos GET endpoint: {response.status_code}")
        if response.status_code == 401:
            print("  -> Route exists but requires authentication (expected)")
        elif response.status_code == 404:
            print("  -> Route does not exist (problem!)")
        else:
            print(f"  -> Unexpected status: {response.text[:200]}")

        # Test the todos POST endpoint
        response = client.post("/api/v1/todos/", json={"title": "test"})
        print(f"Todos POST endpoint: {response.status_code}")
        if response.status_code == 401:
            print("  -> Route exists but requires authentication (expected)")
        elif response.status_code == 404:
            print("  -> Route does not exist (problem!)")
        else:
            print(f"  -> Unexpected status: {response.text[:200]}")

        # Test auth endpoints
        response = client.post("/auth/login", json={"username": "test", "password": "test"})
        print(f"Auth login endpoint: {response.status_code}")

        response = client.post("/auth/register", json={"username": "test", "password": "test", "email": "test@test.com"})
        print(f"Auth register endpoint: {response.status_code}")

    if __name__ == "__main__":
        test_api_routes()

except ImportError as e:
    print(f"Import error: {e}")
    print("This suggests there might be import issues in the application.")
except Exception as e:
    print(f"Error during testing: {e}")