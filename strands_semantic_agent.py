#!/usr/bin/env python3
"""
Strands Agent integrated with MCP Semantic Layer Extension.
End-to-end test with real Bedrock agent using semantic layer tools.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

import boto3
import json
from semantic_layer.models.config import SemanticLayerConfig
from semantic_layer_server import SemanticLayerServer
from semantic_layer.core.metadata_generator import AIMetadataGenerator

# Initialize Bedrock client
bedrock = boto3.client('bedrock-runtime', region_name=os.environ.get('AWS_REGION', 'us-east-1'))

# Initialize semantic layer
config = SemanticLayerConfig.from_env()
server = SemanticLayerServer(config)
generator = AIMetadataGenerator(region=config.aws_region)

# Define MCP tools for the agent
TOOLS = [
    {
        "toolSpec": {
            "name": "semantic_discover",
            "description": "Discover data assets by business terms. Returns tables and documents with quality scores and trust gate status.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "search_query": {
                            "type": "string",
                            "description": "Business terms to search for (e.g., 'customer revenue', 'product sales')"
                        },
                        "glossary_terms": {
                            "type": "array",
                            "description": "Specific glossary terms to filter by",
                            "items": {"type": "string"}
                        }
                    }
                }
            }
        }
    },
    {
        "toolSpec": {
            "name": "semantic_validate",
            "description": "Validate if an asset meets quality thresholds (trust gate). Returns quality score and whether access is allowed.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "asset_id": {
                            "type": "string",
                            "description": "Asset ID in format: database.table_name (e.g., 'semantic_demo_db.orders')"
                        }
                    },
                    "required": ["asset_id"]
                }
            }
        }
    },
    {
        "toolSpec": {
            "name": "semantic_get_metadata",
            "description": "Get complete metadata for an asset including columns, data types, descriptions, and governance info.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "asset_id": {
                            "type": "string",
                            "description": "Asset ID in format: database.table_name"
                        }
                    },
                    "required": ["asset_id"]
                }
            }
        }
    },
    {
        "toolSpec": {
            "name": "semantic_generate_metadata",
            "description": "Generate AI-powered metadata including column descriptions and LLM instructions using Bedrock.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "asset_id": {
                            "type": "string",
                            "description": "Asset ID to generate metadata for"
                        }
                    },
                    "required": ["asset_id"]
                }
            }
        }
    },
    {
        "toolSpec": {
            "name": "semantic_auto_generate",
            "description": "Auto-generate semantic definitions: infer metrics (SUM, AVG, COUNT) and dimensions (temporal, categorical) from table structure.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "asset_id": {
                            "type": "string",
                            "description": "Asset ID to analyze"
                        }
                    },
                    "required": ["asset_id"]
                }
            }
        }
    },
    {
        "toolSpec": {
            "name": "semantic_discover_relationships",
            "description": "Discover relationships between assets (foreign keys, semantic connections). Returns graph of related tables.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "asset_id": {
                            "type": "string",
                            "description": "Source asset ID"
                        },
                        "max_depth": {
                            "type": "integer",
                            "description": "Maximum depth to traverse (default: 1)"
                        }
                    },
                    "required": ["asset_id"]
                }
            }
        }
    },
    {
        "toolSpec": {
            "name": "semantic_get_query_template",
            "description": "Get SQL query template for an asset. Returns query string ready for Athena execution.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "asset_id": {
                            "type": "string",
                            "description": "Asset ID to query"
                        },
                        "columns": {
                            "type": "array",
                            "description": "Specific columns to select (optional)",
                            "items": {"type": "string"}
                        }
                    },
                    "required": ["asset_id"]
                }
            }
        }
    }
]

def execute_tool(tool_name, tool_input):
    """Execute semantic layer MCP tool and return results."""
    print(f"\n🔧 Tool Call: {tool_name}")
    print(f"   Input: {json.dumps(tool_input, indent=2)}")
    
    try:
        if tool_name == "semantic_discover":
            search_query = tool_input.get('search_query')
            glossary_terms = tool_input.get('glossary_terms', [])
            
            result = server.discovery_engine.discover(
                search_query=search_query if search_query else None,
                glossary_terms=glossary_terms if glossary_terms else None
            )
            
            # Format response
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
            
            print(f"   ✓ Found {len(assets)} assets")
            return {
                "success": True,
                "total_count": result.get('total_count', len(assets)),
                "assets": assets
            }
        
        elif tool_name == "semantic_validate":
            asset_id = tool_input.get('asset_id')
            asset = server._get_asset(asset_id)
            validation = server.trust_gate.validate(asset, "read")
            
            gov = validation['governance']
            quality_dims = gov.get('quality_dimensions') or {}
            
            print(f"   ✓ Quality: {gov.get('quality_score', 0)*100:.0f}%, Allowed: {validation['allowed']}")
            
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
        
        elif tool_name == "semantic_get_metadata":
            asset_id = tool_input.get('asset_id')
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
            
            print(f"   ✓ Retrieved metadata: {len(columns)} columns")
            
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
        
        elif tool_name == "semantic_generate_metadata":
            asset_id = tool_input.get('asset_id')
            asset = server._get_asset(asset_id)
            
            # Generate AI metadata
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
            
            # Generate LLM instructions
            try:
                llm_instructions = generator.generate_llm_instructions(
                    asset_name=asset.name,
                    asset_type=asset.asset_type,
                    columns=[{"name": c.name, "type": c.data_type} for c in asset.columns] if asset.data_format == "structured" else [],
                    business_context=asset.description
                )
            except Exception as e:
                llm_instructions = f'Error: {str(e)}'
            
            print(f"   ✓ Generated AI metadata for {len(columns_metadata)} columns")
            
            return {
                "success": True,
                "asset_id": asset_id,
                "columns": columns_metadata,
                "llm_instructions": llm_instructions
            }
        
        elif tool_name == "semantic_auto_generate":
            asset_id = tool_input.get('asset_id')
            asset = server._get_asset(asset_id)
            
            # Infer metrics and dimensions
            metrics = generator.infer_metrics(
                table_name=asset.name,
                columns=[{"name": c.name, "data_type": c.data_type} for c in asset.columns]
            )
            
            dimensions = generator.infer_dimensions(
                table_name=asset.name,
                columns=[{"name": c.name, "data_type": c.data_type} for c in asset.columns]
            )
            
            print(f"   ✓ Inferred {len(metrics)} metrics, {len(dimensions)} dimensions")
            
            return {
                "success": True,
                "table": asset.name,
                "metrics": metrics[:5],
                "dimensions": dimensions[:5]
            }
        
        elif tool_name == "semantic_discover_relationships":
            asset_id = tool_input.get('asset_id')
            max_depth = tool_input.get('max_depth', 1)
            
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
            
            print(f"   ✓ Found {len(nodes)} nodes, {len(edges)} relationships")
            
            return {
                "success": True,
                "source_asset": asset_id,
                "nodes": nodes,
                "edges": edges
            }
        
        elif tool_name == "semantic_get_query_template":
            asset_id = tool_input.get('asset_id')
            columns = tool_input.get('columns')
            
            template = server.structured_handler.get_query_template(
                asset_id=asset_id,
                columns=columns if columns else None,
                filters=None
            )
            
            print(f"   ✓ Generated query template")
            
            return {
                "success": True,
                "query_type": template['query_type'],
                "query": template['query'],
                "execution_note": "Execute via Athena MCP server"
            }
        
        else:
            return {"success": False, "error": f"Unknown tool: {tool_name}"}
    
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return {
            "success": False,
            "error": str(e)
        }

def run_agent(user_question):
    """Run the Strands agent with semantic layer tools."""
    
    print("=" * 70)
    print("🤖 STRANDS AGENT + MCP SEMANTIC LAYER")
    print("=" * 70)
    print(f"\n👤 User Question: {user_question}\n")
    
    messages = [
        {
            "role": "user",
            "content": [{"text": user_question}]
        }
    ]
    
    # Agent loop
    max_iterations = 10
    iteration = 0
    
    while iteration < max_iterations:
        iteration += 1
        print(f"\n{'='*70}")
        print(f"🔄 Iteration {iteration}")
        print(f"{'='*70}")
        
        # Call Bedrock with tools (Claude Sonnet 4.5)
        response = bedrock.converse(
            modelId="us.anthropic.claude-sonnet-4-5-20250514-v1:0",
            messages=messages,
            toolConfig={"tools": TOOLS},
            system=[{
                "text": """You are a data analyst with access to a governed semantic layer.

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
- Query templates are provided (never execute queries directly)"""
            }]
        )
        
        # Get response
        stop_reason = response['stopReason']
        output = response['output']
        
        print(f"\n🧠 Agent Thinking...")
        
        if stop_reason == 'tool_use':
            # Agent wants to use tools
            tool_uses = [block for block in output['message']['content'] if 'toolUse' in block]
            
            # Show agent's reasoning
            text_blocks = [block['text'] for block in output['message']['content'] if 'text' in block]
            if text_blocks:
                print(f"\n💭 Agent Reasoning:")
                for text in text_blocks:
                    print(f"   {text}")
            
            # Add assistant message
            messages.append(output['message'])
            
            # Execute tools
            tool_results = []
            for tool_use in tool_uses:
                tool_name = tool_use['toolUse']['name']
                tool_input = tool_use['toolUse']['input']
                tool_use_id = tool_use['toolUse']['toolUseId']
                
                # Execute the tool
                result = execute_tool(tool_name, tool_input)
                
                tool_results.append({
                    "toolResult": {
                        "toolUseId": tool_use_id,
                        "content": [{"json": result}]
                    }
                })
            
            # Add tool results to conversation
            messages.append({
                "role": "user",
                "content": tool_results
            })
            
        elif stop_reason == 'end_turn':
            # Agent has final answer
            text_blocks = [block['text'] for block in output['message']['content'] if 'text' in block]
            
            print(f"\n{'='*70}")
            print("✅ FINAL ANSWER")
            print(f"{'='*70}\n")
            
            for text in text_blocks:
                print(text)
            
            print(f"\n{'='*70}")
            print(f"Agent completed in {iteration} iterations")
            print(f"{'='*70}\n")
            break
        
        else:
            print(f"\n⚠️  Unexpected stop reason: {stop_reason}")
            break

if __name__ == "__main__":
    # Example questions
    questions = [
        "Find all customer-related tables and show their quality scores",
        "What columns are in the orders table? Generate AI descriptions for them.",
        "Analyze the orders table and tell me what metrics and dimensions you can infer",
        "Show me the relationships between orders, customers, and products tables",
        "Give me a SQL query template to analyze customer revenue by region"
    ]
    
    print("\n" + "=" * 70)
    print("SEMANTIC LAYER DEMO QUESTIONS:")
    print("=" * 70)
    for i, q in enumerate(questions, 1):
        print(f"{i}. {q}")
    
    print("\n" + "=" * 70)
    
    # Get user input
    choice = input("\nSelect a question (1-5) or type your own: ").strip()
    
    if choice.isdigit() and 1 <= int(choice) <= len(questions):
        question = questions[int(choice) - 1]
    else:
        question = choice if choice else questions[0]
    
    # Run the agent
    run_agent(question)
