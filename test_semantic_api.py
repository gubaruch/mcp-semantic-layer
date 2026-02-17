#!/usr/bin/env python3
"""Test semantic layer API endpoints directly."""

import requests
import json

BASE_URL = "http://localhost:5000"

def test_discover():
    """Test discover endpoint."""
    print("\n=== Testing /discover ===")
    response = requests.post(
        f"{BASE_URL}/discover",
        json={
            "search_query": "orders",
            "glossary_terms": None
        }
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_validate():
    """Test validate endpoint."""
    print("\n=== Testing /validate ===")
    # First discover to get an asset ID
    discover_response = requests.post(
        f"{BASE_URL}/discover",
        json={"search_query": "orders"}
    )
    
    if discover_response.status_code == 200:
        assets = discover_response.json().get("assets", [])
        if assets:
            asset_id = assets[0]["id"]
            print(f"Testing with asset_id: {asset_id}")
            
            response = requests.post(
                f"{BASE_URL}/validate/{asset_id}",
                json={"operation": "read"}
            )
            print(f"Status: {response.status_code}")
            print(f"Response: {json.dumps(response.json(), indent=2)}")
        else:
            print("No assets found to validate")
    else:
        print(f"Discovery failed: {discover_response.status_code}")

def test_health():
    """Test health endpoint."""
    print("\n=== Testing /health ===")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text}")
    except requests.exceptions.RequestException as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    print("Testing Semantic Layer API")
    print(f"Base URL: {BASE_URL}")
    
    # Test health first
    test_health()
    
    # Test discover
    test_discover()
    
    # Test validate
    test_validate()
