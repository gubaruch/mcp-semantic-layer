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


def test_ai_metadata_generation():
    """Test AI-powered metadata generation (v0.2.0)."""
    print("\n=== Testing AI Metadata Generation (v0.2.0) ===")
    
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
        print(f"Generating AI metadata for: {asset_id}")
        
        try:
            from semantic_layer.core.metadata_generator import AIMetadataGenerator
            
            generator = AIMetadataGenerator(region=config.aws_region)
            asset = server._get_asset(asset_id)
            
            # Test column description generation
            if asset.data_format == "structured" and asset.columns:
                col = asset.columns[0]
                description = generator.generate_column_description(
                    column_name=col.name,
                    data_type=col.data_type,
                    table_context=asset.description
                )
                print(f"  Column '{col.name}' description: {description[:100]}...")
            
            # Test metric inference
            metrics = generator.infer_metrics(
                table_name=asset.name,
                columns=[{"name": c.name, "data_type": c.data_type} for c in asset.columns]
            )
            print(f"  Inferred {len(metrics)} metrics")
            for metric in metrics[:2]:
                print(f"    - {metric['name']}: {metric['expression']}")
            
            # Test dimension inference
            dimensions = generator.infer_dimensions(
                table_name=asset.name,
                columns=[{"name": c.name, "data_type": c.data_type} for c in asset.columns]
            )
            print(f"  Inferred {len(dimensions)} dimensions")
            for dim in dimensions[:2]:
                print(f"    - {dim['name']} ({dim['type']})")
                
        except Exception as e:
            print(f"  Error (may need Bedrock access): {e}")
    else:
        print("No structured assets found")


def test_auto_generate():
    """Test auto-generate semantic definitions (v0.2.0)."""
    print("\n=== Testing Auto-Generate Semantics (v0.2.0) ===")
    
    config = SemanticLayerConfig.from_env()
    server = SemanticLayerServer(config)
    
    # Get first database
    result = server.discovery_engine.discover(
        search_query="",
        data_formats=["structured"],
        max_results=1
    )
    
    if result['assets']:
        database = result['assets'][0]['database']
        print(f"Auto-generating semantics for database: {database}")
        
        try:
            from semantic_layer.core.metadata_generator import AIMetadataGenerator
            
            generator = AIMetadataGenerator(region=config.aws_region)
            
            # Get tables in database
            assets = server.structured_handler.search_assets(
                search_query=None,
                glossary_terms=None,
                asset_types=["table"],
                max_results=5
            )
            
            db_assets = [a for a in assets if a.database == database]
            print(f"  Found {len(db_assets)} tables")
            
            for asset in db_assets[:2]:
                print(f"\n  Table: {asset.name}")
                
                # Infer metrics
                metrics = generator.infer_metrics(
                    table_name=asset.name,
                    columns=[{"name": c.name, "data_type": c.data_type} for c in asset.columns]
                )
                print(f"    Metrics: {len(metrics)}")
                
                # Infer dimensions
                dimensions = generator.infer_dimensions(
                    table_name=asset.name,
                    columns=[{"name": c.name, "data_type": c.data_type} for c in asset.columns]
                )
                print(f"    Dimensions: {len(dimensions)}")
                
        except Exception as e:
            print(f"  Error: {e}")
    else:
        print("No databases found")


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
        test_ai_metadata_generation()
        test_auto_generate()
        
        print("\n" + "=" * 60)
        print("All tests completed!")
        print("=" * 60)
    except Exception as e:
        print(f"\nError running tests: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
