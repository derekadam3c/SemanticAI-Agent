"""Modeler service - Infers semantic models from source schemas"""
from typing import Dict, List, Optional, Any
import uuid
from datetime import datetime

from src.core.models import (
    SourceSchema,
    SemanticModel,
    ModelTable,
    Column,
    Relationship,
    Measure,
    InferenceTrace,
    ModelStatus,
    RelationshipCardinality
)
from src.core.logging import get_logger
from src.modeler.inference import FactDimensionInferencer
from src.modeler.relationships import RelationshipDetector
from src.modeler.measures import MeasureGenerator
from src.modeler.trace import InferenceTracer

logger = get_logger(__name__)


class ModelerService:
    """Service for inferring semantic models from source schemas"""

    def __init__(self):
        self.fact_dim_inferencer = FactDimensionInferencer()
        self.relationship_detector = RelationshipDetector()
        self.measure_generator = MeasureGenerator()
        self.tracer = InferenceTracer()
        logger.info("Initialized ModelerService")

    def infer_model(
        self,
        schema: SourceSchema,
        model_name: Optional[str] = None,
        hierarchy_strategy: str = "standard"
    ) -> SemanticModel:
        """
        Infer a semantic model from a source schema.
        
        Args:
            schema: Source schema to analyze
            model_name: Optional name for the model (defaults to schema name)
            hierarchy_strategy: Hierarchy generation strategy (standard, minimal, aggressive)
            
        Returns:
            Inferred semantic model with Draft status
        """
        logger.info(
            "Starting model inference",
            schema_name=schema.name,
            table_count=len(schema.tables)
        )

        # Generate model ID and metadata
        model_id = str(uuid.uuid4())
        model_name = model_name or f"{schema.name}_model"

        # Step 1: Classify tables as facts or dimensions
        model_tables = self._classify_tables(schema)

        # Step 2: Detect relationships
        relationships = self._detect_relationships(model_tables)

        # Step 3: Generate candidate measures
        measures = self._generate_measures(model_tables)

        # Step 4: Build semantic model
        model = SemanticModel(
            id=model_id,
            name=model_name,
            version="1.0.0",
            status=ModelStatus.DRAFT,
            tables=model_tables,
            relationships=relationships,
            measures=measures,
            hierarchies=[],  # Hierarchies can be added later
            metadata={
                "source_schema_name": schema.name,
                "source_type": schema.source_type.value,
                "hierarchy_strategy": hierarchy_strategy,
                "inferred_at": datetime.now().isoformat()
            }
        )

        logger.info(
            "Model inference complete",
            model_id=model_id,
            table_count=len(model_tables),
            relationship_count=len(relationships),
            measure_count=len(measures)
        )

        return model

    def _classify_tables(self, schema: SourceSchema) -> List[ModelTable]:
        """Classify source tables as facts or dimensions"""
        model_tables = []
        
        for source_table in schema.tables:
            # Infer fact vs dimension
            is_fact, confidence, rule_id = self.fact_dim_inferencer.classify_table(source_table)
            
            # Create inference trace
            trace = InferenceTrace(
                rule_id=rule_id,
                confidence=confidence,
                explanation=f"Classified as {'Fact' if is_fact else 'Dimension'} based on {rule_id}"
            )

            # Create model table
            model_table = ModelTable(
                id=str(uuid.uuid4()),
                name=source_table.name,
                source_table=source_table.name,
                columns=source_table.columns,
                is_fact=is_fact,
                is_dimension=not is_fact,
                is_hidden=False,
                description=source_table.description,
                inference_trace=trace
            )

            model_tables.append(model_table)
            logger.debug(
                "Table classified",
                table=source_table.name,
                is_fact=is_fact,
                confidence=confidence
            )

        return model_tables

    def _detect_relationships(self, model_tables: List[ModelTable]) -> List[Relationship]:
        """Detect relationships between tables"""
        relationships = self.relationship_detector.detect_relationships(model_tables)
        
        logger.debug("Relationships detected", count=len(relationships))
        return relationships

    def _generate_measures(self, model_tables: List[ModelTable]) -> List[Measure]:
        """Generate candidate measures for fact tables"""
        measures = []
        
        for table in model_tables:
            if table.is_fact:
                table_measures = self.measure_generator.generate_measures(table)
                measures.extend(table_measures)
        
        logger.debug("Measures generated", count=len(measures))
        return measures
