#!/usr/bin/env python3
"""
End-to-End Agent Flow UI for AWS Semantic Layer.

Shows the complete workflow:
1. User asks question
2. Agent discovers assets (semantic layer)
3. Agent validates quality (Trust Gate)
4. Agent gets SQL template (semantic layer)
5. Agent executes query (AWS Data Processing MCP - simulated)
6. Agent returns governed results
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, render_template, jsonify, request
from dotenv import load_dotenv
load_dotenv()

from orchestrator_semantic import SemanticLayerOrchestrator
import time
import boto3

app = Flask(__name__)

# Initialize semantic layer
semantic_layer = SemanticLayerOrchestrator(trust_threshold=0.85)

# Initialize Athena client for query execution
athena = boto3.client('athena', region_name=semantic_layer.region)

@app.route('/')
def index():
    """Main agent flow UI."""
    return render_template('agent_flow.html')

@app.route('/api/agent/ask', methods=['POST'])
def agent_ask():
    """
    Process user question through complete agent workflow.
    
    Returns step-by-step execution with semantic layer integration.
    """
    data = request.json
    question = data.get('question', '')
    
    steps = []
    
    try:
        # Step 1: Agent analyzes question
        steps.append({
            'step': 1,
            'title': '🤖 Agent Analyzes Question',
            'status': 'running',
            'message': f'Question: "{question}"',
            'details': 'Agent identifies that this requires customer data...'
        })
        time.sleep(0.5)
        
        # Step 2: Agent discovers assets via Semantic Layer
        steps.append({
            'step': 2,
            'title': '🔍 Semantic Layer: Discover Assets',
            'status': 'running',
            'message': 'Calling discover_assets(search_query="customer")',
            'details': 'Searching DataZone catalog for customer-related data...'
        })
        
        assets = semantic_layer.discover_assets(search_query="customer")
        
        steps[-1]['status'] = 'success'
        steps[-1]['details'] = f'Found {len(assets)} assets: {", ".join([a.name for a in assets])}'
        steps[-1]['data'] = [
            {
                'asset_id': a.asset_id,
                'name': a.name,
                'quality_score': a.quality_assessment.score,
                'quality_status': 'TRUSTED' if a.quality_assessment.passed else 'UNSAFE'
            }
            for a in assets
        ]
        
        # Step 3: Agent picks best asset
        trusted_assets = [a for a in assets if a.quality_assessment.passed]
        if not trusted_assets:
            steps.append({
                'step': 3,
                'title': '❌ No Trusted Data Available',
                'status': 'error',
                'message': 'All customer datasets have quality issues',
                'details': 'Trust Gate would block all available data'
            })
            return jsonify({'success': False, 'steps': steps})
        
        chosen_asset = trusted_assets[0]
        
        steps.append({
            'step': 3,
            'title': '🎯 Agent Selects Asset',
            'status': 'success',
            'message': f'Selected: {chosen_asset.name}',
            'details': f'Quality score: {chosen_asset.quality_assessment.score:.2f}, Status: TRUSTED',
            'data': {
                'asset_id': chosen_asset.asset_id,
                'name': chosen_asset.name,
                'description': chosen_asset.description
            }
        })
        
        # Step 4: Agent validates via Trust Gate
        steps.append({
            'step': 4,
            'title': '🔒 Semantic Layer: Trust Gate Validation',
            'status': 'running',
            'message': f'Calling validate_query_access(asset_id="{chosen_asset.asset_id}")',
            'details': 'Checking data quality against threshold (0.85)...'
        })
        
        validation = semantic_layer.validate_query_access(chosen_asset.asset_id)
        
        if validation['allowed']:
            steps[-1]['status'] = 'success'
            steps[-1]['details'] = f'✅ TRUST GATE PASSED - Quality: {validation["quality_score"]:.2f} >= 0.85'
            steps[-1]['data'] = validation
        else:
            steps[-1]['status'] = 'error'
            steps[-1]['details'] = f'❌ TRUST GATE BLOCKED - Quality: {validation["quality_score"]:.2f} < 0.85'
            steps[-1]['data'] = validation
            return jsonify({'success': False, 'steps': steps})
        
        # Step 5: Agent gets SQL template
        steps.append({
            'step': 5,
            'title': '📝 Semantic Layer: Get SQL Template',
            'status': 'running',
            'message': f'Calling get_query_template(asset_id="{chosen_asset.asset_id}")',
            'details': 'Generating SQL query template...'
        })
        
        template = semantic_layer.get_query_template(chosen_asset.asset_id)
        
        steps[-1]['status'] = 'success'
        steps[-1]['details'] = f'Generated SQL for {template.database}.{template.table}'
        steps[-1]['data'] = {
            'database': template.database,
            'table': template.table,
            'query': template.suggested_query,
            'columns': [c['name'] for c in template.available_columns[:5]]
        }
        
        # Step 6: Agent executes query via AWS Data Processing MCP
        steps.append({
            'step': 6,
            'title': '⚡ AWS Data Processing MCP: Execute Query',
            'status': 'running',
            'message': 'Calling athena_query(query=template.suggested_query)',
            'details': 'Executing query on Athena...'
        })
        
        # Execute actual query
        try:
            query_execution_id = athena.start_query_execution(
                QueryString=template.suggested_query,
                QueryExecutionContext={'Database': template.database},
                WorkGroup=os.getenv('ATHENA_WORKGROUP', 'primary'),
                ResultConfiguration={
                    'OutputLocation': os.getenv('ATHENA_OUTPUT_LOCATION')
                }
            )['QueryExecutionId']
            
            # Wait for query to complete
            max_wait = 10
            waited = 0
            while waited < max_wait:
                status_response = athena.get_query_execution(QueryExecutionId=query_execution_id)
                state = status_response['QueryExecution']['Status']['State']
                
                if state == 'SUCCEEDED':
                    # Get results
                    results_response = athena.get_query_results(QueryExecutionId=query_execution_id)
                    rows = results_response['ResultSet']['Rows']
                    
                    if rows:
                        headers = [col['VarCharValue'] for col in rows[0]['Data']]
                        data_rows = []
                        for row in rows[1:6]:  # First 5 rows
                            values = [col.get('VarCharValue', '') for col in row['Data']]
                            data_rows.append(dict(zip(headers, values)))
                        
                        steps[-1]['status'] = 'success'
                        steps[-1]['details'] = f'Query completed in {waited}s. Retrieved {len(rows)-1} rows.'
                        steps[-1]['data'] = {
                            'query_id': query_execution_id,
                            'row_count': len(rows) - 1,
                            'sample_data': data_rows
                        }
                        break
                    
                elif state in ('FAILED', 'CANCELLED'):
                    reason = status_response['QueryExecution']['Status'].get('StateChangeReason', 'Unknown')
                    steps[-1]['status'] = 'error'
                    steps[-1]['details'] = f'Query failed: {reason}'
                    return jsonify({'success': False, 'steps': steps})
                
                time.sleep(1)
                waited += 1
            
            if waited >= max_wait:
                steps[-1]['status'] = 'warning'
                steps[-1]['details'] = 'Query still running (taking longer than expected)'
                
        except Exception as e:
            steps[-1]['status'] = 'error'
            steps[-1]['details'] = f'Query execution error: {str(e)}'
            return jsonify({'success': False, 'steps': steps})
        
        # Step 7: Agent combines results with business context
        steps.append({
            'step': 7,
            'title': '🎨 Agent: Combine Results with Business Context',
            'status': 'success',
            'message': 'Enriching data with semantic layer metadata',
            'details': 'Adding business descriptions, glossary terms, and quality scores...',
            'data': {
                'business_context': {
                    'name': chosen_asset.name,
                    'description': chosen_asset.description,
                    'glossary_terms': chosen_asset.glossary_terms,
                    'owner': chosen_asset.owner,
                    'quality_score': chosen_asset.quality_assessment.score
                },
                'governance': {
                    'trust_gate': 'PASSED',
                    'quality_threshold': 0.85,
                    'audit_trail': query_execution_id if 'query_execution_id' in locals() else 'N/A'
                }
            }
        })
        
        # Step 8: Final response
        steps.append({
            'step': 8,
            'title': '✅ Agent: Return Governed Results',
            'status': 'success',
            'message': 'Query completed successfully with full governance',
            'details': f'Returned {len(data_rows) if "data_rows" in locals() else 0} rows with business context and quality validation'
        })
        
        return jsonify({
            'success': True,
            'steps': steps,
            'summary': {
                'question': question,
                'asset_used': chosen_asset.name,
                'quality_score': chosen_asset.quality_assessment.score,
                'trust_gate': 'PASSED',
                'rows_returned': len(data_rows) if 'data_rows' in locals() else 0
            }
        })
        
    except Exception as e:
        steps.append({
            'step': len(steps) + 1,
            'title': '❌ Error',
            'status': 'error',
            'message': str(e),
            'details': 'Workflow failed'
        })
        return jsonify({'success': False, 'steps': steps, 'error': str(e)})

@app.route('/api/config', methods=['GET'])
def get_config():
    """Get configuration."""
    return jsonify({
        'success': True,
        'domain_id': semantic_layer.domain_id,
        'region': semantic_layer.region,
        'trust_threshold': semantic_layer.trust_threshold,
    })

if __name__ == '__main__':
    print("=" * 70)
    print("  AWS SEMANTIC LAYER - AGENT FLOW UI")
    print("=" * 70)
    print(f"\n✓ Domain ID: {semantic_layer.domain_id}")
    print(f"✓ Trust Threshold: {semantic_layer.trust_threshold}")
    print(f"\n🌐 Open your browser to: http://localhost:5002")
    print("\nThis UI shows the complete end-to-end agent workflow:")
    print("  1. Agent discovers assets (Semantic Layer)")
    print("  2. Agent validates quality (Trust Gate)")
    print("  3. Agent gets SQL template (Semantic Layer)")
    print("  4. Agent executes query (AWS Data Processing MCP)")
    print("  5. Agent returns governed results")
    print("\nPress Ctrl+C to stop the server\n")
    
    app.run(debug=True, port=5002, host='0.0.0.0')
