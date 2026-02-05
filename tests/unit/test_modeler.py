"""Unit tests for the modeler service"""
import pytest
from src.core.models import (
    SourceSchema,
    SourceTable,
    Column,
    SchemaSourceType,
    DataClassification
)
from src.modeler.service import ModelerService
from src.modeler.inference import FactDimensionInferencer
from src.modeler.relationships import RelationshipDetector
from src.modeler.measures import MeasureGenerator


class TestFactDimensionInferencer:
    """Test fact/dimension inference heuristics"""

    def setup_method(self):
        self.inferencer = FactDimensionInferencer()

    def test_fact_name_pattern(self):
        """Test fact classification by name pattern"""
        table = SourceTable(
            name="fact_sales",
            columns=[
                Column(name="order_id", type="INT"),
                Column(name="amount", type="DECIMAL")
            ],
            row_count=1000000
        )
        is_fact, confidence, rule_id = self.inferencer.classify_table(table)
        assert is_fact is True
        assert confidence >= 0.8
        assert rule_id == "fact_name_pattern"

    def test_dimension_name_pattern(self):
        """Test dimension classification by name pattern"""
        table = SourceTable(
            name="dim_customer",
            columns=[
                Column(name="customer_id", type="INT"),
                Column(name="customer_name", type="STRING")
            ],
            row_count=50000
        )
        is_fact, confidence, rule_id = self.inferencer.classify_table(table)
        assert is_fact is False
        assert confidence >= 0.8
        assert rule_id == "dim_name_pattern"

    def test_column_type_heuristic(self):
        """Test classification based on column types"""
        # High string ratio → dimension
        dim_table = SourceTable(
            name="customers",
            columns=[
                Column(name="id", type="INT"),
                Column(name="name", type="STRING"),
                Column(name="email", type="STRING"),
                Column(name="address", type="STRING")
            ],
            row_count=50000
        )
        is_fact, confidence, rule_id = self.inferencer.classify_table(dim_table)
        assert is_fact is False
        assert "dim_column_types" in rule_id or "default_dimension" in rule_id or "dim_name_pattern" in rule_id

    def test_row_count_heuristic(self):
        """Test classification based on row count"""
        large_table = SourceTable(
            name="big_data",
            columns=[Column(name="id", type="INT")],
            row_count=5000000
        )
        is_fact, confidence, rule_id = self.inferencer.classify_table(large_table)
        assert is_fact is True
        assert rule_id == "fact_row_count"


class TestRelationshipDetector:
    """Test relationship detection logic"""

    def setup_method(self):
        self.detector = RelationshipDetector()

    def test_fk_pattern_match(self):
        """Test FK pattern matching"""
        from src.core.models import ModelTable
        
        fact_table = ModelTable(
            name="fact_sales",
            columns=[
                Column(name="order_id", type="INT"),
                Column(name="customer_id", type="INT"),
                Column(name="product_id", type="INT"),
                Column(name="amount", type="DECIMAL")
            ],
            is_fact=True,
            is_dimension=False
        )

        dim_customer = ModelTable(
            name="dim_customer",
            columns=[
                Column(name="customer_id", type="INT"),
                Column(name="customer_name", type="STRING")
            ],
            is_fact=False,
            is_dimension=True
        )

        dim_product = ModelTable(
            name="dim_product",
            columns=[
                Column(name="product_id", type="INT"),
                Column(name="product_name", type="STRING")
            ],
            is_fact=False,
            is_dimension=True
        )

        tables = [fact_table, dim_customer, dim_product]
        relationships = self.detector.detect_relationships(tables)

        # Should detect at least one relationship
        assert len(relationships) >= 1

        # Check relationship structure
        for rel in relationships:
            assert rel.from_table == "fact_sales"
            assert rel.to_table in ["dim_customer", "dim_product"]
            assert rel.inference_trace is not None
            assert rel.inference_trace.confidence > 0


class TestMeasureGenerator:
    """Test measure generation logic"""

    def setup_method(self):
        self.generator = MeasureGenerator()

    def test_count_measure(self):
        """Test row count measure generation"""
        from src.core.models import ModelTable
        
        table = ModelTable(
            name="fact_sales",
            columns=[Column(name="order_id", type="INT")],
            is_fact=True,
            is_dimension=False
        )

        measures = self.generator.generate_measures(table)
        
        # Should generate at least a count measure
        assert len(measures) >= 1
        count_measures = [m for m in measures if "Count" in m.name]
        assert len(count_measures) >= 1
        assert "COUNTROWS" in count_measures[0].expression

    def test_numeric_measures(self):
        """Test measures for numeric columns"""
        from src.core.models import ModelTable
        
        table = ModelTable(
            name="fact_sales",
            columns=[
                Column(name="order_id", type="INT"),
                Column(name="amount", type="DECIMAL"),
                Column(name="quantity", type="INT")
            ],
            is_fact=True,
            is_dimension=False
        )

        measures = self.generator.generate_measures(table)
        
        # Should generate SUM, AVG, MIN, MAX for numeric columns
        sum_measures = [m for m in measures if "Total_" in m.name]
        avg_measures = [m for m in measures if "Avg_" in m.name]
        
        assert len(sum_measures) >= 1
        assert len(avg_measures) >= 1

    def test_no_measures_for_dimension(self):
        """Test that no measures are generated for dimension tables"""
        from src.core.models import ModelTable
        
        dim_table = ModelTable(
            name="dim_customer",
            columns=[
                Column(name="customer_id", type="INT"),
                Column(name="customer_name", type="STRING")
            ],
            is_fact=False,
            is_dimension=True
        )

        measures = self.generator.generate_measures(dim_table)
        assert len(measures) == 0


class TestModelerService:
    """Test end-to-end modeler service"""

    def setup_method(self):
        self.service = ModelerService()

    def test_infer_model_basic(self):
        """Test basic model inference"""
        schema = SourceSchema(
            name="retail_schema",
            source_type=SchemaSourceType.CSV,
            tables=[
                SourceTable(
                    name="fact_sales",
                    columns=[
                        Column(name="order_id", type="INT"),
                        Column(name="customer_id", type="INT"),
                        Column(name="amount", type="DECIMAL")
                    ],
                    row_count=1000000
                ),
                SourceTable(
                    name="dim_customer",
                    columns=[
                        Column(name="customer_id", type="INT"),
                        Column(name="customer_name", type="STRING")
                    ],
                    row_count=50000
                )
            ]
        )

        model = self.service.infer_model(schema)

        # Verify model structure
        assert model.name == "retail_schema_model"
        assert len(model.tables) == 2
        assert len(model.measures) >= 1  # At least count measure

        # Verify fact/dimension classification
        fact_tables = [t for t in model.tables if t.is_fact]
        dim_tables = [t for t in model.tables if t.is_dimension]
        
        assert len(fact_tables) >= 1
        assert len(dim_tables) >= 1

    def test_infer_model_with_relationships(self):
        """Test model inference with relationship detection"""
        schema = SourceSchema(
            name="sales_schema",
            source_type=SchemaSourceType.SQL,
            tables=[
                SourceTable(
                    name="orders",
                    columns=[
                        Column(name="order_id", type="INT"),
                        Column(name="customer_id", type="INT"),
                        Column(name="total_amount", type="DECIMAL")
                    ],
                    row_count=5000000
                ),
                SourceTable(
                    name="customers",
                    columns=[
                        Column(name="customer_id", type="INT"),
                        Column(name="name", type="STRING")
                    ],
                    row_count=100000
                )
            ]
        )

        model = self.service.infer_model(schema)

        # Should infer orders as fact (large row count)
        # Should infer customers as dimension
        assert model.name == "sales_schema_model"
        assert len(model.tables) == 2


# Legacy tests (kept for backward compatibility)
from src.modeler.infer import infer_model


def test_infer_empty_schema():
    model = infer_model({})
    assert model["tables"] == []


def test_infer_simple_schema():
    schema = {"tables": {"fact_sales": {}, "dim_product": {}}}
    model = infer_model(schema)
    assert model["fact"] == "fact_sales"
    assert "dim_product" in model["dimensions"]
    assert len(model["measures"]) >= 1

