"""Validator service - Validates semantic models and flags anti-patterns"""
from typing import List
import uuid
from datetime import datetime

from src.core.models import (
    SemanticModel,
    ValidationReport,
    ValidationIssue,
    ValidationSeverity
)
from src.core.logging import get_logger
from src.validator.checks import (
    CircularRelationshipChecker,
    CardinalityChecker,
    PerformanceChecker,
    GovernanceChecker
)

logger = get_logger(__name__)


class ValidatorService:
    """Service for validating semantic models and flagging anti-patterns"""

    def __init__(self):
        self.circular_rel_checker = CircularRelationshipChecker()
        self.cardinality_checker = CardinalityChecker()
        self.performance_checker = PerformanceChecker()
        self.governance_checker = GovernanceChecker()
        logger.info("Initialized ValidatorService")

    def validate_model(
        self,
        model: SemanticModel,
        strict: bool = False
    ) -> ValidationReport:
        """
        Validate a semantic model and generate a report.
        
        Args:
            model: Semantic model to validate
            strict: If True, enforce stricter validation rules
            
        Returns:
            ValidationReport with issues and recommendations
        """
        logger.info("Starting model validation", model_id=model.id, strict=strict)

        issues: List[ValidationIssue] = []

        # Run all validation checks
        issues.extend(self.circular_rel_checker.check(model))
        issues.extend(self.cardinality_checker.check(model))
        issues.extend(self.performance_checker.check(model))
        issues.extend(self.governance_checker.check(model))

        # Determine overall status
        critical_count = len([i for i in issues if i.severity == ValidationSeverity.CRITICAL])
        high_count = len([i for i in issues if i.severity == ValidationSeverity.HIGH])

        if critical_count > 0:
            overall_status = "Failed"
        elif high_count > 0:
            overall_status = "Warning"
        else:
            overall_status = "Passed"

        # Generate recommendations
        recommendations = self._generate_recommendations(issues)

        # Build validation report
        report = ValidationReport(
            id=str(uuid.uuid4()),
            model_id=model.id or "unknown",
            overall_status=overall_status,
            issues=issues,
            recommendations=recommendations,
            summary={
                "total_issues": len(issues),
                "critical": critical_count,
                "high": high_count,
                "medium": len([i for i in issues if i.severity == ValidationSeverity.MEDIUM]),
                "low": len([i for i in issues if i.severity == ValidationSeverity.LOW]),
                "strict_mode": strict
            },
            created_at=datetime.now()
        )

        logger.info(
            "Validation complete",
            model_id=model.id,
            overall_status=overall_status,
            issue_count=len(issues),
            critical_issues=critical_count
        )

        return report

    def _generate_recommendations(self, issues: List[ValidationIssue]) -> List[str]:
        """Generate recommendations based on validation issues"""
        recommendations = []

        # Group issues by category
        issue_categories = {}
        for issue in issues:
            if issue.category not in issue_categories:
                issue_categories[issue.category] = []
            issue_categories[issue.category].append(issue)

        # Generate category-level recommendations
        if "circular_relationship" in issue_categories:
            recommendations.append(
                "Review circular relationships and consider denormalizing or breaking the cycle"
            )

        if "high_cardinality" in issue_categories:
            recommendations.append(
                "Review high-cardinality join keys and consider using surrogate keys or aggregations"
            )

        if "wide_table" in issue_categories:
            recommendations.append(
                "Consider splitting wide tables or removing unused columns to improve performance"
            )

        if "pii_exposure" in issue_categories:
            recommendations.append(
                "Apply data masking or row-level security to protect PII columns"
            )

        if "missing_description" in issue_categories:
            recommendations.append(
                "Add descriptions to tables and measures for better documentation"
            )

        return recommendations
