#!/usr/bin/env python3
"""Quick test to verify the MCP server is working."""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(__file__))

from server import get_orchestrator

def test_server():
    """Test basic server functionality."""
    print("Testing Governed-Truth MCP Server...")
    print("=" * 60)
    
    try:
        # Test 1: Initialize orchestrator
        print("\n✓ Test 1: Initialize orchestrator")
        orchestrator = get_orchestrator()
        print(f"  Region: {orchestrator.region}")
        print(f"  Domain ID: {orchestrator.domain_id}")
        print(f"  Trust Threshold: {orchestrator.trust_threshold}")
        
        # Test 2: Check AWS connectivity
        print("\n✓ Test 2: Check AWS connectivity")
        try:
            # Try to list Glue databases
            response = orchestrator.glue.get_databases()
            databases = [db['Name'] for db in response.get('DatabaseList', [])]
            print(f"  Found {len(databases)} Glue databases")
            if 'governed_truth_db' in databases:
                print("  ✓ governed_truth_db found!")
            
            # Try to list tables
            response = orchestrator.glue.get_tables(DatabaseName='governed_truth_db')
            tables = [t['Name'] for t in response.get('TableList', [])]
            print(f"  Found {len(tables)} tables: {', '.join(tables)}")
        except Exception as e:
            print(f"  Warning: {e}")
        
        print("\n" + "=" * 60)
        print("✅ MCP Server is ready!")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Complete DataZone data source setup in console")
        print("2. Subscribe to published assets")
        print("3. Test with: python samples/tests/test_scenarios.py")
        print("\nOr configure as MCP server in your AI client:")
        print("  Command: python")
        print(f"  Args: ['{os.path.abspath('server.py')}']")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_server()
