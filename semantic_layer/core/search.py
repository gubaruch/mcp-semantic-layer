"""Unified search coordinator."""

from typing import Dict, List, Optional
from semantic_layer.core.discovery import AssetDiscoveryEngine
from semantic_layer.core.relationships import RelationshipDiscoveryEngine


class UnifiedSearchCoordinator:
    """Coordinates unified search across all data types."""
    
    def __init__(
        self,
        discovery_engine: AssetDiscoveryEngine,
        relationship_engine: RelationshipDiscoveryEngine
    ):
        self.discovery_engine = discovery_engine
        self.relationship_engine = relationship_engine
    
    def search(
        self,
        query: str,
        search_types: Optional[List[str]] = None,
        asset_types: Optional[List[str]] = None,
        glossary_terms: Optional[List[str]] = None,
        min_quality_score: Optional[float] = None,
        max_results: int = 50,
        include_relationships: bool = False
    ) -> Dict:
        """Unified search across structured and unstructured data."""
        # Determine search strategy
        strategy = self._determine_strategy(query, search_types)
        
        # Extract entities from query
        entities = self._extract_entities(query)
        
        # Discover assets
        discovery_result = self.discovery_engine.discover(
            search_query=query,
            glossary_terms=glossary_terms,
            min_quality_score=min_quality_score,
            asset_types=asset_types,
            data_formats=search_types
        )
        
        # Calculate relevance scores
        results = []
        for asset in discovery_result["assets"]:
            relevance = self._calculate_relevance(asset, query, entities)
            match_type = self._determine_match_type(asset, query, entities)
            
            result = {
                "asset": asset,
                "relevance_score": relevance,
                "match_type": match_type,
                "matched_content": self._extract_matched_content(asset, query),
                "highlighted_terms": self._highlight_terms(asset, query)
            }
            
            # Include relationships if requested
            if include_relationships:
                try:
                    relationships = self.relationship_engine.find_related_assets(
                        asset["id"],
                        relationship_type="related_to",
                        max_results=3
                    )
                    result["related_assets"] = [
                        {
                            "asset_id": r.target_asset_id,
                            "asset_name": r.target_asset_name,
                            "relationship_type": r.relationship_type,
                            "relevance_to_query": r.relationship_strength
                        }
                        for r in relationships
                    ]
                except:
                    result["related_assets"] = []
            
            results.append(result)
        
        # Sort by relevance
        results.sort(key=lambda x: x["relevance_score"], reverse=True)
        results = results[:max_results]
        
        return {
            "results": results,
            "total_count": len(results),
            "_meta": {
                "semantic": {
                    "search_strategy": strategy,
                    "query_understanding": {
                        "detected_entities": entities,
                        "detected_intent": self._detect_intent(query),
                        "suggested_refinements": self._suggest_refinements(query, results)
                    }
                }
            }
        }
    
    def _determine_strategy(self, query: str, search_types: Optional[List[str]]) -> str:
        """Determine search strategy."""
        if not search_types or len(search_types) > 1:
            return "hybrid"
        elif "structured" in search_types:
            return "structured_only"
        else:
            return "unstructured_only"
    
    def _extract_entities(self, query: str) -> List[str]:
        """Extract entities from query."""
        return query.lower().split()
    
    def _calculate_relevance(self, asset: Dict, query: str, entities: List[str]) -> float:
        """Calculate relevance score."""
        score = 0.0
        
        # Name match
        if any(e in asset["name"].lower() for e in entities):
            score += 0.4
        
        # Description match
        if any(e in asset.get("description", "").lower() for e in entities):
            score += 0.3
        
        # Glossary term match
        glossary_terms = [t.lower() for t in asset.get("glossary_terms", [])]
        if any(e in glossary_terms for e in entities):
            score += 0.3
        
        return min(score, 1.0)
    
    def _determine_match_type(self, asset: Dict, query: str, entities: List[str]) -> str:
        """Determine match type."""
        if asset["name"].lower() == query.lower():
            return "exact"
        elif any(e in asset["name"].lower() for e in entities):
            return "keyword"
        else:
            return "semantic"
    
    def _extract_matched_content(self, asset: Dict, query: str) -> Optional[str]:
        """Extract matched content snippet."""
        if asset.get("data_format") == "structured":
            return asset.get("description", "")[:200]
        
        content_metadata = asset.get("content_metadata", {})
        return content_metadata.get("summary", "")[:200]
    
    def _highlight_terms(self, asset: Dict, query: str) -> List[str]:
        """Extract highlighted terms."""
        entities = self._extract_entities(query)
        highlighted = []
        
        for entity in entities:
            if entity in asset["name"].lower():
                highlighted.append(entity)
            elif entity in asset.get("description", "").lower():
                highlighted.append(entity)
        
        return highlighted
    
    def _detect_intent(self, query: str) -> str:
        """Detect user intent."""
        query_lower = query.lower()
        
        if any(word in query_lower for word in ["find", "search", "show", "list"]):
            return "find_data"
        elif any(word in query_lower for word in ["related", "connected", "linked"]):
            return "find_relationships"
        elif any(word in query_lower for word in ["quality", "trust", "reliable"]):
            return "assess_quality"
        else:
            return "general_search"
    
    def _suggest_refinements(self, query: str, results: List[Dict]) -> List[str]:
        """Suggest query refinements."""
        suggestions = []
        
        if len(results) < 3:
            suggestions.append("Try broader search terms")
        
        if len(results) > 20:
            suggestions.append("Filter by asset type or quality score")
        
        # Suggest glossary terms
        glossary_terms = set()
        for result in results[:5]:
            glossary_terms.update(result["asset"].get("glossary_terms", []))
        
        if glossary_terms:
            suggestions.append(f"Try glossary terms: {', '.join(list(glossary_terms)[:3])}")
        
        return suggestions
