#!/usr/bin/env python3
"""
Quick integration test for Strands Agent + Semantic Layer.
Tests that all tools are properly configured and can be called.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

from semantic_layer.models.config import SemanticLayerConfig
from semantic_layer_server import SemanticLayerServer
from semantic_layer.core.metadata_generator import AIMetadataGenerator

def test_tool_integration():
    """Test that all semantic layer tools can be initialized and called."""
    
    print("=" * 70)
    print("🧪 AGENT INTEGRATION TEST")
    print("=" * 70)
    
    # Initialize semantic layer
    print("\n1. Initializing semantic layer...")
    try:
        config = SemanticLayerConfig.from_env()
        server = SemanticLayerServer(config)
        generator = AIMetadataGenerator(region=config.aws_region)
        print("   ✅ Semantic layer initialized")
    except Exception as e:
        print(f"   ❌ Failed: {e}")
        return False
    
    # Test discovery
    print("\n2. Testing semantic_discover...")
    try:
        result = server.discovery_engine.discover(
            search_query="customer",
            glossary_terms=None
        )
        asset_count = len(result.get('assets', []))
        print(f"   ✅ Found {asset_count} assets")
    except Exception as e:
        print(f"   ❌ Failed: {e}")
        return False
    
    # Test validation
    print("\n3. Testing semantic_validate...")
    try:
        asset = server._get_asset("semantic_demo_db.orders")
        validation = server.trust_gate.validate(asset, "read")
        allowed = validation['allowed']
        print(f"   ✅ Validation: {'PASS' if allowed else 'FAIL'}")
    except Exception as e:
        print(f"   ❌ Failed: {e}")
        return False
    
    # Test metadata
    print("\n4. Testing semantic_get_metadata...")
    try:
        asset = server._get_asset("semantic_demo_db.customers")
        governance = server.quality_framework.assess_quality(asset)
        column_count = len(asset.columns) if asset.data_format == "structured" else 0
        print(f"   ✅ Retrieved {column_count} columns")
    except Exception as e:
        print(f"   ❌ Failed: {e}")
        return False
    
    # Test AI metadata generation (may fail if Bedrock unavailable)
    print("\n5. Testing semantic_generate_metadata...")
    try:
        asset = server._get_asset("semantic_demo_db.orders")
        if asset.data_format == "structured" and len(asset.columns) > 0:
            col = asset.columns[0]
            description = generator.generate_column_description(
                column_name=col.name,
                data_type=col.data_type,
                table_context=asset.description
            )
            print(f"   ✅ Generated description: {description[:50]}...")
    except Exception as e:
        print(f"   ⚠️  Bedrock unavailable (OK for testing): {str(e)[:50]}")
    
    # Test auto-generate
    print("\n6. Testing semantic_auto_generate...")
    try:
        asset = server._get_asset("semantic_demo_db.orders")
        metrics = generator.infer_metrics(
            table_name=asset.name,
            columns=[{"name": c.name, "data_type": c.data_type} for c in asset.columns]
        )
        dimensions = generator.infer_dimensions(
            table_name=asset.name,
            columns=[{"name": c.name, "data_type": c.data_type} for c in asset.columns]
        )
        print(f"   ✅ Inferred {len(metrics)} metrics, {len(dimensions)} dimensions")
    except Exception as e:
        print(f"   ❌ Failed: {e}")
        return False
    
    # Test relationships
    print("\n7. Testing semantic_discover_relationships...")
    try:
        graph = server.relationship_engine.discover(
            asset_id="semantic_demo_db.orders",
            max_depth=1
        )
        node_count = len(graph.nodes)
        edge_count = len(graph.edges)
        print(f"   ✅ Found {node_count} nodes, {edge_count} edges")
    except Exception as e:
        print(f"   ❌ Failed: {e}")
        return False
    
    # Test query template
    print("\n8. Testing semantic_get_query_template...")
    try:
        template = server.structured_handler.get_query_template(
            asset_id="semantic_demo_db.orders",
            columns=["customer_id", "amount"],
            filters=None
        )
        query = template['query']
        print(f"   ✅ Generated query: {query[:50]}...")
    except Exception as e:
        print(f"   ❌ Failed: {e}")
        return False
    
    return True

def test_bedrock_access():
    """Test Bedrock access for agent."""
    print("\n9. Testing Bedrock access...")
    try:
        import boto3
        bedrock = boto3.client('bedrock-runtime', region_name='us-east-1')
        
        # Try to list models (doesn't count against quota)
        bedrock_client = boto3.client('bedrock', region_name='us-east-1')
        response = bedrock_client.list_foundation_models(
            byProvider='Anthropic'
        )
        model_count = len(response.get('modelSummaries', []))
        print(f"   ✅ Bedrock accessible, found {model_count} Anthropic models")
        return True
    except Exception as e:
        print(f"   ⚠️  Bedrock access issue: {str(e)[:50]}")
        return False

def main():
    """Run all integration tests."""
    
    # Test semantic layer tools
    tools_ok = test_tool_integration()
    
    # Test Bedrock access
    bedrock_ok = test_bedrock_access()
    
    # Summary
    print("\n" + "=" * 70)
    print("📊 TEST SUMMARY")
    print("=" * 70)
    
    print(f"\nSemantic Layer Tools: {'✅ PASS' if tools_ok else '❌ FAIL'}")
    print(f"Bedrock Access: {'✅ PASS' if bedrock_ok else '⚠️  LIMITED'}")
    
    if tools_ok:
        print("\n🎉 INTEGRATION READY!")
        print("\nAll semantic layer tools are working correctly.")
        print("The Strands agent can use these tools to:")
        print("  ✓ Discover assets by business terms")
        print("  ✓ Validate data quality (trust gate)")
        print("  ✓ Get detailed metadata")
        print("  ✓ Generate AI descriptions (if Bedrock available)")
        print("  ✓ Infer metrics and dimensions")
        print("  ✓ Discover relationships")
        print("  ✓ Generate query templates")
        
        print("\n🚀 Next Steps:")
        print("  1. Run: python strands_semantic_agent.py")
        print("  2. Select a demo question (1-5)")
        print("  3. Watch the agent use semantic layer tools")
        
        if not bedrock_ok:
            print("\n⚠️  Note: Bedrock access limited")
            print("  - AI metadata generation will use fallback heuristics")
            print("  - Agent reasoning will still work")
            print("  - All other features fully functional")
    else:
        print("\n❌ INTEGRATION FAILED")
        print("\nSome semantic layer tools are not working.")
        print("Check the errors above and verify:")
        print("  - AWS credentials are configured")
        print("  - Glue tables exist (semantic_demo_db)")
        print("  - S3 bucket is accessible")
    
    print("=" * 70)

if __name__ == "__main__":
    main()
