"""Measure candidate generation"""
from typing import List
import uuid

from src.core.models import ModelTable, Measure, Column, InferenceTrace
from src.core.logging import get_logger

logger = get_logger(__name__)


class MeasureGenerator:
    """Generates candidate measures for fact tables"""

    def __init__(self):
        self.numeric_types = ["INT", "FLOAT", "DECIMAL", "DOUBLE", "NUMERIC", "NUMBER"]
        self.datetime_types = ["DATETIME", "DATE", "TIMESTAMP"]

    def generate_measures(self, table: ModelTable) -> List[Measure]:
        """
        Generate candidate measures for a fact table.
        
        Args:
            table: Fact table to generate measures for
            
        Returns:
            List of candidate measures
        """
        if not table.is_fact:
            logger.warning(f"Skipping measure generation for non-fact table: {table.name}")
            return []

        measures = []

        # Add row count measure
        measures.append(self._create_count_measure(table))

        # Generate measures for numeric columns
        for col in table.columns:
            if col.type.upper() in self.numeric_types:
                measures.extend(self._create_numeric_measures(table, col))

        # Generate measures for datetime columns
        for col in table.columns:
            if col.type.upper() in self.datetime_types:
                measures.extend(self._create_datetime_measures(table, col))

        logger.info(
            "Measures generated for table",
            table=table.name,
            measure_count=len(measures)
        )

        return measures

    def _create_count_measure(self, table: ModelTable) -> Measure:
        """Create a COUNT measure for the table"""
        return Measure(
            id=str(uuid.uuid4()),
            name=f"{table.name}_Count",
            expression=f"COUNTROWS('{table.name}')",
            format_string="#,0",
            description=f"Count of rows in {table.name}",
            is_hidden=False,
            is_generated=True,
            table=table.name,
            inference_trace=InferenceTrace(
                rule_id="auto_count_measure",
                confidence=1.0,
                explanation="Auto-generated row count measure"
            )
        )

    def _create_numeric_measures(self, table: ModelTable, column: Column) -> List[Measure]:
        """Create SUM, AVG, MIN, MAX measures for numeric columns"""
        measures = []
        col_name = column.name

        # SUM
        measures.append(Measure(
            id=str(uuid.uuid4()),
            name=f"Total_{col_name}",
            expression=f"SUM('{table.name}'[{col_name}])",
            format_string="#,0.00",
            description=f"Sum of {col_name}",
            is_hidden=False,
            is_generated=True,
            table=table.name,
            inference_trace=InferenceTrace(
                rule_id="auto_sum_measure",
                confidence=0.9,
                explanation=f"Auto-generated SUM for numeric column {col_name}"
            )
        ))

        # AVG
        measures.append(Measure(
            id=str(uuid.uuid4()),
            name=f"Avg_{col_name}",
            expression=f"AVERAGE('{table.name}'[{col_name}])",
            format_string="#,0.00",
            description=f"Average of {col_name}",
            is_hidden=False,
            is_generated=True,
            table=table.name,
            inference_trace=InferenceTrace(
                rule_id="auto_avg_measure",
                confidence=0.8,
                explanation=f"Auto-generated AVERAGE for numeric column {col_name}"
            )
        ))

        # MIN
        measures.append(Measure(
            id=str(uuid.uuid4()),
            name=f"Min_{col_name}",
            expression=f"MIN('{table.name}'[{col_name}])",
            format_string="#,0.00",
            description=f"Minimum of {col_name}",
            is_hidden=True,  # Hide by default, less commonly used
            is_generated=True,
            table=table.name,
            inference_trace=InferenceTrace(
                rule_id="auto_min_measure",
                confidence=0.7,
                explanation=f"Auto-generated MIN for numeric column {col_name}"
            )
        ))

        # MAX
        measures.append(Measure(
            id=str(uuid.uuid4()),
            name=f"Max_{col_name}",
            expression=f"MAX('{table.name}'[{col_name}])",
            format_string="#,0.00",
            description=f"Maximum of {col_name}",
            is_hidden=True,  # Hide by default, less commonly used
            is_generated=True,
            table=table.name,
            inference_trace=InferenceTrace(
                rule_id="auto_max_measure",
                confidence=0.7,
                explanation=f"Auto-generated MAX for numeric column {col_name}"
            )
        ))

        # DISTINCT COUNT (useful for keys/IDs)
        if any(suffix in col_name.lower() for suffix in ["_id", "_key", "id", "key"]):
            measures.append(Measure(
                id=str(uuid.uuid4()),
                name=f"DistinctCount_{col_name}",
                expression=f"DISTINCTCOUNT('{table.name}'[{col_name}])",
                format_string="#,0",
                description=f"Distinct count of {col_name}",
                is_hidden=False,
                is_generated=True,
                table=table.name,
                inference_trace=InferenceTrace(
                    rule_id="auto_distinctcount_measure",
                    confidence=0.85,
                    explanation=f"Auto-generated DISTINCTCOUNT for ID/key column {col_name}"
                )
            ))

        return measures

    def _create_datetime_measures(self, table: ModelTable, column: Column) -> List[Measure]:
        """Create MIN/MAX measures for datetime columns"""
        measures = []
        col_name = column.name

        # Earliest date
        measures.append(Measure(
            id=str(uuid.uuid4()),
            name=f"Earliest_{col_name}",
            expression=f"MIN('{table.name}'[{col_name}])",
            format_string="Short Date",
            description=f"Earliest {col_name}",
            is_hidden=True,
            is_generated=True,
            table=table.name,
            inference_trace=InferenceTrace(
                rule_id="auto_earliest_datetime",
                confidence=0.8,
                explanation=f"Auto-generated MIN for datetime column {col_name}"
            )
        ))

        # Latest date
        measures.append(Measure(
            id=str(uuid.uuid4()),
            name=f"Latest_{col_name}",
            expression=f"MAX('{table.name}'[{col_name}])",
            format_string="Short Date",
            description=f"Latest {col_name}",
            is_hidden=True,
            is_generated=True,
            table=table.name,
            inference_trace=InferenceTrace(
                rule_id="auto_latest_datetime",
                confidence=0.8,
                explanation=f"Auto-generated MAX for datetime column {col_name}"
            )
        ))

        return measures
