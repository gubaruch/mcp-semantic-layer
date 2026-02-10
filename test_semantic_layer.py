#!/usr/bin/env python3
"""
Test script for AWS Semantic Layer MCP Server.

Demonstrates the semantic layer workflow:
1. Discover assets by business terms
2. Validate quality (Trust Gate)
3. Get SQL template
4. Execute via AWS Data Processing MCP (simulated)
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

from orchestrator_semantic import SemanticLayerOrchestrator

def print_section(title):
    """Print a section header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)

def test_semantic_layer():
    """Test the semantic layer workflow."""
    
    print_section("AWS SEMANTIC LAYER MCP SERVER - TEST")
    
    # Initialize orchestrator
    print("\n📦 Initializing Semantic Layer Orchestrator...")
    orchestrator = SemanticLayerOrchestrator(trust_threshold=0.85)
    print(f"   ✓ Domain ID: {orchestrator.domain_id}")
    print(f"   ✓ Trust Threshold: {orchestrator.trust_threshold}")
    
    # Test 1: Discover Assets
    print_section("TEST 1: Discover Assets by Business Terms")
    print("\n🔍 Searching for 'customer' data...")
    
    try:
        assets = orchestrator.discover_assets(search_query="customer")
        print(f"\n✓ Found {len(assets)} assets:")
        
        for asset in assets:
            status_icon = "✅" if asset.quality_assessment.passed else "❌"
            print(f"\n{status_icon} {asset.name}")
            print(f"   Asset ID: {asset.asset_id}")
            print(f"   Description: {asset.description[:80]}...")
            print(f"   Quality Score: {asset.quality_assessment.score:.2f}")
            print(f"   Status: {'TRUSTED' if asset.quality_assessment.passed else 'UNSAFE'}")
            print(f"   Glossary Terms: {', '.join(asset.glossary_terms[:3])}")
            print(f"   Owner: {asset.owner}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return
    
    # Test 2: Validate Query Access (Trust Gate) - PASS
    print_section("TEST 2: Validate Query Access - TRUSTED Asset")
    
    trusted_asset = [a for a in assets if a.quality_assessment.passed][0]
    print(f"\n🔒 Checking Trust Gate for: {trusted_asset.name}")
    
    try:
        validation = orchestrator.validate_query_access(trusted_asset.asset_id)
        
        if validation["allowed"]:
            print(f"\n✅ TRUST GATE PASSED")
            print(f"   Quality Score: {validation['quality_score']:.2f}")
            print(f"   Threshold: {validation['trust_threshold']}")
            print(f"   Message: {validation['message']}")
        else:
            print(f"\n❌ TRUST GATE BLOCKED")
            print(f"   Reason: {validation['reason']}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Test 3: Validate Query Access (Trust Gate) - FAIL
    print_section("TEST 3: Validate Query Access - UNSAFE Asset")
    
    unsafe_asset = [a for a in assets if not a.quality_assessment.passed][0]
    print(f"\n🔒 Checking Trust Gate for: {unsafe_asset.name}")
    
    try:
        validation = orchestrator.validate_query_access(unsafe_asset.asset_id)
        
        if validation["allowed"]:
            print(f"\n✅ TRUST GATE PASSED")
        else:
            print(f"\n❌ TRUST GATE BLOCKED")
            print(f"   Reason: {validation['reason']}")
            print(f"   Quality Score: {validation['quality_score']:.2f}")
            print(f"   Threshold: {validation['trust_threshold']}")
            print(f"   Failed Rules: {len(validation['failed_rules'])}")
            for rule in validation['failed_rules'][:2]:
                print(f"      - {rule['rule']}: {rule['result']}")
            print(f"   Corrective Action: {validation['corrective_action'][:80]}...")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Test 4: Get Query Template
    print_section("TEST 4: Get SQL Query Template")
    
    print(f"\n📝 Generating SQL template for: {trusted_asset.name}")
    
    try:
        template = orchestrator.get_query_template(trusted_asset.asset_id)
        
        print(f"\n✓ Template Generated:")
        print(f"   Database: {template.database}")
        print(f"   Table: {template.table}")
        print(f"   Columns: {len(template.available_columns)}")
        print(f"\n   Suggested Query:")
        print(f"   {template.suggested_query}")
        print(f"\n   Available Columns:")
        for col in template.available_columns[:5]:
            print(f"      - {col['name']} ({col['type']})")
        if len(template.available_columns) > 5:
            print(f"      ... and {len(template.available_columns) - 5} more")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Test 5: Get Asset Metadata
    print_section("TEST 5: Get Complete Asset Metadata")
    
    print(f"\n📊 Fetching metadata for: {trusted_asset.name}")
    
    try:
        metadata = orchestrator.get_asset_metadata(trusted_asset.asset_id)
        
        print(f"\n✓ Metadata Retrieved:")
        print(f"   Name: {metadata.name}")
        print(f"   Description: {metadata.description}")
        print(f"   Owner: {metadata.owner}")
        print(f"   Glossary Terms: {', '.join(metadata.glossary_terms)}")
        print(f"   Usage Tips: {metadata.usage_tips}")
        print(f"   Quality Score: {metadata.quality_assessment.score:.2f}")
        print(f"   Quality Status: {'TRUSTED' if metadata.quality_assessment.passed else 'UNSAFE'}")
        print(f"   Has DataZone Metadata: {metadata.has_datazone_metadata}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Summary
    print_section("SEMANTIC LAYER WORKFLOW SUMMARY")
    
    print("""
The semantic layer provides:

1. ✅ Asset Discovery - Find data by business terms
2. ✅ Business Metadata - Descriptions, glossary, owners
3. ✅ Trust Gate - Quality validation before query access
4. ✅ SQL Templates - Ready-to-execute queries

Query execution is delegated to AWS Data Processing MCP:
- Agent gets template from semantic layer
- Agent validates quality via Trust Gate
- Agent executes template via AWS Data Processing MCP
- Agent combines results with business context

This separation ensures:
- Governance is enforced at semantic layer
- Query execution is flexible (Athena, Redshift, etc.)
- Business context is centralized
- Agents think in business terms, not SQL
    """)
    
    print_section("TEST COMPLETE")

if __name__ == "__main__":
    test_semantic_layer()
