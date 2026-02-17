#!/usr/bin/env python3
"""Flask-based semantic layer server for CopilotKit integration."""

import os
from flask import Flask, request, jsonify
from flask_cors import CORS

from semantic_layer.models.config import SemanticLayerConfig
from semantic_layer.aws.glue_handler import GlueStructuredHandler
from semantic_layer.aws.s3_handler import S3UnstructuredHandler
from semantic_layer.core.discovery import AssetDiscoveryEngine
from semantic_layer.core.quality import QualityAssessmentFramework
from semantic_layer.core.trust_gate import TrustGateEnforcer

app = Flask(__name__)
CORS(app)

# Initialize components
print("Loading configuration...")
config = SemanticLayerConfig.from_env()

print("Initializing Glue handler...")
structured_handler = GlueStructuredHandler(
    catalog_id=config.glue_catalog_id,
    region=config.aws_region
)

print("Initializing S3 handler...")
unstructured_handler = S3UnstructuredHandler(
    bucket=config.s3_bucket or os.getenv("DATA_BUCKET", "governed-truth-demo-data-125622521991"),
    region=config.aws_region
)

print("Initializing quality framework...")
quality_framework = QualityAssessmentFramework(
    structured_handler=structured_handler,
    unstructured_handler=unstructured_handler,
    trust_threshold=config.trust_threshold
)

print("Initializing trust gate...")
trust_gate = TrustGateEnforcer(
    quality_framework=quality_framework,
    trust_threshold=config.trust_threshold
)

print("Initializing discovery engine...")
discovery_engine = AssetDiscoveryEngine(
    structured_handler=structured_handler,
    unstructured_handler=unstructured_handler,
    quality_framework=quality_framework
)

print("Server initialized successfully!")

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({"status": "healthy", "service": "semantic-layer"})

@app.route('/discover', methods=['POST'])
def discover():
    """Discover assets by business terms."""
    try:
        data = request.json or {}
        search_query = data.get('search_query')
        glossary_terms = data.get('glossary_terms')
        
        print(f"Discovery request: query={search_query}, terms={glossary_terms}")
        
        result = discovery_engine.discover(
            search_query=search_query,
            glossary_terms=glossary_terms,
            min_quality_score=None,
            asset_types=None
        )
        
        return jsonify(result)
    except Exception as e:
        print(f"Error in discover: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e), "assets": [], "total_count": 0}), 500

@app.route('/validate/<asset_id>', methods=['POST'])
def validate(asset_id):
    """Validate asset quality and access."""
    try:
        data = request.json or {}
        operation = data.get('operation', 'read')
        
        print(f"Validation request: asset_id={asset_id}, operation={operation}")
        
        # Get asset
        from semantic_layer.models.asset import SemanticAsset
        structured_asset = structured_handler.get_asset(asset_id)
        asset = SemanticAsset.from_structured(structured_asset)
        
        # Validate
        result = trust_gate.validate(asset, operation)
        
        return jsonify(result)
    except Exception as e:
        print(f"Error in validate: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e), "allowed": False}), 500

@app.route('/assets/<asset_id>', methods=['GET'])
def get_asset(asset_id):
    """Get asset metadata."""
    try:
        print(f"Get asset request: asset_id={asset_id}")
        
        # Get asset
        from semantic_layer.models.asset import SemanticAsset
        structured_asset = structured_handler.get_asset(asset_id)
        asset = SemanticAsset.from_structured(structured_asset)
        
        # Get governance info
        governance = quality_framework.assess_quality(asset)
        
        return jsonify({
            "asset": asset.to_dict(),
            "governance": governance.to_dict()
        })
    except Exception as e:
        print(f"Error in get_asset: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("\n" + "="*60)
    print("Starting Semantic Layer Flask Server")
    print("="*60)
    print(f"AWS Region: {config.aws_region}")
    print(f"Glue Catalog: {config.glue_catalog_id or 'default'}")
    print(f"Trust Threshold: {config.trust_threshold}")
    print("="*60 + "\n")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
