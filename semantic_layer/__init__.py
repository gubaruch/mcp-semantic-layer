"""
MCP Semantic Layer Extension - Reference Implementation

A formal MCP protocol extension that standardizes semantic layer capabilities
for AI agents, supporting structured data, unstructured data, and their
relationships with built-in governance.
"""

__version__ = "0.1.0"

from semantic_layer.models.asset import SemanticAsset, StructuredAsset, UnstructuredAsset
from semantic_layer.models.governance import GovernanceMetadata, QualityRuleResult
from semantic_layer.models.relationship import AssetRelationship, RelationshipGraph
from semantic_layer.core.discovery import AssetDiscoveryEngine
from semantic_layer.core.quality import QualityAssessmentFramework
from semantic_layer.core.trust_gate import TrustGateEnforcer
from semantic_layer.core.relationships import RelationshipDiscoveryEngine
from semantic_layer.core.search import UnifiedSearchCoordinator

__all__ = [
    "SemanticAsset",
    "StructuredAsset",
    "UnstructuredAsset",
    "GovernanceMetadata",
    "QualityRuleResult",
    "AssetRelationship",
    "RelationshipGraph",
    "AssetDiscoveryEngine",
    "QualityAssessmentFramework",
    "TrustGateEnforcer",
    "RelationshipDiscoveryEngine",
    "UnifiedSearchCoordinator",
]
