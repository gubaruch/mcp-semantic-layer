#!/usr/bin/env python3
"""
Governed-Truth MCP Dashboard
Interactive web UI to visualize data governance flow and query execution.
"""

from flask import Flask, render_template, jsonify, request
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from dotenv import load_dotenv
load_dotenv()

from orchestrator import DataZoneGlueOrchestrator, GovernedDataException
import time
import json

app = Flask(__name__)

# Global orchestrator instance
orchestrator = None

def get_orchestrator():
    global orchestrator
    if orchestrator is None:
        orchestrator = DataZoneGlueOrchestrator(trust_threshold=0.85)
    return orchestrator

@app.route('/')
def index():
    """Main dashboard page."""
    return render_template('index.html')

@app.route('/agent')
def agent_demo():
    """Agent reasoning demo page."""
    with open(os.path.join(os.path.dirname(__file__), 'agent_demo.html'), 'r') as f:
        return f.read()

@app.route('/api/tables')
def get_tables():
    """Get list of available tables."""
    try:
        orch = get_orchestrator()
        response = orch.glue.get_tables(DatabaseName='governed_truth_db')
        
        tables = []
        for table in response['TableList']:
            tables.append({
                'name': table['Name'],
                'columns': [col['Name'] for col in table['StorageDescriptor']['Columns']],
                'location': table['StorageDescriptor'].get('Location', ''),
                'row_count': table.get('Parameters', {}).get('recordCount', 'Unknown')
            })
        
        return jsonify({'success': True, 'tables': tables})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/query', methods=['POST'])
def execute_query():
    """Execute a query and return results with flow tracking."""
    try:
        data = request.json
        table = data.get('table')
        filters = data.get('filters', [])
        
        orch = get_orchestrator()
        
        # Track execution steps
        steps = []
        
        # Step 1: Query building
        steps.append({
            'step': 1,
            'name': 'Build SQL Query',
            'status': 'running',
            'timestamp': time.time()
        })
        
        where_clause = ""
        if filters:
            conditions = []
            for f in filters:
                column = f['column']
                operator = f.get('operator', '=')
                value = f['value']
                if isinstance(value, str):
                    value = f"'{value}'"
                conditions.append(f"{column} {operator} {value}")
            where_clause = " WHERE " + " AND ".join(conditions)
        
        query = f"SELECT * FROM governed_truth_db.{table}{where_clause} LIMIT 100"
        
        steps[0]['status'] = 'completed'
        steps[0]['details'] = {'query': query}
        
        # Step 2: Submit to Athena
        steps.append({
            'step': 2,
            'name': 'Submit to AWS Athena',
            'status': 'running',
            'timestamp': time.time()
        })
        
        start_time = time.time()
        response = orch.athena.start_query_execution(
            QueryString=query,
            QueryExecutionContext={"Database": 'governed_truth_db'},
            WorkGroup=orch.athena_workgroup,
            ResultConfiguration={"OutputLocation": orch.athena_output_location},
        )
        execution_id = response["QueryExecutionId"]
        
        steps[1]['status'] = 'completed'
        steps[1]['details'] = {'execution_id': execution_id}
        
        # Step 3: Wait for completion
        steps.append({
            'step': 3,
            'name': 'Execute Query',
            'status': 'running',
            'timestamp': time.time()
        })
        
        while True:
            status = orch.athena.get_query_execution(QueryExecutionId=execution_id)
            state = status["QueryExecution"]["Status"]["State"]
            
            if state == "SUCCEEDED":
                break
            elif state in ("FAILED", "CANCELLED"):
                reason = status["QueryExecution"]["Status"].get("StateChangeReason", "Unknown")
                steps[2]['status'] = 'failed'
                steps[2]['details'] = {'error': reason}
                return jsonify({
                    'success': False,
                    'error': reason,
                    'steps': steps
                }), 500
            
            time.sleep(0.5)
        
        execution_time_ms = int((time.time() - start_time) * 1000)
        steps[2]['status'] = 'completed'
        steps[2]['details'] = {'execution_time_ms': execution_time_ms}
        
        # Step 4: Fetch results
        steps.append({
            'step': 4,
            'name': 'Fetch Results from S3',
            'status': 'running',
            'timestamp': time.time()
        })
        
        results_response = orch.athena.get_query_results(QueryExecutionId=execution_id)
        rows = results_response["ResultSet"]["Rows"]
        
        if not rows:
            steps[3]['status'] = 'completed'
            steps[3]['details'] = {'row_count': 0}
            return jsonify({
                'success': True,
                'data': [],
                'steps': steps,
                'execution_time_ms': execution_time_ms
            })
        
        # Parse results
        headers = [col["VarCharValue"] for col in rows[0]["Data"]]
        data_rows = []
        for row in rows[1:]:
            values = [col.get("VarCharValue") for col in row["Data"]]
            data_rows.append(dict(zip(headers, values)))
        
        steps[3]['status'] = 'completed'
        steps[3]['details'] = {'row_count': len(data_rows)}
        
        return jsonify({
            'success': True,
            'data': data_rows,
            'steps': steps,
            'execution_time_ms': execution_time_ms,
            'execution_id': execution_id
        })
        
    except Exception as e:
        import traceback
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500

@app.route('/api/stats')
def get_stats():
    """Get overall statistics."""
    try:
        orch = get_orchestrator()
        
        # Get table counts
        tables = ['customers_good', 'customers_bad', 'transactions', 'products']
        stats = {
            'tables': {},
            'total_records': 0
        }
        
        for table in tables:
            try:
                _, data, _ = orch.execute_athena_query(
                    database='governed_truth_db',
                    table=table,
                    filters=None
                )
                count = len(data)
                stats['tables'][table] = count
                stats['total_records'] += count
            except:
                stats['tables'][table] = 0
        
        return jsonify({'success': True, 'stats': stats})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/agent/ask', methods=['POST'])
def ask_agent():
    """Run the Strands agent with a user question."""
    try:
        data = request.json
        question = data.get('question')
        
        if not question:
            return jsonify({'success': False, 'error': 'No question provided'}), 400
        
        # Import here to avoid circular imports
        import boto3
        
        bedrock = boto3.client('bedrock-runtime', region_name='us-east-1')
        orch = get_orchestrator()
        
        # Define tools
        tools = [
            {
                "toolSpec": {
                    "name": "query_governed_data",
                    "description": "Query data from a governed table with quality enforcement",
                    "inputSchema": {
                        "json": {
                            "type": "object",
                            "properties": {
                                "table": {"type": "string"},
                                "filters": {"type": "array", "items": {"type": "object"}}
                            },
                            "required": ["table"]
                        }
                    }
                }
            }
        ]
        
        messages = [{"role": "user", "content": [{"text": question}]}]
        reasoning_steps = []
        
        # Agent loop
        for iteration in range(5):
            reasoning_steps.append({
                'iteration': iteration + 1,
                'type': 'thinking',
                'message': f'Iteration {iteration + 1}...'
            })
            
            response = bedrock.converse(
                modelId="us.anthropic.claude-3-5-sonnet-20241022-v2:0",
                messages=messages,
                toolConfig={"tools": tools}
            )
            
            stop_reason = response['stopReason']
            output = response['output']
            
            if stop_reason == 'tool_use':
                # Get reasoning
                text_blocks = [block['text'] for block in output['message']['content'] if 'text' in block]
                if text_blocks:
                    reasoning_steps.append({
                        'type': 'reasoning',
                        'message': text_blocks[0]
                    })
                
                messages.append(output['message'])
                
                # Execute tools
                tool_uses = [block for block in output['message']['content'] if 'toolUse' in block]
                tool_results = []
                
                for tool_use in tool_uses:
                    tool_name = tool_use['toolUse']['name']
                    tool_input = tool_use['toolUse']['input']
                    tool_use_id = tool_use['toolUse']['toolUseId']
                    
                    reasoning_steps.append({
                        'type': 'tool_call',
                        'tool': tool_name,
                        'input': tool_input
                    })
                    
                    # Execute
                    table = tool_input.get('table')
                    filters = tool_input.get('filters', [])
                    
                    try:
                        execution_id, data, exec_time = orch.execute_athena_query(
                            database='governed_truth_db',
                            table=table,
                            filters=filters
                        )
                        
                        result = {
                            "success": True,
                            "row_count": len(data),
                            "execution_time_ms": exec_time,
                            "data": data[:10]
                        }
                        
                        reasoning_steps.append({
                            'type': 'tool_result',
                            'success': True,
                            'message': f'Retrieved {len(data)} rows in {exec_time}ms'
                        })
                    except Exception as e:
                        result = {"success": False, "error": str(e)}
                        reasoning_steps.append({
                            'type': 'tool_result',
                            'success': False,
                            'message': str(e)
                        })
                    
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
                final_answer = text_blocks[0] if text_blocks else "No answer provided"
                
                reasoning_steps.append({
                    'type': 'final_answer',
                    'message': final_answer
                })
                
                return jsonify({
                    'success': True,
                    'answer': final_answer,
                    'reasoning_steps': reasoning_steps,
                    'iterations': iteration + 1
                })
        
        return jsonify({
            'success': False,
            'error': 'Max iterations reached',
            'reasoning_steps': reasoning_steps
        })
        
    except Exception as e:
        import traceback
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500

if __name__ == '__main__':
    print("=" * 70)
    print("🚀 Starting Governed-Truth MCP Dashboard")
    print("=" * 70)
    print("\n📊 Dashboard URL: http://localhost:5000")
    print("\n✨ Features:")
    print("   • Interactive query builder")
    print("   • Real-time flow visualization")
    print("   • Data quality indicators")
    print("   • Query execution tracking")
    print("\n" + "=" * 70)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
