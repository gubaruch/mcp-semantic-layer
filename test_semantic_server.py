"""Test script for semantic layer server."""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from semantic_layer.models.config import SemanticLayerConfig
from semantic_layer_server import SemanticLayerServer


def test_discovery():
    """Test asset discovery."""
    print("\n=== Testing Asset Discovery ===")
    
    config = SemanticLayerConfig.from_env()
    server = SemanticLayerServer(config)
    
    # Test discovery
    result = server.discovery_engine.discover(
        search_query="customer",
        max_results=5
    )
    
    print(f"Found {result['total_count']} assets")
    for asset in result['assets']:
        print(f"  - {asset['name']} ({asset['asset_type']}) - Quality: {asset.get('governance_metadata', {}).get('quality_score', 'N/A')}")


def test_validation():
    """Test trust gate validation."""
    print("\n=== Testing Trust Gate Validation ===")
    
    config = SemanticLayerConfig.from_env()
    server = SemanticLayerServer(config)
    
    # Discover an asset first
    result = server.discovery_engine.discover(search_query="", max_results=1)
    
    if result['assets']:
        asset_id = result['assets'][0]['id']
        print(f"Validating asset: {asset_id}")
        
        # Get asset
        asset = server._get_asset(asset_id)
        
        # Validate
        validation = server.trust_gate.validate(asset, "read")
        
        print(f"  Allowed: {validation['allowed']}")
        print(f"  Quality Score: {validation['governance']['quality_score']}")
        print(f"  Trust Gate Passed: {validation['governance']['trust_gate_passed']}")
        
        if not validation['allowed']:
            print(f"  Corrective Action: {validation['corrective_action']}")
    else:
        print("No assets found to validate")


def test_query_template():
    """Test query template generation."""
    print("\n=== Testing Query Template ===")
    
    config = SemanticLayerConfig.from_env()
    server = SemanticLayerServer(config)
    
    # Discover a structured asset
    result = server.discovery_engine.discover(
        search_query="",
        data_formats=["structured"],
        max_results=1
    )
    
    if result['assets']:
        asset_id = result['assets'][0]['id']
        print(f"Generating template for: {asset_id}")
        
        try:
            template = server.structured_handler.get_query_template(
                asset_id=asset_id,
                columns=None,
                filters=None
            )
            
            print(f"  Query Type: {template['query_type']}")
            print(f"  Query: {template['query']}")
        except Exception as e:
            print(f"  Error: {e}")
    else:
        print("No structured assets found")


def test_relationships():
    """Test relationship discovery."""
    print("\n=== Testing Relationship Discovery ===")
    
    config = SemanticLayerConfig.from_env()
    server = SemanticLayerServer(config)
    
    # Discover an asset
    result = server.discovery_engine.discover(search_query="", max_results=1)
    
    if result['assets']:
        asset_id = result['assets'][0]['id']
        print(f"Discovering relationships for: {asset_id}")
        
        try:
            graph = server.relationship_engine.discover(
                asset_id=asset_id,
                max_depth=1
            )
            
            print(f"  Nodes: {len(graph.nodes)}")
            print(f"  Edges: {len(graph.edges)}")
            
            for edge in graph.edges[:3]:
                print(f"    {edge.source_id} --[{edge.relationship_type}]--> {edge.target_id}")
        except Exception as e:
            print(f"  Error: {e}")
    else:
        print("No assets found")


def main():
    """Run all tests."""
    print("=" * 60)
    print("MCP Semantic Layer Server - Test Suite")
    print("=" * 60)
    
    try:
        test_discovery()
        test_validation()
        test_query_template()
        test_relationships()
        
        print("\n" + "=" * 60)
        print("All tests completed!")
        print("=" * 60)
    except Exception as e:
        print(f"\nError running tests: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
