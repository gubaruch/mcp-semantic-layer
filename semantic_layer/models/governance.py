"""Governance and quality data models."""

from dataclasses import dataclass, field
from typing import List, Dict, Optional


@dataclass
class QualityRuleResult:
    """Result of a quality rule evaluation."""
    rule_name: str
    rule_type: str  # completeness, uniqueness, validity, consistency
    passed: bool
    score: float  # 0.0 to 1.0
    severity: str  # ERROR, WARNING, INFO
    message: str
    affected_records: Optional[int] = None
    affected_percentage: Optional[float] = None


@dataclass
class GovernanceMetadata:
    """Governance metadata for an asset."""
    quality_score: float
    quality_threshold: float
    trust_gate_passed: bool
    access_level: str  # GRANTED, DENIED, PENDING
    rules_evaluated: int
    rules_passed: int
    failed_rules: List[QualityRuleResult]
    last_quality_check: str
    quality_dimensions: Optional[Dict[str, float]] = None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "quality_score": self.quality_score,
            "quality_threshold": self.quality_threshold,
            "trust_gate_passed": self.trust_gate_passed,
            "access_level": self.access_level,
            "rules_evaluated": self.rules_evaluated,
            "rules_passed": self.rules_passed,
            "failed_rules": [
                {
                    "rule_name": r.rule_name,
                    "rule_type": r.rule_type,
                    "passed": r.passed,
                    "score": r.score,
                    "severity": r.severity,
                    "message": r.message,
                    "affected_records": r.affected_records,
                    "affected_percentage": r.affected_percentage
                }
                for r in self.failed_rules
            ],
            "last_quality_check": self.last_quality_check,
            "quality_dimensions": self.quality_dimensions
        }
