"""Quality assessment framework."""

from datetime import datetime
from semantic_layer.backend.interfaces import IStructuredDataHandler, IUnstructuredDataHandler
from semantic_layer.models.asset import SemanticAsset
from semantic_layer.models.governance import GovernanceMetadata


class QualityAssessmentFramework:
    """Evaluates data quality and calculates quality scores."""
    
    def __init__(
        self,
        structured_handler: IStructuredDataHandler,
        unstructured_handler: IUnstructuredDataHandler,
        trust_threshold: float = 0.85
    ):
        self.structured_handler = structured_handler
        self.unstructured_handler = unstructured_handler
        self.trust_threshold = trust_threshold
    
    def assess_quality(self, asset: SemanticAsset) -> GovernanceMetadata:
        """Assess quality for any asset type."""
        if asset.data_format == "structured":
            return self._assess_structured_quality(asset)
        elif asset.data_format == "unstructured":
            return self._assess_unstructured_quality(asset)
        else:
            raise ValueError(f"Unsupported data format: {asset.data_format}")
    
    def _assess_structured_quality(self, asset: SemanticAsset) -> GovernanceMetadata:
        """Assess quality for structured data using Glue DQ rules."""
        rule_results = self.structured_handler.evaluate_quality_rules(asset.id)
        
        # Calculate overall score (simple average)
        total_score = sum(r.score for r in rule_results)
        quality_score = total_score / len(rule_results) if rule_results else 0.0
        
        # Identify failed rules
        failed_rules = [r for r in rule_results if not r.passed]
        
        return GovernanceMetadata(
            quality_score=quality_score,
            quality_threshold=self.trust_threshold,
            trust_gate_passed=quality_score >= self.trust_threshold,
            access_level="GRANTED",
            rules_evaluated=len(rule_results),
            rules_passed=len(rule_results) - len(failed_rules),
            failed_rules=failed_rules,
            last_quality_check=datetime.now().isoformat()
        )
    
    def _assess_unstructured_quality(self, asset: SemanticAsset) -> GovernanceMetadata:
        """Assess quality for unstructured data (basic validation)."""
        rule_results = self.unstructured_handler.evaluate_quality(asset.id)
        
        # Calculate overall score (simple average)
        total_score = sum(r.score for r in rule_results)
        quality_score = total_score / len(rule_results) if rule_results else 0.0
        
        failed_rules = [r for r in rule_results if not r.passed]
        
        # Calculate quality dimensions
        quality_dimensions = {}
        if len(rule_results) >= 4:
            quality_dimensions = {
                "content_completeness": rule_results[0].score,
                "format_validity": rule_results[2].score if len(rule_results) > 2 else 0.0,
                "size_validity": rule_results[1].score if len(rule_results) > 1 else 0.0,
                "metadata_presence": rule_results[3].score if len(rule_results) > 3 else 0.0
            }
        
        return GovernanceMetadata(
            quality_score=quality_score,
            quality_threshold=self.trust_threshold,
            trust_gate_passed=quality_score >= self.trust_threshold,
            access_level="GRANTED",
            rules_evaluated=len(rule_results),
            rules_passed=len(rule_results) - len(failed_rules),
            failed_rules=failed_rules,
            last_quality_check=datetime.now().isoformat(),
            quality_dimensions=quality_dimensions if quality_dimensions else None
        )
