#!/usr/bin/env python3
"""
Agent Integration Test for AWS Semantic Layer MCP Server.

Tests a real AI agent using the semantic layer to discover and access governed data.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

from strands import Agent, tool
from orchestrator_semantic import SemanticLayerOrchestrator

# Initialize semantic layer
semantic_layer = SemanticLayerOrchestrator(trust_threshold=0.85)

@tool
def discover_data_assets(search_query: str) -> dict:
    """
    Discover data assets by business terms.
    
    Args:
        search_query: Business terms to search for (e.g., "customer", "revenue")
    
    Returns:
        List of assets with business metadata and quality scores
    """
    print(f"\n🔧 Tool: discover_data_assets(search_query='{search_query}')")
    
    try:
        assets = semantic_layer.discover_assets(search_query=search_query)
        
        result = {
            "success": True,
            "asset_count": len(assets),
            "assets": [
                {
                    "asset_id": a.asset_id,
                    "name": a.name,
                    "description": a.description[:100] + "...",
                    "quality_score": a.quality_assessment.score,
                    "quality_status": "TRUSTED" if a.quality_assessment.passed else "UNSAFE",
                    "glossary_terms": a.glossary_terms[:3],
                    "owner": a.owner,
                }
                for a in assets
            ]
        }
        
        print(f"   ✓ Found {len(assets)} assets")
        return result
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return {"success": False, "error": str(e)}

@tool
def validate_data_quality(asset_id: str) -> dict:
    """
    Check if data quality meets trust threshold (Trust Gate).
    
    Args:
        asset_id: Asset identifier from discover_data_assets
    
    Returns:
        Trust Gate decision with quality score and corrective actions
    """
    print(f"\n🔧 Tool: validate_data_quality(asset_id='{asset_id}')")
    
    try:
        validation = semantic_layer.validate_query_access(asset_id)
        
        status = "PASSED" if validation['allowed'] else "BLOCKED"
        print(f"   {'✓' if validation['allowed'] else '❌'} Trust Gate: {status}")
        
        return {
            "success": True,
            "asset_id": asset_id,
            "allowed": validation["allowed"],
            "quality_score": validation["quality_score"],
            "trust_threshold": validation.get("trust_threshold", 0.85),
            "message": validation.get("message") or validation.get("corrective_action", ""),
        }
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return {"success": False, "error": str(e)}

@tool
def get_sql_template(asset_id: str) -> dict:
    """
    Get SQL query template for an asset.
    
    Args:
        asset_id: Asset identifier from discover_data_assets
    
    Returns:
        SQL template ready for execution via AWS Data Processing MCP
    """
    print(f"\n🔧 Tool: get_sql_template(asset_id='{asset_id}')")
    
    try:
        template = semantic_layer.get_query_template(asset_id)
        
        result = {
            "success": True,
            "database": template.database,
            "table": template.table,
            "suggested_query": template.suggested_query,
            "column_count": len(template.available_columns),
            "columns": [c["name"] for c in template.available_columns[:5]],
        }
        
        print(f"   ✓ Generated SQL template")
        return result
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return {"success": False, "error": str(e)}

# Create agent
agent = Agent(
    model="us.anthropic.claude-3-5-sonnet-20241022-v2:0",
    tools=[discover_data_assets, validate_data_quality, get_sql_template],
    system_prompt="""
You are a data analyst with access to a semantic layer for governed data access.

IMPORTANT WORKFLOW:
1. Use discover_data_assets() to find data by business terms
2. Review the quality_status of each asset (TRUSTED vs UNSAFE)
3. Use validate_data_quality() to check Trust Gate before proceeding
4. If quality passes, use get_sql_template() to get SQL
5. Explain the SQL template and what data it would return

The semantic layer provides:
- Business metadata (descriptions, glossary terms, owners)
- Quality scores (trust gate at 0.85 threshold)
- SQL templates (for execution via AWS Data Processing MCP)

IMPORTANT: You do NOT execute queries. You only:
- Discover assets
- Validate quality
- Get SQL templates
- Explain what the templates would return

Always respect the Trust Gate. If data quality is below threshold, explain why it's blocked and suggest alternatives.
"""
)

def test_agent():
    """Test the agent with semantic layer."""
    
    print("=" * 70)
    print("🤖 AGENT INTEGRATION TEST - AWS SEMANTIC LAYER")
    print("=" * 70)
    print("\nThis test demonstrates how an AI agent uses the semantic layer to:")
    print("1. Discover data by business terms")
    print("2. Validate data quality (Trust Gate)")
    print("3. Get SQL templates for trusted data")
    print("4. Respect governance decisions")
    print()
    
    test_questions = [
        "What customer data is available? Show me the quality score of each dataset.",
        "I want to analyze customer revenue. Which dataset should I use and why? Get the SQL template.",
        "Try to get a SQL template for the customers_bad dataset. What happens?",
    ]
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n{'=' * 70}")
        print(f"TEST {i}: {question}")
        print("=" * 70)
        
        try:
            response = agent(question)
            
            print(f"\n🤖 AGENT RESPONSE:")
            print(response)
            
        except Exception as e:
            print(f"\n❌ Error: {e}")
        
        print()
        input("Press Enter to continue to next test...")

if __name__ == "__main__":
    print("\n⚠️  NOTE: This test requires AWS Bedrock access with Claude 3.5 Sonnet.")
    print("If you don't have access, use test_semantic_layer.py instead.\n")
    
    response = input("Continue with agent test? (y/n): ")
    if response.lower() == 'y':
        test_agent()
    else:
        print("\nSkipping agent test. Run 'python test_semantic_layer.py' instead.")
