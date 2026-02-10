"""
AWS Governed-Truth MCP Server - Semantic Layer

A semantic layer MCP server that provides business context and governance metadata.

Core Principles:
- Business-First Discovery: Find data by business terms, not table names
- Trust Gate: Validate data quality before allowing access
- Metadata-Rich: Every asset includes business context (descriptions, glossary, quality)
- Query Templates: Provide SQL templates, but delegate execution to AWS data processing MCP

This server does NOT execute queries. It provides governance and metadata.
Query execution is handled by AWS data processing MCP servers (Athena, etc.).
"""

import os
from dataclasses import asdict
from typing import Any

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from orchestrator_semantic import (
    AssetMetadata,
    QueryTemplate,
    SemanticLayerOrchestrator,
    GovernedDataException,
)

# Load environment variables
load_dotenv()

# Initialize MCP server
mcp = FastMCP("aws-semantic-layer")

# Initialize orchestrator (lazy loading)
_orchestrator: SemanticLayerOrchestrator | None = None


def get_orchestrator() -> SemanticLayerOrchestrator:
    """Get or create the orchestrator instance."""
    global _orchestrator
    if _orchestrator is None:
        threshold = float(os.getenv("TRUST_GATE_THRESHOLD", "0.85"))
        _orchestrator = SemanticLayerOrchestrator(trust_threshold=threshold)
    return _orchestrator


def serialize_result(obj: Any) -> dict:
    """Convert dataclass results to JSON-serializable dicts."""
    if hasattr(obj, "__dataclass_fields__"):
        result = {}
        for field_name in obj.__dataclass_fields__:
            value = getattr(obj, field_name)
            result[field_name] = serialize_result(value)
        return result
    elif isinstance(obj, list):
        return [serialize_result(item) for item in obj]
    elif isinstance(obj, dict):
        return {k: serialize_result(v) for k, v in obj.items()}
    return obj


@mcp.tool()
def discover_assets(
    search_query: str = "",
    database: str = "governed_truth_db",
) -> dict[str, Any]:
    """
    Discover data assets by business terms with quality assessments.
    
    This is the PRIMARY DISCOVERY TOOL. Agents should call this FIRST
    to understand what data is available before querying.
    
    Returns assets with:
    - Business metadata (name, description, glossary terms, owner)
    - Quality assessment (score, trust gate status, failed rules)
    - Usage tips and recommendations
    
    Args:
        search_query: Business terms to search for (e.g., "customer", "revenue")
        database: Glue database name (default: "governed_truth_db")
    
    Returns:
        List of assets with complete business metadata and quality assessments.
        Each asset includes:
        - asset_id: Use this with get_query_template() and validate_query_access()
        - name: Business-friendly name
        - description: What this data represents
        - glossary_terms: Business concepts (e.g., ["Customer", "Revenue"])
        - quality_assessment: Quality score and trust gate status
        - columns: Available columns
    
    Example:
        # Discover customer-related data
        result = discover_assets(search_query="customer")
        
        # Returns assets like:
        # - customers_good (quality: 0.95, TRUSTED)
        # - customers_bad (quality: 0.62, UNSAFE)
    """
    orchestrator = get_orchestrator()
    
    try:
        assets: list[AssetMetadata] = orchestrator.discover_assets(
            search_query=search_query,
            database=database,
        )
        
        return {
            "success": True,
            "search_query": search_query,
            "database": database,
            "asset_count": len(assets),
            "assets": [serialize_result(asset) for asset in assets],
            "trust_threshold": orchestrator.trust_threshold,
            "usage_tip": (
                "Use assets with quality_assessment.passed=True for reliable analysis. "
                "Call validate_query_access() before querying to check Trust Gate. "
                "Use get_query_template() to get SQL template for AWS data processing MCP."
            ),
        }
        
    except GovernedDataException as e:
        return e.to_dict()


@mcp.tool()
def get_asset_metadata(asset_id: str) -> dict[str, Any]:
    """
    Get complete business metadata for a specific asset.
    
    Returns full business context including:
    - Business description and glossary terms
    - Data quality assessment
    - Owner information
    - Usage recommendations
    
    Args:
        asset_id: Asset identifier from discover_assets()
    
    Returns:
        Complete asset metadata with quality assessment.
        Use this to understand the business meaning before querying.
    
    Example:
        # Get metadata for a specific asset
        metadata = get_asset_metadata(asset_id="abc123")
        
        # Check quality
        if metadata["quality_assessment"]["passed"]:
            # Safe to query
            template = get_query_template(asset_id="abc123")
    """
    orchestrator = get_orchestrator()
    
    try:
        metadata: AssetMetadata = orchestrator.get_asset_metadata(asset_id)
        
        return {
            "success": True,
            **serialize_result(metadata),
        }
        
    except GovernedDataException as e:
        return e.to_dict()


@mcp.tool()
def validate_query_access(asset_id: str) -> dict[str, Any]:
    """
    Validate if query access should be allowed (Trust Gate check).
    
    This is the TRUST GATE. Call this before executing queries to ensure
    data quality meets the threshold (0.85).
    
    Returns governance decision:
    - allowed: True if quality passes, False if blocked
    - quality_score: Current quality score
    - failed_rules: Details of any quality issues
    - corrective_action: What to do if blocked
    
    Args:
        asset_id: Asset identifier from discover_assets()
    
    Returns:
        Trust Gate decision. If allowed=False, do NOT query the data.
    
    Example:
        # Check if safe to query
        validation = validate_query_access(asset_id="abc123")
        
        if validation["allowed"]:
            # Get query template and execute via AWS data processing MCP
            template = get_query_template(asset_id="abc123")
            # Execute template.suggested_query via Athena MCP
        else:
            # Quality too low, find alternative data
            print(validation["corrective_action"])
    """
    orchestrator = get_orchestrator()
    
    try:
        result = orchestrator.validate_query_access(asset_id)
        
        return {
            "success": True,
            "asset_id": asset_id,
            **result,
        }
        
    except GovernedDataException as e:
        return e.to_dict()


@mcp.tool()
def get_query_template(asset_id: str) -> dict[str, Any]:
    """
    Get SQL query template for an asset.
    
    Returns SQL template that can be executed via AWS data processing MCP server.
    This server does NOT execute queries - it only provides templates.
    
    Returns:
    - suggested_query: Ready-to-use SQL query
    - database: Database name for query execution
    - table: Table name
    - available_columns: All columns with types
    - sample_filters: Example WHERE clauses
    
    Args:
        asset_id: Asset identifier from discover_assets()
    
    Returns:
        SQL query template for execution via AWS data processing MCP.
    
    Example:
        # Get query template
        template = get_query_template(asset_id="abc123")
        
        # Execute via AWS data processing MCP (Athena)
        # athena_mcp.execute_query(
        #     query=template["suggested_query"],
        #     database=template["database"]
        # )
    """
    orchestrator = get_orchestrator()
    
    try:
        template: QueryTemplate = orchestrator.get_query_template(asset_id)
        
        return {
            "success": True,
            **serialize_result(template),
            "execution_note": (
                "This is a template only. Execute via AWS data processing MCP server (Athena). "
                "Always call validate_query_access() first to check Trust Gate."
            ),
        }
        
    except GovernedDataException as e:
        return e.to_dict()


def main():
    """Run the MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()



def main():
    """Run the MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
