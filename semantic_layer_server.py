"""MCP Semantic Layer Server - Reference Implementation."""

import os
from typing import Optional, List, Dict
from mcp.server.fastmcp import FastMCP

from semantic_layer.models.config import SemanticLayerConfig
from semantic_layer.models.asset import SemanticAsset
from semantic_layer.aws.glue_handler import GlueStructuredHandler
from semantic_layer.aws.datazone_handler import DataZoneEnhancedGlueHandler
from semantic_layer.aws.s3_handler import S3UnstructuredHandler
from semantic_layer.aws.relationship_handler import AWSRelationshipHandler
from semantic_layer.core.discovery import AssetDiscoveryEngine
from semantic_layer.core.quality import QualityAssessmentFramework
from semantic_layer.core.trust_gate import TrustGateEnforcer
from semantic_layer.core.relationships import RelationshipDiscoveryEngine
from semantic_layer.core.search import UnifiedSearchCoordinator


class SemanticLayerServer:
    """MCP server with semantic layer extension."""
    
    def __init__(self, config: SemanticLayerConfig):
        self.config = config
        self.mcp = FastMCP("semantic-layer")
        
        # Initialize backend handlers
        # Use DataZone-enhanced handler if domain ID provided, otherwise fallback to Glue
        if config.datazone_domain_id:
            self.structured_handler = DataZoneEnhancedGlueHandler(
                catalog_id=config.glue_catalog_id,
                region=config.aws_region,
                datazone_domain_id=config.datazone_domain_id
            )
        else:
            self.structured_handler = GlueStructuredHandler(
                catalog_id=config.glue_catalog_id,
                region=config.aws_region
            )
        
        self.unstructured_handler = S3UnstructuredHandler(
            bucket=config.s3_bucket or "semantic-layer-docs",
            region=config.aws_region
        )
        
        self.relationship_handler = AWSRelationshipHandler(
            structured_handler=self.structured_handler,
            unstructured_handler=self.unstructured_handler
        )
        
        # Initialize core components
        self.quality_framework = QualityAssessmentFramework(
            structured_handler=self.structured_handler,
            unstructured_handler=self.unstructured_handler,
            trust_threshold=config.trust_threshold
        )
        
        self.trust_gate = TrustGateEnforcer(
            quality_framework=self.quality_framework,
            trust_threshold=config.trust_threshold
        )
        
        self.discovery_engine = AssetDiscoveryEngine(
            structured_handler=self.structured_handler,
            unstructured_handler=self.unstructured_handler,
            quality_framework=self.quality_framework
        )
        
        self.relationship_engine = RelationshipDiscoveryEngine(
            relationship_handler=self.relationship_handler
        )
        
        self.search_coordinator = UnifiedSearchCoordinator(
            discovery_engine=self.discovery_engine,
            relationship_engine=self.relationship_engine
        )
        
        # Declare capability and register tools
        self._declare_capability()
        self._register_tools()
    
    def _declare_capability(self):
        """Declare semantic capability in MCP server."""
        self.mcp.add_capability("semantic", {
            "version": "0.1.0",
            "features": {
                "discovery": True,
                "trust_gate": True,
                "quality_metadata": True,
                "glossary": True,
                "relationships": True,
                "unified_search": True,
                "unstructured_data": True
            },
            "trust_threshold": self.config.trust_threshold,
            "supported_data_formats": ["structured", "unstructured"],
            "supported_asset_types": ["table", "view", "document"],
            "relationship_types": [
                "foreign_key", "references", "derived_from",
                "contains", "related_to"
            ],
            "search_capabilities": {
                "vector_search": self.config.enable_vector_search,
                "full_text_search": True,
                "hybrid_search": True,
                "graph_traversal": True
            }
        })
    
    def _register_tools(self):
        """Register semantic layer tools."""
        
        @self.mcp.tool()
        def semantic_discover(
            search_query: Optional[str] = None,
            glossary_terms: Optional[List[str]] = None,
            min_quality_score: Optional[float] = None,
            asset_types: Optional[List[str]] = None
        ):
            """Discover assets by business terms."""
            return self.discovery_engine.discover(
                search_query=search_query,
                glossary_terms=glossary_terms,
                min_quality_score=min_quality_score,
                asset_types=asset_types
            )
        
        @self.mcp.tool()
        def semantic_validate(asset_id: str, operation: str = "read"):
            """Validate access and quality before querying."""
            asset = self._get_asset(asset_id)
            return self.trust_gate.validate(asset, operation)
        
        @self.mcp.tool()
        def semantic_get_metadata(
            asset_id: str,
            include_lineage: bool = False,
            include_quality_history: bool = False
        ):
            """Get complete business metadata for an asset."""
            asset = self._get_asset(asset_id)
            governance = self.quality_framework.assess_quality(asset)
            
            result = {
                "asset": asset.to_dict(),
                "governance": governance.to_dict()
            }
            
            if include_lineage:
                result["lineage"] = None  # Not implemented in v0.1.0
            
            if include_quality_history:
                result["quality_history"] = []  # Not implemented in v0.1.0
            
            return result
        
        @self.mcp.tool()
        def semantic_query_template(
            asset_id: str,
            columns: Optional[List[str]] = None,
            filters: Optional[List[Dict]] = None,
            include_related: bool = False,
            relationship_depth: int = 1
        ):
            """Get query template with business context."""
            asset = self._get_asset(asset_id)
            
            # Validate (implicit trust gate check)
            validation = self.trust_gate.validate(asset, "read")
            if not validation["allowed"]:
                raise Exception(f"Trust gate failed: {validation['corrective_action']}")
            
            # Get query template
            if asset.data_format == "structured":
                template = self.structured_handler.get_query_template(
                    asset_id=asset_id,
                    columns=columns,
                    filters=filters
                )
            else:
                # For unstructured, return retrieval template
                template = {
                    "query_type": "retrieval",
                    "storage_location": asset.storage_location,
                    "mime_type": asset.content_metadata.mime_type if asset.content_metadata else None
                }
            
            # Include related assets if requested
            joined_assets = []
            if include_related:
                try:
                    relationships = self.relationship_engine.find_related_assets(
                        asset_id=asset_id,
                        relationship_type="foreign_key",
                        max_results=5
                    )
                    
                    for rel in relationships:
                        joined_assets.append({
                            "asset_id": rel.target_asset_id,
                            "asset_name": rel.target_asset_name,
                            "relationship_type": rel.relationship_type,
                            "join_condition": self._build_join_condition(rel),
                            "semantic_similarity": rel.relationship_strength
                        })
                except Exception as e:
                    print(f"Error finding related assets: {e}")
            
            return {
                "template": {
                    **template,
                    "joined_assets": joined_assets
                },
                "asset": asset.to_dict(),
                "governance": validation["governance"],
                "execution_note": self._get_execution_note(asset)
            }
        
        @self.mcp.tool()
        def semantic_discover_relationships(
            asset_id: str,
            relationship_types: Optional[List[str]] = None,
            max_depth: int = 1,
            min_strength: float = 0.7
        ):
            """Discover relationships between assets."""
            asset = self._get_asset(asset_id)
            
            graph = self.relationship_engine.discover(
                asset_id=asset_id,
                relationship_types=relationship_types,
                max_depth=max_depth,
                min_strength=min_strength
            )
            
            return {
                "source_asset": asset.to_dict(),
                "relationships": {
                    "nodes": [
                        {
                            "asset_id": n.asset_id,
                            "asset_name": n.asset_name,
                            "asset_type": n.asset_type,
                            "data_format": n.data_format,
                            "depth": n.depth
                        }
                        for n in graph.nodes
                    ],
                    "edges": [
                        {
                            "source_id": e.source_id,
                            "target_id": e.target_id,
                            "relationship_type": e.relationship_type,
                            "strength": e.strength,
                            "description": e.description
                        }
                        for e in graph.edges
                    ]
                },
                "_meta": {
                    "semantic": {
                        "graph_metadata": {
                            "total_nodes": len(graph.nodes),
                            "total_edges": len(graph.edges),
                            "max_depth_reached": max(n.depth for n in graph.nodes) if graph.nodes else 0
                        }
                    }
                }
            }
        
        @self.mcp.tool()
        def semantic_search_unified(
            query: str,
            search_types: Optional[List[str]] = None,
            asset_types: Optional[List[str]] = None,
            glossary_terms: Optional[List[str]] = None,
            min_quality_score: Optional[float] = None,
            max_results: int = 50,
            include_relationships: bool = False
        ):
            """Unified search across structured and unstructured data."""
            return self.search_coordinator.search(
                query=query,
                search_types=search_types,
                asset_types=asset_types,
                glossary_terms=glossary_terms,
                min_quality_score=min_quality_score,
                max_results=max_results,
                include_relationships=include_relationships
            )
        
        @self.mcp.tool()
        def semantic_generate_metadata(
            asset_id: str,
            use_data_profile: bool = True,
            generate_llm_instructions: bool = True
        ):
            """
            Generate metadata automatically using AI.
            
            Inspired by Google Dataplex's AI-generated metadata.
            Uses Amazon Bedrock to analyze data and generate:
            - Column descriptions
            - Glossary term suggestions
            - LLM instructions for AI agents
            - Verified query examples
            """
            from semantic_layer.core.metadata_generator import AIMetadataGenerator
            
            asset = self._get_asset(asset_id)
            generator = AIMetadataGenerator(region=self.config.aws_region)
            
            result = {
                "asset_id": asset_id,
                "asset_name": asset.name,
                "generated_metadata": {}
            }
            
            # Generate column descriptions for structured assets
            if asset.data_format == "structured":
                column_metadata = []
                for col in asset.columns:
                    description = generator.generate_column_description(
                        column_name=col.name,
                        data_type=col.data_type,
                        data_profile=None,  # TODO: Get from Glue Data Quality
                        table_context=asset.description
                    )
                    
                    glossary_terms = generator.suggest_glossary_terms(
                        column_name=col.name,
                        data_type=col.data_type,
                        existing_glossary=asset.glossary_terms
                    )
                    
                    column_metadata.append({
                        "column_name": col.name,
                        "generated_description": description,
                        "suggested_glossary_terms": glossary_terms
                    })
                
                result["generated_metadata"]["columns"] = column_metadata
            
            # Generate LLM instructions
            if generate_llm_instructions:
                llm_instructions = generator.generate_llm_instructions(
                    asset_name=asset.name,
                    asset_type=asset.asset_type,
                    columns=[{"name": c.name, "type": c.data_type} for c in asset.columns] if asset.data_format == "structured" else [],
                    business_context=asset.description
                )
                
                verified_queries = generator.generate_verified_queries(
                    asset_name=asset.name,
                    columns=[{"name": c.name} for c in asset.columns] if asset.data_format == "structured" else []
                )
                
                result["generated_metadata"]["llm_instructions"] = llm_instructions
                result["generated_metadata"]["verified_queries"] = verified_queries
            
            result["_meta"] = {
                "semantic": {
                    "generation_method": "ai_powered",
                    "model": "amazon_bedrock",
                    "timestamp": "2026-02-12T00:00:00Z"
                }
            }
            
            return result
        
        @self.mcp.tool()
        def semantic_auto_generate(
            database: str,
            include_metrics: bool = True,
            include_dimensions: bool = True
        ):
            """
            Automatically generate semantic definitions for a database.
            
            Inspired by Databricks' AI-assisted authoring.
            Analyzes tables and infers:
            - Metrics from numeric columns
            - Dimensions from categorical columns
            - Relationships from foreign keys
            - Glossary terms from patterns
            """
            from semantic_layer.core.metadata_generator import AIMetadataGenerator
            
            generator = AIMetadataGenerator(region=self.config.aws_region)
            
            # Get all tables in database
            assets = self.structured_handler.search_assets(
                search_query=None,
                glossary_terms=None,
                asset_types=["table"],
                max_results=100
            )
            
            # Filter by database
            db_assets = [a for a in assets if a.database == database]
            
            result = {
                "database": database,
                "tables_analyzed": len(db_assets),
                "generated_semantics": []
            }
            
            for asset in db_assets:
                table_semantics = {
                    "table_id": asset.id,
                    "table_name": asset.name
                }
                
                # Infer metrics
                if include_metrics:
                    metrics = generator.infer_metrics(
                        table_name=asset.name,
                        columns=[{"name": c.name, "data_type": c.data_type} for c in asset.columns]
                    )
                    table_semantics["suggested_metrics"] = metrics
                
                # Infer dimensions
                if include_dimensions:
                    dimensions = generator.infer_dimensions(
                        table_name=asset.name,
                        columns=[{"name": c.name, "data_type": c.data_type} for c in asset.columns]
                    )
                    table_semantics["suggested_dimensions"] = dimensions
                
                result["generated_semantics"].append(table_semantics)
            
            result["_meta"] = {
                "semantic": {
                    "generation_method": "ai_powered",
                    "model": "amazon_bedrock",
                    "timestamp": "2026-02-12T00:00:00Z"
                }
            }
            
            return result
    
    def _get_asset(self, asset_id: str) -> SemanticAsset:
        """Get asset from backend handlers."""
        # Try structured first
        try:
            structured_asset = self.structured_handler.get_asset(asset_id)
            return SemanticAsset.from_structured(structured_asset)
        except:
            pass
        
        # Try unstructured
        try:
            unstructured_asset = self.unstructured_handler.get_asset(asset_id)
            return SemanticAsset.from_unstructured(unstructured_asset)
        except:
            pass
        
        raise ValueError(f"Asset not found: {asset_id}")
    
    def _build_join_condition(self, relationship) -> Optional[str]:
        """Build SQL join condition from relationship."""
        if relationship.relationship_type == "foreign_key" and relationship.source_columns:
            return f"{relationship.source_columns[0]} = {relationship.target_columns[0]}"
        return None
    
    def _get_execution_note(self, asset: SemanticAsset) -> str:
        """Get execution note for asset."""
        if asset.data_format == "structured":
            return "Execute SQL query via Athena MCP server"
        else:
            return "Retrieve document via S3 MCP server or Bedrock for processing"
    
    def run(self):
        """Start MCP server."""
        self.mcp.run()


def main():
    """Main entry point."""
    # Load configuration from environment
    config = SemanticLayerConfig.from_env()
    
    # Create and run server
    server = SemanticLayerServer(config)
    server.run()


if __name__ == "__main__":
    main()
