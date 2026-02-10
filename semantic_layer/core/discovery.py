"""Asset discovery engine."""

from typing import Dict, List, Optional
from semantic_layer.backend.interfaces import IStructuredDataHandler, IUnstructuredDataHandler
from semantic_layer.core.quality import QualityAssessmentFramework
from semantic_layer.models.asset import SemanticAsset


class AssetDiscoveryEngine:
    """Orchestrates asset discovery across structured and unstructured data."""
    
    def __init__(
        self,
        structured_handler: IStructuredDataHandler,
        unstructured_handler: IUnstructuredDataHandler,
        quality_framework: QualityAssessmentFramework
    ):
        self.structured_handler = structured_handler
        self.unstructured_handler = unstructured_handler
        self.quality_framework = quality_framework
    
    def discover(
        self,
        search_query: Optional[str] = None,
        glossary_terms: Optional[List[str]] = None,
        min_quality_score: Optional[float] = None,
        asset_types: Optional[List[str]] = None,
        data_formats: Optional[List[str]] = None
    ) -> Dict:
        """Discover assets across all data types."""
        assets = []
        
        # Search structured data
        if not data_formats or "structured" in data_formats:
            structured_assets = self.structured_handler.search_assets(
                search_query=search_query,
                glossary_terms=glossary_terms,
                asset_types=asset_types
            )
            assets.extend([SemanticAsset.from_structured(a) for a in structured_assets])
        
        # Search unstructured data
        if not data_formats or "unstructured" in data_formats:
            unstructured_assets = self.unstructured_handler.search_assets(
                search_query=search_query,
                asset_types=asset_types
            )
            assets.extend([SemanticAsset.from_unstructured(a) for a in unstructured_assets])
        
        # Assess quality for all assets
        for asset in assets:
            try:
                quality = self.quality_framework.assess_quality(asset)
                asset.governance_metadata = quality
            except Exception as e:
                print(f"Error assessing quality for {asset.id}: {e}")
        
        # Filter by quality score
        if min_quality_score:
            assets = [a for a in assets if a.governance_metadata and 
                     a.governance_metadata.quality_score >= min_quality_score]
        
        return {
            "assets": [a.to_dict() for a in assets],
            "total_count": len(assets),
            "_meta": {
                "semantic": {
                    "search_context": {
                        "query": search_query,
                        "matched_terms": self._extract_terms(search_query) if search_query else [],
                        "suggestions": []
                    }
                }
            }
        }
    
    def _extract_terms(self, query: str) -> List[str]:
        """Extract business terms from search query."""
        # Simple word splitting for v0.1.0
        return query.lower().split()
