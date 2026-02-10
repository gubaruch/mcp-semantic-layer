#!/usr/bin/env python3
"""
Interactive Web UI for AWS Semantic Layer MCP Server.

Provides a visual interface to test:
- Asset discovery
- Trust Gate validation
- SQL template generation
- Business metadata exploration
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, render_template, jsonify, request
from dotenv import load_dotenv
load_dotenv()

from orchestrator_semantic import SemanticLayerOrchestrator

app = Flask(__name__)

# Initialize semantic layer
orchestrator = SemanticLayerOrchestrator(trust_threshold=0.85)

@app.route('/')
def index():
    """Main UI page."""
    return render_template('semantic_layer.html')

@app.route('/api/discover', methods=['POST'])
def discover_assets():
    """Discover assets by business terms."""
    data = request.json
    search_query = data.get('search_query', '')
    
    try:
        assets = orchestrator.discover_assets(search_query=search_query)
        
        return jsonify({
            'success': True,
            'asset_count': len(assets),
            'assets': [
                {
                    'asset_id': a.asset_id,
                    'name': a.name,
                    'description': a.description,
                    'quality_score': a.quality_assessment.score,
                    'quality_status': 'TRUSTED' if a.quality_assessment.passed else 'UNSAFE',
                    'glossary_terms': a.glossary_terms,
                    'owner': a.owner,
                    'usage_tips': a.usage_tips,
                    'columns': a.columns,
                    'has_datazone_metadata': a.has_datazone_metadata,
                }
                for a in assets
            ]
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/validate/<asset_id>', methods=['GET'])
def validate_access(asset_id):
    """Validate query access (Trust Gate)."""
    try:
        validation = orchestrator.validate_query_access(asset_id)
        
        return jsonify({
            'success': True,
            'asset_id': asset_id,
            **validation
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/template/<asset_id>', methods=['GET'])
def get_template(asset_id):
    """Get SQL query template."""
    try:
        template = orchestrator.get_query_template(asset_id)
        
        return jsonify({
            'success': True,
            'asset_id': asset_id,
            'database': template.database,
            'table': template.table,
            'suggested_query': template.suggested_query,
            'columns': [
                {
                    'name': col['name'],
                    'type': col['type'],
                    'comment': col.get('comment', '')
                }
                for col in template.available_columns
            ],
            'sample_filters': template.sample_filters,
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/metadata/<asset_id>', methods=['GET'])
def get_metadata(asset_id):
    """Get complete asset metadata."""
    try:
        metadata = orchestrator.get_asset_metadata(asset_id)
        
        return jsonify({
            'success': True,
            'asset_id': metadata.asset_id,
            'name': metadata.name,
            'description': metadata.description,
            'owner': metadata.owner,
            'glossary_terms': metadata.glossary_terms,
            'usage_tips': metadata.usage_tips,
            'database': metadata.database,
            'table_name': metadata.table_name,
            'columns': metadata.columns,
            'quality_score': metadata.quality_assessment.score,
            'quality_status': 'TRUSTED' if metadata.quality_assessment.passed else 'UNSAFE',
            'quality_rules_evaluated': metadata.quality_assessment.rules_evaluated,
            'quality_rules_passed': metadata.quality_assessment.rules_passed,
            'failed_rules': metadata.quality_assessment.failed_rules,
            'has_datazone_metadata': metadata.has_datazone_metadata,
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/config', methods=['GET'])
def get_config():
    """Get semantic layer configuration."""
    return jsonify({
        'success': True,
        'domain_id': orchestrator.domain_id,
        'region': orchestrator.region,
        'trust_threshold': orchestrator.trust_threshold,
    })

if __name__ == '__main__':
    print("=" * 70)
    print("  AWS SEMANTIC LAYER - INTERACTIVE UI")
    print("=" * 70)
    print(f"\n✓ Domain ID: {orchestrator.domain_id}")
    print(f"✓ Trust Threshold: {orchestrator.trust_threshold}")
    print(f"\n🌐 Open your browser to: http://localhost:5001")
    print("\nPress Ctrl+C to stop the server\n")
    
    app.run(debug=True, port=5001, host='0.0.0.0')
