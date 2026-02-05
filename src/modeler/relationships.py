"""Relationship detection via FK/PK patterns"""
from typing import List
import uuid

from src.core.models import ModelTable, Relationship, RelationshipCardinality, InferenceTrace
from src.core.logging import get_logger

logger = get_logger(__name__)


class RelationshipDetector:
    """Detects relationships between tables using FK/PK patterns"""

    def __init__(self):
        self.key_suffixes = ["_id", "_key", "id", "key"]

    def detect_relationships(self, tables: List[ModelTable]) -> List[Relationship]:
        """
        Detect relationships between tables.
        
        Args:
            tables: List of model tables
            
        Returns:
            List of detected relationships
        """
        relationships = []
        
        # Build a lookup for tables
        table_by_name = {t.name: t for t in tables}
        
        # For each fact table, look for FK references to dimensions
        for table in tables:
            if table.is_fact:
                for col in table.columns:
                    # Check if column name matches FK pattern
                    potential_relationships = self._find_fk_candidates(
                        col.name, table, table_by_name
                    )
                    relationships.extend(potential_relationships)

        # Remove duplicate relationships
        unique_relationships = self._deduplicate_relationships(relationships)
        
        logger.info("Relationship detection complete", count=len(unique_relationships))
        return unique_relationships

    def _find_fk_candidates(
        self,
        column_name: str,
        source_table: ModelTable,
        table_lookup: dict
    ) -> List[Relationship]:
        """Find potential FK relationships for a column"""
        relationships = []
        column_lower = column_name.lower()

        # Check if column ends with _id or _key
        for suffix in self.key_suffixes:
            if column_lower.endswith(suffix):
                # Extract potential table name
                potential_table_prefix = column_lower[:-len(suffix)]
                
                # Look for matching dimension tables
                for target_table_name, target_table in table_lookup.items():
                    if not target_table.is_dimension:
                        continue
                    
                    # Match table name or common patterns
                    target_lower = target_table_name.lower()
                    
                    # Remove common prefixes
                    for prefix in ["dim_", "dimension_", "ref_"]:
                        if target_lower.startswith(prefix):
                            target_lower = target_lower[len(prefix):]
                    
                    # Check if column prefix matches table name
                    if potential_table_prefix in target_lower or target_lower in potential_table_prefix:
                        # Look for matching PK in target table
                        for target_col in target_table.columns:
                            target_col_lower = target_col.name.lower()
                            
                            # Check if target column is a PK candidate
                            if any(target_col_lower.endswith(s) for s in self.key_suffixes):
                                relationship = Relationship(
                                    id=str(uuid.uuid4()),
                                    from_table=source_table.name,
                                    from_column=column_name,
                                    to_table=target_table.name,
                                    to_column=target_col.name,
                                    cardinality=RelationshipCardinality.MANY_TO_ONE,
                                    is_active=True,
                                    cross_filter_direction="Single",
                                    inference_trace=InferenceTrace(
                                        rule_id="fk_pattern_match",
                                        confidence=0.8,
                                        explanation=f"FK pattern: {column_name} → {target_table.name}.{target_col.name}"
                                    )
                                )
                                relationships.append(relationship)
                                logger.debug(
                                    "Relationship candidate found",
                                    from_table=source_table.name,
                                    from_column=column_name,
                                    to_table=target_table.name,
                                    to_column=target_col.name
                                )
                                break  # One relationship per column

        return relationships

    def _deduplicate_relationships(self, relationships: List[Relationship]) -> List[Relationship]:
        """Remove duplicate relationships"""
        seen = set()
        unique = []
        
        for rel in relationships:
            key = (rel.from_table, rel.from_column, rel.to_table, rel.to_column)
            if key not in seen:
                seen.add(key)
                unique.append(rel)
        
        return unique
