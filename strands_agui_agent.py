#!/usr/bin/env python3
"""
Strands Agent with AG-UI support for MCP Semantic Layer Extension.
Backend server that exposes semantic layer tools via AG-UI protocol.
"""

import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

# Set environment
os.environ['S3_BUCKET'] = os.environ.get('S3_BUCKET', 'semantic-layer-demo-1770888457')
os.environ['AWS_REGION'] = os.environ.get('AWS_REGION', 'us-east-1')
os.environ['GLUE_CATALOG_ID'] = os.environ.get('GLUE_CATALOG_ID', '125622521991')
os.environ['TRUST_THRESHOLD'] = '0.85'

from flask import Flask, request, Response, jsonify
from flask_cors import CORS
import json
import asyncio
from strands import Agent, tool
from strands.models import BedrockModel

from semantic_layer.models.config import SemanticLayerConfig
from semantic_layer_server import SemanticLayerServer
from semantic_layer.core.metadata_generator import AIMetadataGenerator

# Initialize semantic layer
config = SemanticLayerConfig.from_env()
server = SemanticLayerServer(config)
generator = AIMetadataGenerator(region=config.aws_region)

# Define semantic layer tools using @tool decorator
@tool
def semantic_discover(search_query: str = None, glossary_terms: list[str] = None) -> dict:
    """
    Discover data assets by business terms. Returns tables and documents with quality scores.
    
    Args:
        search_query: Business terms to search for (e.g., 'customer revenue', 'product sales')
        glossary_terms: Specific glossary terms to filter by
    
    Returns:
        Dictionary with discovered assets including quality scores and trust gate status
    """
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
    """
    Validate if an asset meets quality thresholds (trust gate). Returns quality score and access status.
    
    Args:
        asset_id: Asset ID in format: database.table_name (e.g., 'semantic_demo_db.orders')
    
    Returns:
        Dictionary with validation results including quality dimensions
    """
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
    """
    Get complete metadata for an asset including columns, data types, and governance info.
    
    Args:
        asset_id: Asset ID in format: database.table_name
    
    Returns:
        Dictionary with asset metadata and column information
    """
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


@tool
def semantic_generate_metadata(asset_id: str) -> dict:
    """
    Generate AI-powered metadata including column descriptions using Bedrock.
    
    Args:
        asset_id: Asset ID to generate metadata for
    
    Returns:
        Dictionary with AI-generated column descriptions and LLM instructions
    """
    try:
        asset = server._get_asset(asset_id)
        
        columns_metadata = []
        if asset.data_format == "structured":
            for col in asset.columns[:3]:
                try:
                    description = generator.generate_column_description(
                        column_name=col.name,
                        data_type=col.data_type,
                        table_context=asset.description
                    )
                    columns_metadata.append({
                        'column_name': col.name,
                        'generated_description': description
                    })
                except Exception as e:
                    columns_metadata.append({
                        'column_name': col.name,
                        'generated_description': f'Error: {str(e)}'
                    })
        
        try:
            llm_instructions = generator.generate_llm_instructions(
                asset_name=asset.name,
                asset_type=asset.asset_type,
                columns=[{"name": c.name, "type": c.data_type} for c in asset.columns] if asset.data_format == "structured" else [],
                business_context=asset.description
            )
        except Exception as e:
            llm_instructions = f'Error: {str(e)}'
        
        return {
            "success": True,
            "asset_id": asset_id,
            "columns": columns_metadata,
            "llm_instructions": llm_instructions
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@tool
def semantic_auto_generate(asset_id: str) -> dict:
    """
    Auto-generate semantic definitions: infer metrics and dimensions from table structure.
    
    Args:
        asset_id: Asset ID to analyze
    
    Returns:
        Dictionary with inferred metrics (SUM, AVG, COUNT) and dimensions (temporal, categorical)
    """
    try:
        asset = server._get_asset(asset_id)
        
        metrics = generator.infer_metrics(
            table_name=asset.name,
            columns=[{"name": c.name, "data_type": c.data_type} for c in asset.columns]
        )
        
        dimensions = generator.infer_dimensions(
            table_name=asset.name,
            columns=[{"name": c.name, "data_type": c.data_type} for c in asset.columns]
        )
        
        return {
            "success": True,
            "table": asset.name,
            "metrics": metrics[:5],
            "dimensions": dimensions[:5]
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@tool
def semantic_discover_relationships(asset_id: str, max_depth: int = 1) -> dict:
    """
    Discover relationships between assets (foreign keys, semantic connections).
    
    Args:
        asset_id: Source asset ID
        max_depth: Maximum depth to traverse (default: 1)
    
    Returns:
        Dictionary with relationship graph (nodes and edges)
    """
    try:
        graph = server.relationship_engine.discover(
            asset_id=asset_id,
            max_depth=max_depth
        )
        
        nodes = [{'asset_id': n.asset_id, 'asset_name': n.asset_name} for n in graph.nodes]
        edges = [
            {
                'source': e.source_id,
                'target': e.target_id,
                'type': e.relationship_type,
                'strength': e.strength
            }
            for e in graph.edges
        ]
        
        return {
            "success": True,
            "source_asset": asset_id,
            "nodes": nodes,
            "edges": edges
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@tool
def semantic_get_query_template(asset_id: str, columns: list[str] = None) -> dict:
    """
    Get SQL query template for an asset. Returns query ready for Athena execution.
    
    Args:
        asset_id: Asset ID to query
        columns: Specific columns to select (optional)
    
    Returns:
        Dictionary with SQL query template
    """
    try:
        template = server.structured_handler.get_query_template(
            asset_id=asset_id,
            columns=columns if columns else None,
            filters=None
        )
        
        return {
            "success": True,
            "query_type": template['query_type'],
            "query": template['query'],
            "execution_note": "Execute via Athena MCP server"
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# Create Flask app
app = Flask(__name__)
CORS(app)

# Create Strands agent with semantic layer tools
model = BedrockModel(
    model_id="anthropic.claude-sonnet-4-5-20250929-v1:0",
    region_name=config.aws_region
)

agent = Agent(
    model=model,
    tools=[
        semantic_discover,
        semantic_validate,
        semantic_get_metadata,
        semantic_generate_metadata,
        semantic_auto_generate,
        semantic_discover_relationships,
        semantic_get_query_template
    ],
    system_prompt="""You are a data analyst with access to a governed semantic layer.

Your tools provide:
- semantic_discover: Find data assets by business terms
- semantic_validate: Check data quality (trust gate at 85% threshold)
- semantic_get_metadata: Get detailed asset information
- semantic_generate_metadata: AI-generated descriptions using Bedrock
- semantic_auto_generate: Infer metrics and dimensions automatically
- semantic_discover_relationships: Find foreign keys and connections
- semantic_get_query_template: Get SQL query templates

Key principles:
1. Always discover assets first if you don't know what's available
2. Validate quality before using data (trust gate enforcement)
3. Use AI features to understand data better
4. Explain your reasoning at each step
5. Present findings clearly with quality scores

The semantic layer ensures:
- Only high-quality data (>85% score) is accessible
- Metadata is enriched with AI-generated descriptions
- Relationships are automatically discovered
- Query templates are provided (never execute queries directly)""",
    callback_handler=None  # Disable console output for AG-UI
)

# Health check endpoint
@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({"status": "ok", "service": "MCP Semantic Layer AG-UI Server"})


# AG-UI info endpoint - must be at /info for CopilotKit
@app.route('/info', methods=['GET'])
@app.route('/copilotkit/info', methods=['GET'])
def info():
    """Return agent information for AG-UI protocol."""
    return jsonify({
        "agents": [
            {
                "name": "strands_agent",
                "description": "Data analyst with access to governed semantic layer",
                "tools": [
                    {
                        "name": "semantic_discover",
                        "description": "Discover data assets by business terms"
                    },
                    {
                        "name": "semantic_validate",
                        "description": "Validate if an asset meets quality thresholds"
                    },
                    {
                        "name": "semantic_get_metadata",
                        "description": "Get complete metadata for an asset"
                    },
                    {
                        "name": "semantic_generate_metadata",
                        "description": "Generate AI-powered metadata"
                    },
                    {
                        "name": "semantic_auto_generate",
                        "description": "Auto-generate metrics and dimensions"
                    },
                    {
                        "name": "semantic_discover_relationships",
                        "description": "Discover relationships between assets"
                    },
                    {
                        "name": "semantic_get_query_template",
                        "description": "Get SQL query template"
                    }
                ]
            }
        ]
    })


# AG-UI endpoint using Strands async streaming
@app.route('/', methods=['POST', 'OPTIONS'])
@app.route('/copilotkit', methods=['POST', 'OPTIONS'])
def copilotkit_endpoint():
    """AG-UI compatible endpoint for CopilotKit frontend."""
    
    # Handle CORS preflight
    if request.method == 'OPTIONS':
        response = app.make_default_options_response()
        return response
    
    # Get request data
    data = request.json
    user_message = data.get('message', data.get('messages', [{}])[-1].get('content', ''))
    
    def generate():
        """Generate Server-Sent Events for AG-UI protocol."""
        try:
            # Use sync run instead of async stream
            result = agent.run(user_message)
            
            # Send the final message
            yield f"data: {json.dumps({'type': 'textDelta', 'delta': result})}\n\n"
            yield f"data: {json.dumps({'type': 'done'})}\n\n"
            
        except Exception as e:
            error_event = {'type': 'error', 'error': str(e)}
            yield f"data: {json.dumps(error_event)}\n\n"
    
    return Response(generate(), mimetype='text/event-stream')


def convert_to_agui_event(strands_event: dict) -> dict:
    """Convert Strands event to AG-UI protocol format."""
    event_type = strands_event.get('type', '')
    
    # Text generation
    if 'data' in strands_event:
        return {
            'type': 'textDelta',
            'delta': strands_event['data']
        }
    
    # Tool usage
    if 'current_tool_use' in strands_event:
        tool_use = strands_event['current_tool_use']
        if tool_use.get('name'):
            return {
                'type': 'toolCall',
                'toolName': tool_use['name'],
                'toolInput': tool_use.get('input', {})
            }
    
    # Message events
    if 'message' in strands_event:
        message = strands_event['message']
        return {
            'type': 'message',
            'role': message.get('role'),
            'content': message.get('content')
        }
    
    # Agent thinking
    if strands_event.get('start_event_loop'):
        return {'type': 'agentStateChange', 'state': 'thinking'}
    
    return None

if __name__ == '__main__':
    print("=" * 70)
    print("MCP Semantic Layer Extension - AG-UI Server")
    print("=" * 70)
    print(f"\nAWS Region: {config.aws_region}")
    print(f"Glue Catalog: {config.glue_catalog_id}")
    print(f"S3 Bucket: {config.s3_bucket}")
    print(f"Model: Claude Sonnet 4.5")
    print("\nAG-UI Backend: http://localhost:8000/copilotkit")
    print("\nNext steps:")
    print("1. Install frontend: npx copilotkit create -f aws-strands-py")
    print("2. Configure frontend to point to http://localhost:8000/copilotkit")
    print("3. Start frontend: npm run dev")
    print("\nPress Ctrl+C to stop")
    print("=" * 70)
    
    app.run(debug=True, host='0.0.0.0', port=8000)
