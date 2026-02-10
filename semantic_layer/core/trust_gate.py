"""Trust gate enforcer."""

from typing import Dict, Optional
from semantic_layer.core.quality import QualityAssessmentFramework
from semantic_layer.models.asset import SemanticAsset
from semantic_layer.models.governance import GovernanceMetadata


class TrustGateEnforcer:
    """Enforces trust gate policies."""
    
    def __init__(
        self,
        quality_framework: QualityAssessmentFramework,
        trust_threshold: float = 0.85
    ):
        self.quality_framework = quality_framework
        self.trust_threshold = trust_threshold
    
    def validate(
        self,
        asset: SemanticAsset,
        operation: str = "read"
    ) -> Dict:
        """
        Validate if operation is allowed on asset.
        
        Returns:
            {
                "allowed": bool,
                "governance": GovernanceMetadata,
                "corrective_action": Optional[str]
            }
        """
        # Assess quality
        governance = self.quality_framework.assess_quality(asset)
        
        # Check threshold
        allowed = governance.quality_score >= self.trust_threshold
        
        # Generate corrective action if blocked
        corrective_action = None
        if not allowed:
            corrective_action = self._generate_corrective_action(asset, governance)
        
        return {
            "allowed": allowed,
            "governance": governance.to_dict(),
            "corrective_action": corrective_action
        }
    
    def _generate_corrective_action(
        self,
        asset: SemanticAsset,
        governance: GovernanceMetadata
    ) -> str:
        """Generate corrective action message."""
        failed_rules_summary = ", ".join([r.rule_name for r in governance.failed_rules[:3]])
        
        return (
            f"Data quality score ({governance.quality_score:.2f}) is below threshold "
            f"({self.trust_threshold:.2f}). Failed rules: {failed_rules_summary}. "
            f"Contact data owner '{asset.owner}' to remediate quality issues."
        )
