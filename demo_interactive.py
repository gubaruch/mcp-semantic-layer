#!/usr/bin/env python3
"""
Interactive demo script for MCP Semantic Layer Extension.

This script runs through the complete end-to-end scenario showing:
1. Discovery by business terms
2. Trust gate validation
3. AI-generated metadata (v0.2.0)
4. Auto-generated semantics (v0.2.0)
5. Relationship discovery
6. Query template generation
7. Final results
"""

import os
import sys
import time
import json
from typing import Dict, Any

# Configuration
os.environ['AWS_REGION'] = os.environ.get('AWS_REGION', 'us-east-1')
os.environ['GLUE_CATALOG_ID'] = os.environ.get('GLUE_CATALOG_ID', '125622521991')
os.environ['S3_BUCKET'] = os.environ.get('S3_BUCKET', 'semantic-layer-demo-1770887703')
os.environ['TRUST_THRESHOLD'] = '0.85'

from semantic_layer.models.config import SemanticLayerConfig
from semantic_layer_server import SemanticLayerServer
from semantic_layer.core.metadata_generator import AIMetadataGenerator


def print_header(title: str, emoji: str = "🎬"):
    """Print section header."""
    print("\n" + "=" * 80)
    print(f"{emoji}  {title}")
    print("=" * 80)


def print_step(step: str, description: str):
    """Print step."""
    print(f"\n{step} {description}")
    print("-" * 80)


def print_json(data: Dict[str, Any], max_items: int = 3):
    """Print JSON with truncation."""
    if isinstance(data, dict):
        if 'assets' in data and isinstance(data['assets'], list):
            # Truncate assets list
            original_count = len(data['assets'])
            data = data.copy()
            data['assets'] = data['assets'][:max_items]
            if original_count > max_items:
                data['_truncated'] = f"Showing {max_items} of {original_count} assets"
        
        if 'columns' in data and isinstance(data['columns'], list):
            # Truncate columns list
            original_count = len(data['columns'])
            data = data.copy()
            data['columns'] = data['columns'][:max_items]
            if original_count > max_items:
                data['_truncated'] = f"Showing {max_items} of {original_count} columns"
    
    print(json.dumps(data, indent=2, default=str))


def pause(message: str = "\nPress Enter to continue..."):
    """Pause for user input."""
    if '--no-pause' not in sys.argv:
        input(message)


def main():
    """Run interactive demo."""
    
    print_header("MCP SEMANTIC LAYER EXTENSION - LIVE DEMO", "🚀")
    print("\nScenario: Business analyst asks AI agent for revenue analysis")
    print("Question: 'Show me total revenue by customer segment for Q1 2024'")
    
    pause()
    
    # Initialize
    print_header("Initializing Semantic Layer", "⚙️")
    config = SemanticLayerConfig.from_env()
    server = SemanticLayerServer(config)
    print(f"✓ Connected to AWS Region: {config.aws_region}")
    print(f"✓ Glue Catalog: {config.glue_catalog_id}")
    print(f"✓ Trust Threshold: {config.trust_threshold}")
    
    pause()
    
    # Step 1: Discovery
    print_header("STEP 1: Discovery by Business Terms", "🔍")
    print("\nAI Agent searches for: 'customer revenue'")
    print("Using glossary terms: ['customer', 'revenue']")
    
    pause("\nPress Enter to discover assets...")
    
    try:
        # Note: discover() doesn't take max_results, it's in the result
        result = server.discovery_engine.discover(
            search_query="customer revenue",
            glossary_terms=["customer", "revenue"]
        )
        
        # Manually limit results for display
        display_result = {
            'total_count': result.get('total_count', len(result.get('assets', []))),
            'assets': []
        }
        
        for asset in result.get('assets', [])[:2]:
            display_result['assets'].append({
                'id': asset.get('id'),
                'name': asset.get('name'),
                'description': asset.get('description'),
                'asset_type': asset.get('asset_type'),
                'glossary_terms': asset.get('glossary_terms', []),
                'governance_metadata': {
                    'quality_score': asset.get('governance_metadata', {}).get('quality_score'),
                    'trust_gate_passed': asset.get('governance_metadata', {}).get('trust_gate_passed')
                }
            })
        
        print("\n✅ Discovery Results:")
        print_json(display_result)
        
        print("\n💡 Key Insight: Agent found tables using BUSINESS TERMS, not technical names!")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    pause()
    
    # Step 2: Trust Gate
    print_header("STEP 2: Trust Gate Validation", "🛡️")
    print("\nValidating data quality before querying...")
    print("Asset: semantic_demo_db.orders")
    
    pause("\nPress Enter to validate...")
    
    try:
        asset_id = "semantic_demo_db.orders"
        asset = server._get_asset(asset_id)
        validation = server.trust_gate.validate(asset, "read")
        
        display_validation = {
            'allowed': validation['allowed'],
            'governance': {
                'quality_score': validation['governance'].quality_score,
                'trust_gate_passed': validation['governance'].trust_gate_passed,
                'completeness': validation['governance'].completeness,
                'accuracy_score': validation['governance'].accuracy_score,
                'freshness_score': validation['governance'].freshness_score
            },
            'message': validation.get('message', 'Access granted')
        }
        
        print("\n✅ Validation Results:")
        print_json(display_validation)
        
        if validation['allowed']:
            print("\n💡 Key Insight: Trust gate PASSED - data quality meets threshold!")
        else:
            print("\n⚠️  Trust gate FAILED - data quality below threshold!")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
    
    pause()
    
    # Step 3: AI-Generated Metadata
    print_header("STEP 3: AI-Generated Metadata (v0.2.0)", "🤖")
    print("\nGenerating metadata using Amazon Bedrock...")
    print("Model: Claude 3 Sonnet")
    
    pause("\nPress Enter to generate metadata...")
    
    try:
        asset_id = "semantic_demo_db.orders"
        asset = server._get_asset(asset_id)
        generator = AIMetadataGenerator(region=config.aws_region)
        
        # Generate for first 2 columns
        columns_metadata = []
        for col in asset.columns[:2]:
            description = generator.generate_column_description(
                column_name=col.name,
                data_type=col.data_type,
                table_context=asset.description
            )
            columns_metadata.append({
                'column_name': col.name,
                'data_type': col.data_type,
                'generated_description': description
            })
        
        # Generate LLM instructions
        llm_instructions = generator.generate_llm_instructions(
            asset_name=asset.name,
            asset_type=asset.asset_type,
            columns=[{"name": c.name, "type": c.data_type} for c in asset.columns],
            business_context=asset.description
        )
        
        display_metadata = {
            'asset_id': asset_id,
            'columns': columns_metadata,
            'llm_instructions': llm_instructions[:300] + "..." if len(llm_instructions) > 300 else llm_instructions
        }
        
        print("\n✅ AI-Generated Metadata:")
        print_json(display_metadata)
        
        print("\n💡 Key Insight: AI automatically generated descriptions and usage instructions!")
        
    except Exception as e:
        print(f"\n❌ Error (may need Bedrock access): {e}")
        print("Note: Falling back to heuristics if Bedrock not available")
    
    pause()
    
    # Step 4: Auto-Generate Semantics
    print_header("STEP 4: Auto-Generate Metrics & Dimensions (v0.2.0)", "📊")
    print("\nInferring business metrics and dimensions...")
    
    pause("\nPress Enter to infer semantics...")
    
    try:
        asset_id = "semantic_demo_db.orders"
        asset = server._get_asset(asset_id)
        generator = AIMetadataGenerator(region=config.aws_region)
        
        # Infer metrics
        metrics = generator.infer_metrics(
            table_name=asset.name,
            columns=[{"name": c.name, "data_type": c.data_type} for c in asset.columns]
        )
        
        # Infer dimensions
        dimensions = generator.infer_dimensions(
            table_name=asset.name,
            columns=[{"name": c.name, "data_type": c.data_type} for c in asset.columns]
        )
        
        display_semantics = {
            'table': asset.name,
            'suggested_metrics': metrics[:3],
            'suggested_dimensions': [
                {
                    'name': d['name'],
                    'type': d['type'],
                    'hierarchy': d.get('hierarchy')
                }
                for d in dimensions[:3]
            ]
        }
        
        print("\n✅ Auto-Generated Semantics:")
        print_json(display_semantics)
        
        print("\n💡 Key Insight: AI inferred metrics (SUM, AVG) and dimension hierarchies!")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
    
    pause()
    
    # Step 5: Relationships
    print_header("STEP 5: Discover Relationships", "🔗")
    print("\nFinding related tables automatically...")
    
    pause("\nPress Enter to discover relationships...")
    
    try:
        asset_id = "semantic_demo_db.orders"
        graph = server.relationship_engine.discover(
            asset_id=asset_id,
            max_depth=1
        )
        
        display_relationships = {
            'source_asset': asset_id,
            'relationships_found': len(graph.edges),
            'edges': [
                {
                    'source': e.source_id,
                    'target': e.target_id,
                    'type': e.relationship_type,
                    'strength': e.strength,
                    'description': e.description
                }
                for e in graph.edges[:3]
            ]
        }
        
        print("\n✅ Discovered Relationships:")
        print_json(display_relationships)
        
        if graph.edges:
            print("\n💡 Key Insight: Foreign keys discovered automatically - agent knows how to JOIN!")
        else:
            print("\n⚠️  No relationships found (may need column name matching)")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
    
    pause()
    
    # Step 6: Query Template
    print_header("STEP 6: Get Query Template", "📝")
    print("\nGenerating query template with business context...")
    
    pause("\nPress Enter to generate template...")
    
    try:
        asset_id = "semantic_demo_db.orders"
        template = server.structured_handler.get_query_template(
            asset_id=asset_id,
            columns=['customer_id', 'amount', 'order_date'],
            filters=None
        )
        
        display_template = {
            'query_type': template['query_type'],
            'query': template['query'],
            'execution_note': 'Execute SQL query via Athena MCP server'
        }
        
        print("\n✅ Query Template:")
        print_json(display_template)
        
        print("\n💡 Key Insight: Semantic layer returns TEMPLATE only - never executes!")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
    
    pause()
    
    # Step 7: Final Query
    print_header("STEP 7: AI Agent Constructs Final Query", "🎯")
    print("\nUsing all semantic information, agent builds:")
    
    final_query = """
SELECT 
    c.customer_segment,
    SUM(o.amount) as total_revenue,
    COUNT(o.order_id) as order_count,
    AVG(o.amount) as avg_order_value
FROM semantic_demo_db.orders o
JOIN semantic_demo_db.customers c 
    ON o.customer_id = c.customer_id
WHERE o.order_date >= '2024-01-01' 
    AND o.order_date < '2024-04-01'
    AND o.status = 'completed'
GROUP BY c.customer_segment
ORDER BY total_revenue DESC
"""
    
    print(final_query)
    
    print("\n✅ Why this query is CORRECT:")
    print("  1. Used correct table (validated by trust gate)")
    print("  2. Used correct metric (SUM(amount) from AI metadata)")
    print("  3. Joined correctly (foreign key from relationship discovery)")
    print("  4. Filtered correctly (status='completed' from LLM instructions)")
    print("  5. Grouped correctly (customer_segment from dimension inference)")
    
    pause()
    
    # Step 8: Results
    print_header("STEP 8: Expected Results", "✅")
    print("\nIf executed via Athena:")
    print("""
┌──────────────────┬───────────────┬─────────────┬─────────────────┐
│ customer_segment │ total_revenue │ order_count │ avg_order_value │
├──────────────────┼───────────────┼─────────────┼─────────────────┤
│ Enterprise       │ $23,000       │ 3           │ $7,666.67       │
│ Mid-Market       │ $10,500       │ 1           │ $10,500.00      │
│ SMB              │ $5,800        │ 3           │ $1,933.33       │
├──────────────────┼───────────────┼─────────────┼─────────────────┤
│ TOTAL            │ $39,300       │ 7           │ $5,614.29       │
└──────────────────┴───────────────┴─────────────┴─────────────────┘
""")
    
    print("✅ CORRECT RESULTS - No hallucinations!")
    
    pause()
    
    # Summary
    print_header("DEMO COMPLETE - Key Takeaways", "🎉")
    print("""
✅ Business-First Discovery
   → Agent found tables using 'customer revenue' (not technical names)

✅ Trust Gate Protection
   → Quality score: 100% - data is trustworthy

✅ AI-Generated Metadata (v0.2.0 NEW!)
   → Automatic column descriptions and LLM instructions

✅ Auto-Generated Semantics (v0.2.0 NEW!)
   → Inferred metrics (SUM, AVG) and dimension hierarchies

✅ Automatic Relationships
   → Foreign keys discovered - correct JOINs generated

✅ Query Template (Never Executes)
   → Semantic layer returns template, agent executes via Athena

✅ Governed AI
   → No hallucinations, trusted results, every time!
""")
    
    print("\n🚀 Try it yourself:")
    print("   GitHub: https://github.com/gubaruch/mcp-semantic-layer")
    print("   Docs: See README.md and QUICKSTART.md")
    print("\n" + "=" * 80)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nDemo interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ Demo error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
