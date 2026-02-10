#!/usr/bin/env python3
"""
Real Strands Agent with Bedrock that uses the Governed-Truth MCP Server.
No mockups - actual agent reasoning with real data.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

import boto3
import json
from orchestrator import DataZoneGlueOrchestrator

# Initialize Bedrock client
bedrock = boto3.client('bedrock-runtime', region_name='us-east-1')

# Initialize orchestrator (our MCP tools)
orchestrator = DataZoneGlueOrchestrator(trust_threshold=0.85)

# Define MCP tools for the agent
TOOLS = [
    {
        "toolSpec": {
            "name": "query_governed_data",
            "description": "Query data from a governed table with quality enforcement. Returns data only if quality score > 0.85.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "table": {
                            "type": "string",
                            "description": "Table name: customers_good, customers_bad, transactions, or products"
                        },
                        "filters": {
                            "type": "array",
                            "description": "Optional filters",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "column": {"type": "string"},
                                    "operator": {"type": "string"},
                                    "value": {"type": "string"}
                                }
                            }
                        }
                    },
                    "required": ["table"]
                }
            }
        }
    },
    {
        "toolSpec": {
            "name": "list_tables",
            "description": "List all available tables in the governed database",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {}
                }
            }
        }
    }
]

def execute_tool(tool_name, tool_input):
    """Execute MCP tool and return results."""
    print(f"\n🔧 Tool Call: {tool_name}")
    print(f"   Input: {json.dumps(tool_input, indent=2)}")
    
    if tool_name == "query_governed_data":
        table = tool_input.get('table')
        filters = tool_input.get('filters', [])
        
        try:
            execution_id, data, exec_time = orchestrator.execute_athena_query(
                database='governed_truth_db',
                table=table,
                filters=filters
            )
            
            result = {
                "success": True,
                "table": table,
                "row_count": len(data),
                "execution_time_ms": exec_time,
                "data": data[:10],  # Return first 10 rows
                "message": f"Retrieved {len(data)} rows from {table} in {exec_time}ms"
            }
            
            print(f"   ✓ Success: {len(data)} rows in {exec_time}ms")
            return result
            
        except Exception as e:
            print(f"   ❌ Error: {e}")
            return {
                "success": False,
                "error": str(e),
                "message": f"Failed to query {table}: {str(e)}"
            }
    
    elif tool_name == "list_tables":
        try:
            response = orchestrator.glue.get_tables(DatabaseName='governed_truth_db')
            tables = []
            for table in response['TableList']:
                tables.append({
                    'name': table['Name'],
                    'columns': [col['Name'] for col in table['StorageDescriptor']['Columns'][:5]]
                })
            
            print(f"   ✓ Found {len(tables)} tables")
            return {
                "success": True,
                "tables": tables,
                "message": f"Found {len(tables)} tables in governed_truth_db"
            }
        except Exception as e:
            print(f"   ❌ Error: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    return {"success": False, "error": "Unknown tool"}

def run_agent(user_question):
    """Run the Strands agent with Bedrock."""
    
    print("=" * 70)
    print("🤖 STRANDS AGENT WITH BEDROCK")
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
        
        # Call Bedrock with tools
        response = bedrock.converse(
            modelId="us.anthropic.claude-3-5-sonnet-20241022-v2:0",
            messages=messages,
            toolConfig={"tools": TOOLS}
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
        "What are the top 3 customers by revenue? Show their names and regions.",
        "Which products are selling the most? Give me the top 3.",
        "Try to query the customers_bad table and tell me what happens.",
        "How many transactions do we have in total?"
    ]
    
    print("\n" + "=" * 70)
    print("AVAILABLE DEMO QUESTIONS:")
    print("=" * 70)
    for i, q in enumerate(questions, 1):
        print(f"{i}. {q}")
    
    print("\n" + "=" * 70)
    
    # Get user input
    choice = input("\nSelect a question (1-4) or type your own: ").strip()
    
    if choice.isdigit() and 1 <= int(choice) <= len(questions):
        question = questions[int(choice) - 1]
    else:
        question = choice
    
    # Run the agent
    run_agent(question)
