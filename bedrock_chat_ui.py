#!/usr/bin/env python3
"""Simple chat UI using AWS Bedrock and Semantic Layer."""

import os
import json
import boto3
from flask import Flask, render_template, request, jsonify, Response
from flask_cors import CORS

from semantic_layer.models.config import SemanticLayerConfig
from semantic_layer.aws.glue_handler import GlueStructuredHandler
from semantic_layer.aws.s3_handler import S3UnstructuredHandler
from semantic_layer.core.discovery import AssetDiscoveryEngine
from semantic_layer.core.quality import QualityAssessmentFramework
from semantic_layer.core.trust_gate import TrustGateEnforcer
from semantic_layer.models.asset import SemanticAsset

app = Flask(__name__)
CORS(app)

# Initialize Bedrock client
bedrock_runtime = boto3.client(
    service_name='bedrock-runtime',
    region_name=os.getenv('AWS_REGION', 'us-east-1')
)

# Initialize semantic layer components
config = SemanticLayerConfig.from_env()
structured_handler = GlueStructuredHandler(
    catalog_id=config.glue_catalog_id,
    region=config.aws_region
)
unstructured_handler = S3UnstructuredHandler(
    bucket=config.s3_bucket or os.getenv("DATA_BUCKET", "governed-truth-demo-data-125622521991"),
    region=config.aws_region
)
quality_framework = QualityAssessmentFramework(
    structured_handler=structured_handler,
    unstructured_handler=unstructured_handler,
    trust_threshold=config.trust_threshold
)
trust_gate = TrustGateEnforcer(
    quality_framework=quality_framework,
    trust_threshold=config.trust_threshold
)
discovery_engine = AssetDiscoveryEngine(
    structured_handler=structured_handler,
    unstructured_handler=unstructured_handler,
    quality_framework=quality_framework
)

# Define tools for Claude
TOOLS = [
    {
        "name": "semantic_discover",
        "description": "Discover data assets by business terms. Returns tables and documents with quality scores.",
        "input_schema": {
            "type": "object",
            "properties": {
                "search_query": {
                    "type": "string",
                    "description": "Search query for finding assets"
                },
                "glossary_terms": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of glossary terms to search for"
                }
            }
        }
    },
    {
        "name": "semantic_validate",
        "description": "Validate if an asset meets quality thresholds (trust gate at 85%). Returns quality score and access status.",
        "input_schema": {
            "type": "object",
            "properties": {
                "asset_id": {
                    "type": "string",
                    "description": "ID of the asset to validate (e.g., 'database.table_name')"
                }
            },
            "required": ["asset_id"]
        }
    },
    {
        "name": "semantic_get_metadata",
        "description": "Get complete metadata for an asset including columns, data types, and governance info.",
        "input_schema": {
            "type": "object",
            "properties": {
                "asset_id": {
                    "type": "string",
                    "description": "ID of the asset to get metadata for"
                }
            },
            "required": ["asset_id"]
        }
    }
]

def execute_tool(tool_name, tool_input):
    """Execute a semantic layer tool."""
    try:
        if tool_name == "semantic_discover":
            result = discovery_engine.discover(
                search_query=tool_input.get('search_query'),
                glossary_terms=tool_input.get('glossary_terms'),
                min_quality_score=None,
                asset_types=None
            )
            return result
        
        elif tool_name == "semantic_validate":
            asset_id = tool_input['asset_id']
            structured_asset = structured_handler.get_asset(asset_id)
            asset = SemanticAsset.from_structured(structured_asset)
            result = trust_gate.validate(asset, "read")
            return result
        
        elif tool_name == "semantic_get_metadata":
            asset_id = tool_input['asset_id']
            structured_asset = structured_handler.get_asset(asset_id)
            asset = SemanticAsset.from_structured(structured_asset)
            governance = quality_framework.assess_quality(asset)
            return {
                "asset": asset.to_dict(),
                "governance": governance.to_dict()
            }
        
        else:
            return {"error": f"Unknown tool: {tool_name}"}
    
    except Exception as e:
        return {"error": str(e)}

@app.route('/')
def index():
    """Serve the chat UI with architecture visualization."""
    return render_template('bedrock_chat_visual.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chat messages with streaming."""
    data = request.json
    messages = data.get('messages', [])
    
    def generate():
        """Stream responses from Bedrock."""
        # Signal: User input received
        yield f"data: {json.dumps({'type': 'flow', 'step': 'user'})}\n\n"
        
        # Signal: Flask processing
        yield f"data: {json.dumps({'type': 'flow', 'step': 'flask'})}\n\n"
        
        # Prepare the request for Claude
        request_body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 4096,
            "temperature": 0.7,
            "messages": messages,
            "tools": TOOLS
        }
        
        # Signal: Calling Bedrock
        yield f"data: {json.dumps({'type': 'flow', 'step': 'bedrock'})}\n\n"
        
        # Call Bedrock with streaming using inference profile
        response = bedrock_runtime.invoke_model_with_response_stream(
            modelId="us.anthropic.claude-sonnet-4-20250514-v1:0",
            body=json.dumps(request_body)
        )
        
        # Process the stream
        tool_use_blocks = []
        current_text = ""
        
        for event in response['body']:
            chunk = json.loads(event['chunk']['bytes'])
            
            if chunk['type'] == 'content_block_start':
                content_block = chunk.get('content_block', {})
                if content_block.get('type') == 'tool_use':
                    tool_use_blocks.append({
                        'id': content_block.get('id'),
                        'name': content_block.get('name'),
                        'input': {}
                    })
            
            elif chunk['type'] == 'content_block_delta':
                delta = chunk.get('delta', {})
                
                if delta.get('type') == 'text_delta':
                    text = delta.get('text', '')
                    current_text += text
                    yield f"data: {json.dumps({'type': 'text', 'content': text})}\n\n"
                
                elif delta.get('type') == 'input_json_delta':
                    if tool_use_blocks:
                        partial_json = delta.get('partial_json', '')
                        tool_use_blocks[-1]['input_partial'] = tool_use_blocks[-1].get('input_partial', '') + partial_json
            
            elif chunk['type'] == 'content_block_stop':
                # Tool use complete, execute it
                if tool_use_blocks:
                    tool_block = tool_use_blocks[-1]
                    if 'input_partial' in tool_block:
                        tool_block['input'] = json.loads(tool_block['input_partial'])
                        
                        # Signal: Tool execution starting
                        yield f"data: {json.dumps({'type': 'flow', 'step': 'semantic_layer'})}\n\n"
                        
                        # Execute the tool
                        yield f"data: {json.dumps({'type': 'tool_start', 'tool': tool_block['name']})}\n\n"
                        
                        # Signal: AWS service call
                        yield f"data: {json.dumps({'type': 'flow', 'step': 'aws'})}\n\n"
                        
                        result = execute_tool(tool_block['name'], tool_block['input'])
                        
                        yield f"data: {json.dumps({'type': 'tool_result', 'tool': tool_block['name'], 'result': result})}\n\n"
                        
                        # Continue conversation with tool result
                        messages.append({
                            "role": "assistant",
                            "content": [{
                                "type": "tool_use",
                                "id": tool_block['id'],
                                "name": tool_block['name'],
                                "input": tool_block['input']
                            }]
                        })
                        messages.append({
                            "role": "user",
                            "content": [{
                                "type": "tool_result",
                                "tool_use_id": tool_block['id'],
                                "content": json.dumps(result)
                            }]
                        })
                        
                        # Make another call to get Claude's response
                        request_body['messages'] = messages
                        response2 = bedrock_runtime.invoke_model_with_response_stream(
                            modelId="us.anthropic.claude-sonnet-4-20250514-v1:0",
                            body=json.dumps(request_body)
                        )
                        
                        for event2 in response2['body']:
                            chunk2 = json.loads(event2['chunk']['bytes'])
                            if chunk2['type'] == 'content_block_delta':
                                delta2 = chunk2.get('delta', {})
                                if delta2.get('type') == 'text_delta':
                                    text2 = delta2.get('text', '')
                                    yield f"data: {json.dumps({'type': 'text', 'content': text2})}\n\n"
        
        yield f"data: {json.dumps({'type': 'done'})}\n\n"
    
    return Response(generate(), mimetype='text/event-stream')

if __name__ == '__main__':
    print("\n" + "="*60)
    print("Starting Bedrock Chat UI")
    print("="*60)
    print(f"AWS Region: {config.aws_region}")
    print(f"Model: Claude Sonnet 4")
    print(f"Trust Threshold: {config.trust_threshold}")
    print("="*60 + "\n")
    
    app.run(host='0.0.0.0', port=8080, debug=True)
