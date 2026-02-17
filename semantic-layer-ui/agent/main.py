"""Strands AG-UI Integration - MCP Semantic Layer Agent.

This example demonstrates a Strands agent integrated with AG-UI, featuring:
- Semantic layer discovery and validation
- Trust gate enforcement (85% quality threshold)
- AI-generated metadata
- Relationship discovery
- Query template generation
"""

import json
import os
import sys

# Add parent directory to path to import semantic layer
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from ag_ui_strands import (
    StrandsAgent,
    StrandsAgentConfig,
    create_strands_app,
)
from dotenv import load_dotenv
from strands import Agent, tool
from strands.models import BedrockModel

from semantic_layer.models.config import SemanticLayerConfig
from semantic_layer_server import SemanticLayerServer
from semantic_layer.core.metadata_generator import AIMetadataGenerator

load_dotenv()

# Set environment
os.environ['S3_BUCKET'] = os.environ.get('S3_BUCKET', 'semantic-layer-demo-1770888457')
os.environ['AWS_REGION'] = os.environ.get('AWS_REGION', 'us-east-1')
os.environ['GLUE_CATALOG_ID'] = os.environ.get('GLUE_CATALOG_ID', '125622521991')
os.environ['TRUST_THRESHOLD'] = '0.85'

# Initialize semantic layer
config = SemanticLayerConfig.from_env()
server = SemanticLayerServer(config)
generator = AIMetadataGenerator(region=config.aws_region)


@tool
def semantic_discover(search_query: str = None, glossary_terms: list = None) -> dict:
    """Discover data assets by business terms. Returns tables and documents with quality scores."""
    try:
        result = server.discovery_engine.discover(
            search_query=search_query,
            glossary_terms=glossary_terms
        )
        
        assets = []
        for asset in result.get('assets', [])[:5]:
            assets.append({
                'id': asset.get('id'),
                'name': asset.get('name'),
                'description': asset.get('description'),
                'asset_type': asset.get('asset_type'),
                'quality_score': asset.get('governance_metadata', {}).get('quality_score'),
                'trust_gate_passed': asset.get('governance_metadata', {}).get('trust_gate_passed')
            })
        
        return {
            "success": True,
            "total_count": result.get('total_count', len(assets)),
            "assets": assets
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@tool
def semantic_validate(asset_id: str) -> dict:
    """Validate if an asset meets quality thresholds (trust gate). Returns quality score and access status."""
    try:
        asset = server._get_asset(asset_id)
        validation = server.trust_gate.validate(asset, "read")
        
        gov = validation['governance']
        quality_dims = gov.get('quality_dimensions') or {}
        
        return {
            "success": True,
            "asset_id": asset_id,
            "allowed": validation['allowed'],
            "quality_score": gov.get('quality_score', 0.0),
            "trust_gate_passed": gov.get('trust_gate_passed', False),
            "completeness": quality_dims.get('completeness', 0.0),
            "accuracy": quality_dims.get('accuracy', 0.0),
            "freshness": quality_dims.get('freshness', 0.0),
            "message": validation.get('message', ''),
            "corrective_action": validation.get('corrective_action', '')
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@tool
def semantic_get_metadata(asset_id: str) -> dict:
    """Get complete metadata for an asset including columns, data types, and governance info."""
    try:
        asset = server._get_asset(asset_id)
        governance = server.quality_framework.assess_quality(asset)
        
        columns = []
        if asset.data_format == "structured":
            for col in asset.columns[:10]:
                columns.append({
                    'name': col.name,
                    'data_type': col.data_type,
                    'is_nullable': col.is_nullable,
                    'is_primary_key': col.is_primary_key,
                    'description': col.description
                })
        
        return {
            "success": True,
            "asset": {
                'id': asset.id,
                'name': asset.name,
                'description': asset.description,
                'asset_type': asset.asset_type,
                'columns': columns
            },
            "quality_score": governance.quality_score
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# Initialize Bedrock model
model = BedrockModel(
    model_id="anthropic.claude-sonnet-4-5-20250929-v1:0",
    region_name=config.aws_region
)

system_prompt = """You are a data analyst with access to a governed semantic layer.

Your tools provide:
- semantic_discover: Find data assets by business terms
- semantic_validate: Check data quality (trust gate at 85% threshold)
- semantic_get_metadata: Get detailed asset information

Key principles:
1. Always discover assets first if you don't know what's available
2. Validate quality before using data (trust gate enforcement)
3. Explain your reasoning at each step
4. Present findings clearly with quality scores

The semantic layer ensures only high-quality data (>85% score) is accessible."""

# Create Strands agent with semantic layer tools
strands_agent = Agent(
    model=model,
    system_prompt=system_prompt,
    tools=[semantic_discover, semantic_validate, semantic_get_metadata],
)

# Wrap with AG-UI integration
agui_agent = StrandsAgent(
    agent=strands_agent,
    name="semantic_layer_agent",
    description="Data analyst with access to governed semantic layer",
    config=StrandsAgentConfig(),
)

# Create the FastAPI app
agent_path = os.getenv("AGENT_PATH", "/")
app = create_strands_app(agui_agent, agent_path)

if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("AGENT_PORT", 8000))
    print("=" * 70)
    print("MCP Semantic Layer Extension - AG-UI Server (Official Runtime)")
    print("=" * 70)
    print(f"\nAWS Region: {config.aws_region}")
    print(f"Glue Catalog: {config.glue_catalog_id}")
    print(f"S3 Bucket: {config.s3_bucket}")
    print(f"Model: Claude Sonnet 4.5")
    print(f"\nAG-UI Backend: http://localhost:{port}{agent_path}")
    print("\nPress Ctrl+C to stop")
    print("=" * 70)
    
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
