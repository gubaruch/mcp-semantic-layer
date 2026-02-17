#!/usr/bin/env python3
"""
Test AG-UI integration with Strands agent.
Validates that the backend is properly configured.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

import requests
import json
from dotenv import load_dotenv

load_dotenv()

def test_backend_health():
    """Test that the backend server is running."""
    print("=" * 70)
    print("TEST 1: Backend Health Check")
    print("=" * 70)
    
    try:
        response = requests.get("http://localhost:8000/")
        print(f"✅ Backend is running (status: {response.status_code})")
        return True
    except requests.exceptions.ConnectionError:
        print("❌ Backend is not running")
        print("   Start it with: python strands_agui_agent.py")
        return False


def test_copilotkit_endpoint():
    """Test that the CopilotKit endpoint exists."""
    print("\n" + "=" * 70)
    print("TEST 2: CopilotKit Endpoint")
    print("=" * 70)
    
    try:
        # AG-UI endpoints typically expect POST with specific format
        response = requests.options("http://localhost:8000/copilotkit")
        print(f"✅ /copilotkit endpoint exists (status: {response.status_code})")
        
        # Check CORS headers
        if 'Access-Control-Allow-Origin' in response.headers:
            print(f"✅ CORS is enabled: {response.headers['Access-Control-Allow-Origin']}")
        else:
            print("⚠️  CORS headers not found (may cause frontend issues)")
        
        return True
    except Exception as e:
        print(f"❌ Error checking endpoint: {e}")
        return False


def test_agent_tools():
    """Test that agent tools are properly registered."""
    print("\n" + "=" * 70)
    print("TEST 3: Agent Tools Registration")
    print("=" * 70)
    
    # Import the agent module
    try:
        import strands_agui_agent
        
        # Check that tools are defined
        expected_tools = [
            'semantic_discover',
            'semantic_validate',
            'semantic_get_metadata',
            'semantic_generate_metadata',
            'semantic_auto_generate',
            'semantic_discover_relationships',
            'semantic_get_query_template'
        ]
        
        # Get agent tools
        agent_tools = [tool.name for tool in strands_agui_agent.agent.tools]
        
        print(f"Found {len(agent_tools)} tools:")
        for tool_name in agent_tools:
            if tool_name in expected_tools:
                print(f"  ✅ {tool_name}")
            else:
                print(f"  ⚠️  {tool_name} (unexpected)")
        
        # Check for missing tools
        missing = set(expected_tools) - set(agent_tools)
        if missing:
            print(f"\n❌ Missing tools: {', '.join(missing)}")
            return False
        
        print(f"\n✅ All {len(expected_tools)} semantic layer tools registered")
        return True
        
    except Exception as e:
        print(f"❌ Error checking tools: {e}")
        return False


def test_semantic_layer_connection():
    """Test that semantic layer is accessible."""
    print("\n" + "=" * 70)
    print("TEST 4: Semantic Layer Connection")
    print("=" * 70)
    
    try:
        import strands_agui_agent
        
        # Try to discover assets
        result = strands_agui_agent.semantic_discover()
        
        if result.get('success'):
            asset_count = len(result.get('assets', []))
            print(f"✅ Semantic layer connected")
            print(f"   Found {asset_count} assets")
            
            if asset_count > 0:
                print(f"\n   Sample assets:")
                for asset in result['assets'][:3]:
                    quality = asset.get('quality_score', 0) * 100
                    status = "✅" if asset.get('trust_gate_passed') else "⚠️"
                    print(f"   {status} {asset['name']} (Quality: {quality:.0f}%)")
            
            return True
        else:
            print(f"❌ Semantic layer error: {result.get('error')}")
            return False
            
    except Exception as e:
        print(f"❌ Error connecting to semantic layer: {e}")
        return False


def test_aws_credentials():
    """Test that AWS credentials are configured."""
    print("\n" + "=" * 70)
    print("TEST 5: AWS Credentials")
    print("=" * 70)
    
    try:
        import boto3
        
        # Try to get caller identity
        sts = boto3.client('sts')
        identity = sts.get_caller_identity()
        
        print(f"✅ AWS credentials configured")
        print(f"   Account: {identity['Account']}")
        print(f"   User/Role: {identity['Arn'].split('/')[-1]}")
        
        # Check Bedrock access
        bedrock = boto3.client('bedrock-runtime', region_name=os.environ.get('AWS_REGION', 'us-east-1'))
        print(f"✅ Bedrock client initialized")
        
        return True
        
    except Exception as e:
        print(f"❌ AWS credentials error: {e}")
        print("   Configure with: aws configure")
        return False


def print_summary(results):
    """Print test summary."""
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    
    total = len(results)
    passed = sum(results.values())
    
    for test_name, passed_test in results.items():
        status = "✅ PASS" if passed_test else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Ready to use AG-UI.")
        print("\nNext steps:")
        print("1. Keep backend running: python strands_agui_agent.py")
        print("2. Create frontend: npx copilotkit create -f aws-strands-py")
        print("3. Start frontend: cd semantic-layer-ui && npm run dev")
        print("4. Open browser: http://localhost:3000")
    else:
        print("\n⚠️  Some tests failed. Check the errors above.")


if __name__ == "__main__":
    print("\n" + "=" * 70)
    print("AG-UI INTEGRATION TEST SUITE")
    print("=" * 70)
    print("\nThis will validate your AG-UI backend setup.")
    print("Make sure the backend is running: python strands_agui_agent.py\n")
    
    input("Press Enter to start tests...")
    
    results = {
        "Backend Health": test_backend_health(),
        "CopilotKit Endpoint": test_copilotkit_endpoint(),
        "Agent Tools": test_agent_tools(),
        "Semantic Layer": test_semantic_layer_connection(),
        "AWS Credentials": test_aws_credentials()
    }
    
    print_summary(results)
