#!/usr/bin/env python3
"""
Quick test script for Web UI endpoints.
"""

import requests
import json

BASE_URL = "http://localhost:5000"

def test_discover():
    """Test discover endpoint."""
    print("\n" + "="*70)
    print("TEST 1: Discover Assets")
    print("="*70)
    
    response = requests.post(
        f"{BASE_URL}/api/discover",
        json={"search_query": "", "glossary_terms": []}
    )
    
    data = response.json()
    print(f"Status: {response.status_code}")
    print(f"Success: {data.get('success')}")
    print(f"Total Count: {data.get('total_count')}")
    print(f"Assets Found: {len(data.get('assets', []))}")
    
    if data.get('assets'):
        for asset in data['assets'][:3]:
            print(f"  - {asset['name']} (Quality: {asset.get('quality_score', 0)*100:.0f}%)")
    
    return data.get('success', False)

def test_validate():
    """Test validate endpoint."""
    print("\n" + "="*70)
    print("TEST 2: Validate Quality")
    print("="*70)
    
    response = requests.post(
        f"{BASE_URL}/api/validate",
        json={"asset_id": "semantic_demo_db.orders"}
    )
    
    data = response.json()
    print(f"Status: {response.status_code}")
    print(f"Success: {data.get('success')}")
    
    if data.get('success'):
        gov = data.get('governance', {})
        print(f"Quality Score: {gov.get('quality_score', 0)*100:.0f}%")
        print(f"Trust Gate: {'PASS' if gov.get('trust_gate_passed') else 'FAIL'}")
        print(f"Allowed: {data.get('allowed')}")
    else:
        print(f"Error: {data.get('error')}")
    
    return data.get('success', False)

def test_metadata():
    """Test metadata endpoint."""
    print("\n" + "="*70)
    print("TEST 3: Get Metadata")
    print("="*70)
    
    response = requests.post(
        f"{BASE_URL}/api/metadata",
        json={"asset_id": "semantic_demo_db.customers"}
    )
    
    data = response.json()
    print(f"Status: {response.status_code}")
    print(f"Success: {data.get('success')}")
    
    if data.get('success'):
        asset = data.get('asset', {})
        print(f"Asset: {asset.get('name')}")
        print(f"Columns: {len(asset.get('columns', []))}")
        print(f"Quality: {data.get('governance', {}).get('quality_score', 0)*100:.0f}%")
    else:
        print(f"Error: {data.get('error')}")
    
    return data.get('success', False)

def test_query_template():
    """Test query template endpoint."""
    print("\n" + "="*70)
    print("TEST 4: Get Query Template")
    print("="*70)
    
    response = requests.post(
        f"{BASE_URL}/api/query_template",
        json={
            "asset_id": "semantic_demo_db.orders",
            "columns": ["customer_id", "amount", "order_date"]
        }
    )
    
    data = response.json()
    print(f"Status: {response.status_code}")
    print(f"Success: {data.get('success')}")
    
    if data.get('success'):
        print(f"Query Type: {data.get('query_type')}")
        print(f"Query: {data.get('query')[:100]}...")
    else:
        print(f"Error: {data.get('error')}")
    
    return data.get('success', False)

def test_relationships():
    """Test relationships endpoint."""
    print("\n" + "="*70)
    print("TEST 5: Discover Relationships")
    print("="*70)
    
    response = requests.post(
        f"{BASE_URL}/api/relationships",
        json={"asset_id": "semantic_demo_db.orders"}
    )
    
    data = response.json()
    print(f"Status: {response.status_code}")
    print(f"Success: {data.get('success')}")
    
    if data.get('success'):
        print(f"Nodes: {len(data.get('nodes', []))}")
        print(f"Edges: {len(data.get('edges', []))}")
        
        for edge in data.get('edges', [])[:3]:
            print(f"  - {edge['source_id']} → {edge['target_id']} ({edge['relationship_type']})")
    else:
        print(f"Error: {data.get('error')}")
    
    return data.get('success', False)

def main():
    """Run all tests."""
    print("\n" + "="*70)
    print("🧪 WEB UI ENDPOINT TESTS")
    print("="*70)
    print(f"Testing: {BASE_URL}")
    
    results = {
        "Discover": test_discover(),
        "Validate": test_validate(),
        "Metadata": test_metadata(),
        "Query Template": test_query_template(),
        "Relationships": test_relationships()
    }
    
    print("\n" + "="*70)
    print("📊 TEST RESULTS")
    print("="*70)
    
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{test_name:20s} {status}")
    
    total = len(results)
    passed = sum(results.values())
    
    print("\n" + "="*70)
    print(f"Total: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 ALL TESTS PASSED! Web UI is ready!")
    else:
        print("⚠️  Some tests failed. Check errors above.")
    
    print("="*70)

if __name__ == "__main__":
    main()
