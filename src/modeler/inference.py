"""Fact/Dimension inference heuristics"""
from typing import Tuple
from src.core.models import SourceTable
from src.core.logging import get_logger

logger = get_logger(__name__)


class FactDimensionInferencer:
    """Classifies tables as facts or dimensions using heuristics"""

    def __init__(self):
        self.fact_keywords = ["fact", "transaction", "event", "log", "sales", "order", "activity"]
        self.dimension_keywords = ["dim", "dimension", "lookup", "reference", "master", "customer", "product"]

    def classify_table(self, table: SourceTable) -> Tuple[bool, float, str]:
        """
        Classify a table as fact or dimension.
        
        Args:
            table: Source table to classify
            
        Returns:
            Tuple of (is_fact, confidence, rule_id)
        """
        # Rule 1: Check table name patterns
        table_name_lower = table.name.lower()
        
        for keyword in self.fact_keywords:
            if keyword in table_name_lower:
                logger.debug(f"Table {table.name} classified as fact by name pattern", keyword=keyword)
                return (True, 0.9, "fact_name_pattern")
        
        for keyword in self.dimension_keywords:
            if keyword in table_name_lower:
                logger.debug(f"Table {table.name} classified as dimension by name pattern", keyword=keyword)
                return (False, 0.9, "dim_name_pattern")

        # Rule 2: Row count heuristic (dimensions typically < 1M rows)
        if table.row_count and table.row_count < 1_000_000:
            # Count numeric vs string columns
            numeric_count = 0
            string_count = 0
            
            for col in table.columns:
                if col.type.upper() in ["INT", "FLOAT", "DECIMAL"]:
                    numeric_count += 1
                elif col.type.upper() in ["STRING", "VARCHAR", "TEXT"]:
                    string_count += 1

            # Dimensions: High % of string columns
            # Facts: High % of numeric/datetime columns
            total_cols = len(table.columns)
            if total_cols > 0:
                string_ratio = string_count / total_cols
                numeric_ratio = numeric_count / total_cols

                if string_ratio > 0.6:
                    logger.debug(f"Table {table.name} classified as dimension by column types", string_ratio=string_ratio)
                    return (False, 0.7, "dim_column_types")
                elif numeric_ratio > 0.6:
                    logger.debug(f"Table {table.name} classified as fact by column types", numeric_ratio=numeric_ratio)
                    return (True, 0.7, "fact_column_types")

        # Rule 3: Large row count → likely a fact table
        if table.row_count and table.row_count >= 1_000_000:
            logger.debug(f"Table {table.name} classified as fact by row count", row_count=table.row_count)
            return (True, 0.8, "fact_row_count")

        # Default: classify as dimension with low confidence
        logger.debug(f"Table {table.name} classified as dimension (default)", row_count=table.row_count)
        return (False, 0.5, "default_dimension")
