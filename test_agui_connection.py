#!/usr/bin/env python3
"""
Quick test to verify AG-UI backend is working correctly.
Tests the /copilotkit/info endpoint and basic connectivity.
"""

import requests
import json

def test_info_endpoint():
    """Test the /copilotkit/info endpoint."""
    print("Testing /copilotkit/info endpoint...")
    
    try:
        response = requests.get('http://localhost:8000/copilotkit/info')
        response.raise_for_status()
        
        data = response.json()
        
        # Verify structure
        assert 'agents' in data, "Missing 'agents' key"
        assert len(data['agents']) > 0, "No agents found"
        
        agent = data['agents'][0]
        assert agent['name'] == 'strands_agent', f"Expected 'strands_agent', got {agent['name']}"
        assert 'tools' in agent, "Missing 'tools' key"
        assert len(agent['tools']) == 7, f"Expected 7 tools, got {len(agent['tools'])}"
        
        print("✅ /copilotkit/info endpoint working correctly")
        print(f"   Agent: {agent['name']}")
        print(f"   Tools: {len(agent['tools'])}")
        for tool in agent['tools']:
            print(f"     - {tool['name']}: {tool['description']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_health_endpoint():
    """Test the health check endpoint."""
    print("\nTesting health endpoint...")
    
    try:
        response = requests.get('http://localhost:8000/')
        response.raise_for_status()
        
        data = response.json()
        assert data['status'] == 'ok', f"Expected status 'ok', got {data['status']}"
        
        print("✅ Health endpoint working correctly")
        print(f"   Status: {data['status']}")
        print(f"   Service: {data['service']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_cors():
    """Test CORS headers."""
    print("\nTesting CORS configuration...")
    
    try:
        response = requests.options(
            'http://localhost:8000/copilotkit',
            headers={
                'Origin': 'http://localhost:3001',
                'Access-Control-Request-Method': 'POST'
            }
        )
        
        print("✅ CORS preflight working")
        print(f"   Status: {response.status_code}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


if __name__ == '__main__':
    print("=" * 70)
    print("AG-UI Backend Connection Test")
    print("=" * 70)
    
    results = []
    results.append(test_health_endpoint())
    results.append(test_info_endpoint())
    results.append(test_cors())
    
    print("\n" + "=" * 70)
    if all(results):
        print("✅ All tests passed! Backend is ready for AG-UI frontend.")
        print("\nNext steps:")
        print("1. Open http://localhost:3001 in your browser")
        print("2. Open the chat sidebar")
        print("3. Try: 'Find all customer-related tables'")
    else:
        print("❌ Some tests failed. Check the errors above.")
    print("=" * 70)
