#!/usr/bin/env python3
"""
Web UI for MCP Semantic Layer Extension Demo.

A simple Flask web application to interactively test the semantic layer.
"""

import os
import json
from flask import Flask, render_template, request, jsonify
from datetime import datetime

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

@app.route('/')
def index():
    """Main page."""
    return render_template('demo.html', config={
        'aws_region': config.aws_region,
        'glue_catalog': config.glue_catalog_id,
        's3_bucket': config.s3_bucket,
        'trust_threshold': config.trust_threshold
    })

@app.route('/api/discover', methods=['POST'])
def api_discover():
    """Discover assets by business terms."""
    try:
        data = request.json
        search_query = data.get('search_query', '')
        glossary_terms = data.get('glossary_terms', [])
        
        result = server.discovery_engine.discover(
            search_query=search_query if search_query else None,
            glossary_terms=glossary_terms if glossary_terms else None
        )
        
        # Format response
        assets = []
        for asset in result.get('assets', [])[:10]:
            assets.append({
                'id': asset.get('id'),
                'name': asset.get('name'),
                'description': asset.get('description'),
                'asset_type': asset.get('asset_type'),
                'data_format': asset.get('data_format'),
                'glossary_terms': asset.get('glossary_terms', []),
                'quality_score': asset.get('governance_metadata', {}).get('quality_score'),
                'trust_gate_passed': asset.get('governance_metadata', {}).get('trust_gate_passed')
            })
        
        return jsonify({
            'success': True,
            'total_count': result.get('total_count', len(assets)),
            'assets': assets
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/validate', methods=['POST'])
def api_validate():
    """Validate asset quality."""
    try:
        data = request.json
        asset_id = data.get('asset_id')
        
        if not asset_id:
            return jsonify({'success': False, 'error': 'asset_id required'}), 400
        
        asset = server._get_asset(asset_id)
        validation = server.trust_gate.validate(asset, "read")
        
        gov = validation['governance']  # This is already a dict
        quality_dims = gov.get('quality_dimensions') or {}
        
        return jsonify({
            'success': True,
            'allowed': validation['allowed'],
            'governance': {
                'quality_score': gov.get('quality_score', 0.0),
                'trust_gate_passed': gov.get('trust_gate_passed', False),
                'completeness': quality_dims.get('completeness', 0.0),
                'accuracy_score': quality_dims.get('accuracy', 0.0),
                'freshness_score': quality_dims.get('freshness', 0.0),
                'rules_evaluated': gov.get('rules_evaluated', 0),
                'rules_passed': gov.get('rules_passed', 0)
            },
            'message': validation.get('message', ''),
            'corrective_action': validation.get('corrective_action', '')
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/metadata', methods=['POST'])
def api_metadata():
    """Get asset metadata."""
    try:
        data = request.json
        asset_id = data.get('asset_id')
        
        if not asset_id:
            return jsonify({'success': False, 'error': 'asset_id required'}), 400
        
        asset = server._get_asset(asset_id)
        governance = server.quality_framework.assess_quality(asset)
        
        # Format columns
        columns = []
        if asset.data_format == "structured":
            for col in asset.columns[:10]:
                columns.append({
                    'name': col.name,
                    'data_type': col.data_type,
                    'is_nullable': col.is_nullable,
                    'is_primary_key': col.is_primary_key,
                    'is_foreign_key': col.is_foreign_key,
                    'description': col.description,
                    'glossary_term': col.glossary_term
                })
        
        quality_dims = governance.quality_dimensions or {}
        
        return jsonify({
            'success': True,
            'asset': {
                'id': asset.id,
                'name': asset.name,
                'description': asset.description,
                'asset_type': asset.asset_type,
                'data_format': asset.data_format,
                'database': asset.database,
                'schema_name': asset.schema_name,
                'owner': asset.owner,
                'glossary_terms': asset.glossary_terms,
                'tags': asset.tags,
                'columns': columns
            },
            'governance': {
                'quality_score': governance.quality_score,
                'trust_gate_passed': governance.trust_gate_passed,
                'completeness': quality_dims.get('completeness', 0.0),
                'accuracy_score': quality_dims.get('accuracy', 0.0),
                'freshness_score': quality_dims.get('freshness', 0.0),
                'rules_evaluated': governance.rules_evaluated,
                'rules_passed': governance.rules_passed
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/generate_metadata', methods=['POST'])
def api_generate_metadata():
    """Generate AI metadata."""
    try:
        data = request.json
        asset_id = data.get('asset_id')
        
        if not asset_id:
            return jsonify({'success': False, 'error': 'asset_id required'}), 400
        
        asset = server._get_asset(asset_id)
        
        # Generate column descriptions
        columns_metadata = []
        if asset.data_format == "structured":
            for col in asset.columns[:5]:
                try:
                    description = generator.generate_column_description(
                        column_name=col.name,
                        data_type=col.data_type,
                        table_context=asset.description
                    )
                    columns_metadata.append({
                        'column_name': col.name,
                        'data_type': col.data_type,
                        'generated_description': description
                    })
                except Exception as e:
                    columns_metadata.append({
                        'column_name': col.name,
                        'data_type': col.data_type,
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
        
        return jsonify({
            'success': True,
            'asset_id': asset_id,
            'columns': columns_metadata,
            'llm_instructions': llm_instructions
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/auto_generate', methods=['POST'])
def api_auto_generate():
    """Auto-generate semantics."""
    try:
        data = request.json
        asset_id = data.get('asset_id')
        
        if not asset_id:
            return jsonify({'success': False, 'error': 'asset_id required'}), 400
        
        asset = server._get_asset(asset_id)
        
        # Infer metrics
        metrics = generator.infer_metrics(
            table_name=asset.name,
            columns=[{"name": c.name, "data_type": c.data_type} for c in asset.columns]
        )
        
        # Infer dimensions
        dimensions = generator.infer_dimensions(
            table_name=asset.name,
            columns=[{"name": c.name, "data_type": c.data_type} for c in asset.columns]
        )
        
        return jsonify({
            'success': True,
            'table': asset.name,
            'metrics': metrics[:5],
            'dimensions': dimensions[:5]
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/relationships', methods=['POST'])
def api_relationships():
    """Discover relationships."""
    try:
        data = request.json
        asset_id = data.get('asset_id')
        
        if not asset_id:
            return jsonify({'success': False, 'error': 'asset_id required'}), 400
        
        graph = server.relationship_engine.discover(
            asset_id=asset_id,
            max_depth=1
        )
        
        nodes = [
            {
                'asset_id': n.asset_id,
                'asset_name': n.asset_name,
                'asset_type': n.asset_type,
                'depth': n.depth
            }
            for n in graph.nodes
        ]
        
        edges = [
            {
                'source_id': e.source_id,
                'target_id': e.target_id,
                'relationship_type': e.relationship_type,
                'strength': e.strength,
                'description': e.description
            }
            for e in graph.edges
        ]
        
        return jsonify({
            'success': True,
            'source_asset': asset_id,
            'nodes': nodes,
            'edges': edges
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/query_template', methods=['POST'])
def api_query_template():
    """Get query template."""
    try:
        data = request.json
        asset_id = data.get('asset_id')
        columns = data.get('columns', [])
        
        if not asset_id:
            return jsonify({'success': False, 'error': 'asset_id required'}), 400
        
        template = server.structured_handler.get_query_template(
            asset_id=asset_id,
            columns=columns if columns else None,
            filters=None
        )
        
        return jsonify({
            'success': True,
            'query_type': template['query_type'],
            'query': template['query'],
            'execution_note': 'Execute SQL query via Athena MCP server'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    print("=" * 70)
    print("MCP Semantic Layer Extension - Web Demo")
    print("=" * 70)
    print(f"\nAWS Region: {config.aws_region}")
    print(f"Glue Catalog: {config.glue_catalog_id}")
    print(f"S3 Bucket: {config.s3_bucket}")
    print(f"Trust Threshold: {config.trust_threshold}")
    print("\nStarting web server...")
    print("Open your browser to: http://localhost:5000")
    print("\nPress Ctrl+C to stop")
    print("=" * 70)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
