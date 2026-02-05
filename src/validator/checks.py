"""Validation checks for semantic models and anti-pattern detection"""
from typing import List, Set, Dict, Any
import uuid
from collections import deque

from src.core.models import (
    SemanticModel,
    ValidationIssue,
    ValidationSeverity,
    Relationship,
    ModelTable,
    DataClassification
)
from src.core.logging import get_logger

logger = get_logger(__name__)


class CircularRelationshipChecker:
    """Detects circular relationships in the model graph"""

    def check(self, model: SemanticModel) -> List[ValidationIssue]:
        """Check for circular relationships"""
        issues = []

        # Build adjacency list from relationships
        graph = {}
        for rel in model.relationships:
            if rel.is_active:
                if rel.from_table not in graph:
                    graph[rel.from_table] = []
                graph[rel.from_table].append(rel.to_table)

        # Detect cycles using DFS
        visited = set()
        rec_stack = set()

        def has_cycle(node: str, path: List[str]) -> bool:
            visited.add(node)
            rec_stack.add(node)
            path.append(node)

            for neighbor in graph.get(node, []):
                if neighbor not in visited:
                    if has_cycle(neighbor, path):
                        return True
                elif neighbor in rec_stack:
                    # Cycle detected
                    cycle_start = path.index(neighbor)
                    cycle = path[cycle_start:] + [neighbor]
                    issues.append(ValidationIssue(
                        id=str(uuid.uuid4()),
                        severity=ValidationSeverity.CRITICAL,
                        category="circular_relationship",
                        title="Circular relationship detected",
                        description=f"Circular relationship path: {' → '.join(cycle)}",
                        affected_object=" → ".join(cycle),
                        remediation="Break the cycle by removing or deactivating one relationship, or denormalize the data"
                    ))
                    return True

            path.pop()
            rec_stack.remove(node)
            return False

        # Check all tables
        for table in graph.keys():
            if table not in visited:
                has_cycle(table, [])

        if issues:
            logger.warning(f"Circular relationships detected: {len(issues)}")

        return issues


class CardinalityChecker:
    """Validates cardinality and join keys"""

    def __init__(self):
        self.high_cardinality_threshold = 1_000_000

    def check(self, model: SemanticModel) -> List[ValidationIssue]:
        """Check cardinality and join key validity"""
        issues = []

        # Check each relationship
        for rel in model.relationships:
            # Check if join columns exist in both tables
            from_table = self._find_table(model, rel.from_table)
            to_table = self._find_table(model, rel.to_table)

            if not from_table or not to_table:
                issues.append(ValidationIssue(
                    id=str(uuid.uuid4()),
                    severity=ValidationSeverity.CRITICAL,
                    category="missing_table",
                    title="Relationship references missing table",
                    description=f"Relationship {rel.from_table}.{rel.from_column} → {rel.to_table}.{rel.to_column} references table that doesn't exist",
                    affected_object=f"{rel.from_table} → {rel.to_table}",
                    remediation="Verify table names or remove the relationship"
                ))
                continue

            # Check if columns exist
            from_col = self._find_column(from_table, rel.from_column)
            to_col = self._find_column(to_table, rel.to_column)

            if not from_col:
                issues.append(ValidationIssue(
                    id=str(uuid.uuid4()),
                    severity=ValidationSeverity.HIGH,
                    category="missing_column",
                    title="Join column missing in source table",
                    description=f"Column {rel.from_column} not found in table {rel.from_table}",
                    affected_object=f"{rel.from_table}.{rel.from_column}",
                    remediation="Verify column name or update the relationship"
                ))

            if not to_col:
                issues.append(ValidationIssue(
                    id=str(uuid.uuid4()),
                    severity=ValidationSeverity.HIGH,
                    category="missing_column",
                    title="Join column missing in target table",
                    description=f"Column {rel.to_column} not found in table {rel.to_table}",
                    affected_object=f"{rel.to_table}.{rel.to_column}",
                    remediation="Verify column name or update the relationship"
                ))

            # Check for high cardinality (based on distinct_count if available)
            if from_col and from_col.distinct_count and from_col.distinct_count > self.high_cardinality_threshold:
                issues.append(ValidationIssue(
                    id=str(uuid.uuid4()),
                    severity=ValidationSeverity.MEDIUM,
                    category="high_cardinality",
                    title="High-cardinality join key detected",
                    description=f"Join column {rel.from_table}.{rel.from_column} has very high cardinality ({from_col.distinct_count:,} distinct values)",
                    affected_object=f"{rel.from_table}.{rel.from_column}",
                    remediation="Consider using surrogate keys or aggregating the data"
                ))

        return issues

    def _find_table(self, model: SemanticModel, table_name: str) -> ModelTable | None:
        """Find a table by name"""
        for table in model.tables:
            if table.name == table_name:
                return table
        return None

    def _find_column(self, table: ModelTable, column_name: str):
        """Find a column by name"""
        for col in table.columns:
            if col.name == column_name:
                return col
        return None


class PerformanceChecker:
    """Checks for performance anti-patterns"""

    def __init__(self):
        self.wide_table_threshold = 200
        self.calculated_column_warning = True

    def check(self, model: SemanticModel) -> List[ValidationIssue]:
        """Check for performance issues"""
        issues = []

        for table in model.tables:
            # Check for wide tables
            if len(table.columns) > self.wide_table_threshold:
                issues.append(ValidationIssue(
                    id=str(uuid.uuid4()),
                    severity=ValidationSeverity.MEDIUM,
                    category="wide_table",
                    title="Wide table detected",
                    description=f"Table {table.name} has {len(table.columns)} columns (threshold: {self.wide_table_threshold})",
                    affected_object=table.name,
                    remediation="Consider column pruning or splitting the table. Remove unused columns."
                ))

            # Estimate memory usage (simplified heuristic)
            if table.is_fact:
                # For fact tables, check column count and row estimate
                # This is a placeholder - real implementation would use actual row counts
                complexity_score = len(table.columns) * 1  # Simplified scoring

                if complexity_score > 500:
                    issues.append(ValidationIssue(
                        id=str(uuid.uuid4()),
                        severity=ValidationSeverity.LOW,
                        category="complexity",
                        title="High model complexity",
                        description=f"Table {table.name} may have high memory footprint",
                        affected_object=table.name,
                        remediation="Consider partitioning or pre-aggregating the data"
                    ))

        return issues


class GovernanceChecker:
    """Validates data governance rules"""

    def check(self, model: SemanticModel) -> List[ValidationIssue]:
        """Check for governance and compliance issues"""
        issues = []

        for table in model.tables:
            # Check for PII columns without proper classification
            for col in table.columns:
                if col.classification == DataClassification.PII:
                    # Flag PII columns for masking
                    issues.append(ValidationIssue(
                        id=str(uuid.uuid4()),
                        severity=ValidationSeverity.HIGH,
                        category="pii_exposure",
                        title="PII column detected",
                        description=f"Column {table.name}.{col.name} contains PII data",
                        affected_object=f"{table.name}.{col.name}",
                        remediation="Apply data masking, row-level security, or encryption"
                    ))

            # Check for missing descriptions (documentation)
            if not table.description or table.description.strip() == "":
                issues.append(ValidationIssue(
                    id=str(uuid.uuid4()),
                    severity=ValidationSeverity.LOW,
                    category="missing_description",
                    title="Missing table description",
                    description=f"Table {table.name} has no description",
                    affected_object=table.name,
                    remediation="Add a description to improve documentation and discoverability"
                ))

        # Check for measures without descriptions
        for measure in model.measures:
            if not measure.description or measure.description.strip() == "":
                issues.append(ValidationIssue(
                    id=str(uuid.uuid4()),
                    severity=ValidationSeverity.LOW,
                    category="missing_description",
                    title="Missing measure description",
                    description=f"Measure {measure.name} has no description",
                    affected_object=measure.name,
                    remediation="Add a description to explain the measure's purpose and calculation"
                ))

        return issues


# Legacy function (kept for backward compatibility)
def run_checks(model: Dict[str, Any]) -> Dict[str, Any]:
    """
    Legacy validation function.
    Consider using ValidatorService instead.
    """
    issues = []
    # Placeholder: detect trivial anti-patterns
    if len(model.get("tables", [])) > 10:
        issues.append({"id": "W001", "message": "Large model: >10 tables", "severity": "medium"})
    return {"issues": issues, "summary": {"count": len(issues)}}

