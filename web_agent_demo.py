#!/usr/bin/env python3
"""
Web UI with integrated Strands Agent for MCP Semantic Layer Extension.
Users can chat with the agent which uses semantic layer tools.
"""

import os
import json
from flask import Flask, render_template, request, jsonify, Response
from datetime import datetime
import boto3
from threading import Thread
from queue import Queue

# Set environment
os.environ['S3_BUCKET'] = os.environ.get('S3_BUCKET', 'semantic-layer-demo-1770888457')
os.environ['AWS_REGION'] = os.environ.get('AWS_REGION', 'us-east-1')
os.environ['GLUE_CATALOG_ID'] = os.environ.get('GLUE_CATALOG_ID', '125622521991')
os.environ['TRUST_THRESHOLD'] = '0.85'

from semantic_layer.models.config import SemanticLayerConfig
from semantic_layer_server import SemanticLayerServer
from semantic_layer.core.metadata_generator import AIMetadataGenerator

# Initialize Flask app
app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False

# Initialize semantic layer
config = SemanticLayerConfig.from_env()
server = SemanticLayerServer(config)
generator = AIMetadataGenerator(region=config.aws_region)

# Initialize Bedrock client
bedrock = boto3.client('bedrock-runtime', region_name=config.aws_region)

# Define MCP tools for the agent
TOOLS = [
    {
        "toolSpec": {
            "name": "semantic_discover",
            "description": "Discover data assets by business terms. Returns tables and documents with quality scores.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "search_query": {"type": "string", "description": "Business terms to search"},
                        "glossary_terms": {"type": "array", "items": {"type": "string"}}
                    }
                }
            }
        }
    },
    {
        "toolSpec": {
            "name": "semantic_validate",
            "description": "Validate if an asset meets quality thresholds (trust gate).",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "asset_id": {"type": "string", "description": "Asset ID (e.g., 'semantic_demo_db.orders')"}
                    },
                    "required": ["asset_id"]
                }
            }
        }
    },
    {
        "toolSpec": {
            "name": "semantic_get_metadata",
            "description": "Get complete metadata for an asset including columns and governance info.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "asset_id": {"type": "string"}
                    },
                    "required": ["asset_id"]
                }
            }
        }
    },
    {
        "toolSpec": {
            "name": "semantic_generate_metadata",
            "description": "Generate AI-powered metadata using Bedrock.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "asset_id": {"type": "string"}
                    },
                    "required": ["asset_id"]
                }
            }
        }
    },
    {
        "toolSpec": {
            "name": "semantic_auto_generate",
            "description": "Auto-generate metrics and dimensions from table structure.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "asset_id": {"type": "string"}
                    },
                    "required": ["asset_id"]
                }
            }
        }
    },
    {
        "toolSpec": {
            "name": "semantic_discover_relationships",
            "description": "Discover relationships between assets (foreign keys).",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "asset_id": {"type": "string"},
                        "max_depth": {"type": "integer"}
                    },
                    "required": ["asset_id"]
                }
            }
        }
    },
    {
        "toolSpec": {
            "name": "semantic_get_query_template",
            "description": "Get SQL query template for an asset.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "asset_id": {"type": "string"},
                        "columns": {"type": "array", "items": {"type": "string"}}
                    },
                    "required": ["asset_id"]
                }
            }
        }
    }
]

def execute_tool(tool_name, tool_input):
    """Execute semantic layer MCP tool."""
    try:
        if tool_name == "semantic_discover":
            result = server.discovery_engine.discover(
                search_query=tool_input.get('search_query'),
                glossary_terms=tool_input.get('glossary_terms')
            )
            assets = []
            for asset in result.get('assets', [])[:5]:
                assets.append({
                    'id': asset.get('id'),
                    'name': asset.get('name'),
                    'quality_score': asset.get('governance_metadata', {}).get('quality_score'),
                    'trust_gate_passed': asset.get('governance_metadata', {}).get('trust_gate_passed')
                })
            return {"success": True, "assets": assets}
        
        elif tool_name == "semantic_validate":
            asset = server._get_asset(tool_input['asset_id'])
            validation = server.trust_gate.validate(asset, "read")
            gov = validation['governance']
            return {
                "success": True,
                "allowed": validation['allowed'],
                "quality_score": gov.get('quality_score', 0.0),
                "trust_gate_passed": gov.get('trust_gate_passed', False)
            }
        
        elif tool_name == "semantic_get_metadata":
            asset = server._get_asset(tool_input['asset_id'])
            columns = []
            if asset.data_format == "structured":
                for col in asset.columns[:10]:
                    columns.append({
                        'name': col.name,
                        'data_type': col.data_type,
                        'is_primary_key': col.is_primary_key
                    })
            return {"success": True, "asset": {"name": asset.name, "columns": columns}}
        
        elif tool_name == "semantic_generate_metadata":
            asset = server._get_asset(tool_input['asset_id'])
            columns_metadata = []
            if asset.data_format == "structured":
                for col in asset.columns[:3]:
                    try:
                        description = generator.generate_column_description(
                            column_name=col.name,
                            data_type=col.data_type,
                            table_context=asset.description
                        )
                        columns_metadata.append({'column_name': col.name, 'generated_description': description})
                    except:
                        pass
            return {"success": True, "columns": columns_metadata}
        
        elif tool_name == "semantic_auto_generate":
            asset = server._get_asset(tool_input['asset_id'])
            metrics = generator.infer_metrics(
                table_name=asset.name,
                columns=[{"name": c.name, "data_type": c.data_type} for c in asset.columns]
            )
            dimensions = generator.infer_dimensions(
                table_name=asset.name,
                columns=[{"name": c.name, "data_type": c.data_type} for c in asset.columns]
            )
            return {"success": True, "metrics": metrics[:5], "dimensions": dimensions[:5]}
        
        elif tool_name == "semantic_discover_relationships":
            graph = server.relationship_engine.discover(
                asset_id=tool_input['asset_id'],
                max_depth=tool_input.get('max_depth', 1)
            )
            nodes = [{'asset_id': n.asset_id, 'asset_name': n.asset_name} for n in graph.nodes]
            edges = [{'source': e.source_id, 'target': e.target_id, 'type': e.relationship_type} for e in graph.edges]
            return {"success": True, "nodes": nodes, "edges": edges}
        
        elif tool_name == "semantic_get_query_template":
            template = server.structured_handler.get_query_template(
                asset_id=tool_input['asset_id'],
                columns=tool_input.get('columns'),
                filters=None
            )
            return {"success": True, "query": template['query']}
        
        return {"success": False, "error": f"Unknown tool: {tool_name}"}
    
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.route('/')
def index():
    """Main page with agent chat."""
    return render_template('agent_chat.html', config={
        'aws_region': config.aws_region,
        'glue_catalog': config.glue_catalog_id,
        's3_bucket': config.s3_bucket,
        'trust_threshold': config.trust_threshold
    })

@app.route('/api/chat', methods=['POST'])
def chat():
    """Chat with the agent (streaming response)."""
    data = request.json
    user_message = data.get('message', '')
    
    def generate():
        """Generate streaming response."""
        messages = [{"role": "user", "content": [{"text": user_message}]}]
        
        max_iterations = 10
        iteration = 0
        
        while iteration < max_iterations:
            iteration += 1
            
            # Send iteration marker
            yield f"data: {json.dumps({'type': 'iteration', 'number': iteration})}\n\n"
            
            # Call Bedrock
            response = bedrock.converse(
                modelId="us.anthropic.claude-sonnet-4-5-20250514-v1:0",
                messages=messages,
                toolConfig={"tools": TOOLS},
                system=[{"text": """You are a data analyst with access to a governed semantic layer.

Your tools provide discovery, validation, metadata, AI generation, and query templates.

Key principles:
1. Discover assets first if unsure what's available
2. Validate quality before using data (trust gate at 85%)
3. Use AI features to understand data better
4. Explain your reasoning clearly
5. Present findings with quality scores

The semantic layer ensures only high-quality data (>85%) is accessible."""}]
            )
            
            stop_reason = response['stopReason']
            output = response['output']
            
            if stop_reason == 'tool_use':
                # Agent wants to use tools
                tool_uses = [block for block in output['message']['content'] if 'toolUse' in block]
                
                # Send agent thinking
                text_blocks = [block['text'] for block in output['message']['content'] if 'text' in block]
                if text_blocks:
                    for text in text_blocks:
                        yield f"data: {json.dumps({'type': 'thinking', 'text': text})}\n\n"
                
                messages.append(output['message'])
                
                # Execute tools
                tool_results = []
                for tool_use in tool_uses:
                    tool_name = tool_use['toolUse']['name']
                    tool_input = tool_use['toolUse']['input']
                    tool_use_id = tool_use['toolUse']['toolUseId']
                    
                    # Send tool call
                    yield f"data: {json.dumps({'type': 'tool_call', 'name': tool_name, 'input': tool_input})}\n\n"
                    
                    # Execute
                    result = execute_tool(tool_name, tool_input)
                    
                    # Send tool result
                    yield f"data: {json.dumps({'type': 'tool_result', 'name': tool_name, 'result': result})}\n\n"
                    
                    tool_results.append({
                        "toolResult": {
                            "toolUseId": tool_use_id,
                            "content": [{"json": result}]
                        }
                    })
                
                messages.append({"role": "user", "content": tool_results})
            
            elif stop_reason == 'end_turn':
                # Final answer
                text_blocks = [block['text'] for block in output['message']['content'] if 'text' in block]
                for text in text_blocks:
                    yield f"data: {json.dumps({'type': 'answer', 'text': text})}\n\n"
                
                yield f"data: {json.dumps({'type': 'done', 'iterations': iteration})}\n\n"
                break
            
            else:
                yield f"data: {json.dumps({'type': 'error', 'message': f'Unexpected stop: {stop_reason}'})}\n\n"
                break
    
    return Response(generate(), mimetype='text/event-stream')

if __name__ == '__main__':
    print("=" * 70)
    print("MCP Semantic Layer Extension - Agent Chat")
    print("=" * 70)
    print(f"\nAWS Region: {config.aws_region}")
    print(f"Glue Catalog: {config.glue_catalog_id}")
    print(f"S3 Bucket: {config.s3_bucket}")
    print(f"Model: Claude Sonnet 4.5")
    print("\nStarting web server...")
    print("Open your browser to: http://localhost:5001")
    print("\nPress Ctrl+C to stop")
    print("=" * 70)
    
    app.run(debug=True, host='0.0.0.0', port=5001)
