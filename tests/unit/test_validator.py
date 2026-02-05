"""Unit tests for the validator service"""
import pytest
from src.core.models import (
    SemanticModel,
    ModelTable,
    Column,
    Relationship,
    Measure,
    RelationshipCardinality,
    DataClassification,
    ModelStatus
)
from src.validator.service import ValidatorService
from src.validator.checks import (
    CircularRelationshipChecker,
    CardinalityChecker,
    PerformanceChecker,
    GovernanceChecker
)


class TestCircularRelationshipChecker:
    """Test circular relationship detection"""

    def setup_method(self):
        self.checker = CircularRelationshipChecker()

    def test_no_circular_relationships(self):
        """Test model with no circular relationships"""
        model = SemanticModel(
            name="test_model",
            tables=[],
            relationships=[
                Relationship(
                    from_table="A",
                    from_column="id",
                    to_table="B",
                    to_column="id",
                    cardinality=RelationshipCardinality.ONE_TO_MANY
                )
            ]
        )

        issues = self.checker.check(model)
        assert len(issues) == 0

    def test_circular_relationship_detected(self):
        """Test detection of circular relationships"""
        model = SemanticModel(
            name="test_model",
            tables=[],
            relationships=[
                Relationship(
                    from_table="A",
                    from_column="id",
                    to_table="B",
                    to_column="id",
                    cardinality=RelationshipCardinality.ONE_TO_MANY,
                    is_active=True
                ),
                Relationship(
                    from_table="B",
                    from_column="id",
                    to_table="C",
                    to_column="id",
                    cardinality=RelationshipCardinality.ONE_TO_MANY,
                    is_active=True
                ),
                Relationship(
                    from_table="C",
                    from_column="id",
                    to_table="A",
                    to_column="id",
                    cardinality=RelationshipCardinality.ONE_TO_MANY,
                    is_active=True
                )
            ]
        )

        issues = self.checker.check(model)
        assert len(issues) >= 1
        assert issues[0].severity.value == "Critical"
        assert "circular" in issues[0].title.lower()


class TestCardinalityChecker:
    """Test cardinality and join key validation"""

    def setup_method(self):
        self.checker = CardinalityChecker()

    def test_valid_relationship(self):
        """Test valid relationship with existing columns"""
        model = SemanticModel(
            name="test_model",
            tables=[
                ModelTable(
                    name="fact_sales",
                    columns=[Column(name="customer_id", type="INT")],
                    is_fact=True,
                    is_dimension=False
                ),
                ModelTable(
                    name="dim_customer",
                    columns=[Column(name="customer_id", type="INT")],
                    is_fact=False,
                    is_dimension=True
                )
            ],
            relationships=[
                Relationship(
                    from_table="fact_sales",
                    from_column="customer_id",
                    to_table="dim_customer",
                    to_column="customer_id",
                    cardinality=RelationshipCardinality.MANY_TO_ONE
                )
            ]
        )

        issues = self.checker.check(model)
        # Should have no critical issues (might have warnings)
        critical_issues = [i for i in issues if i.severity.value == "Critical"]
        assert len(critical_issues) == 0

    def test_missing_column(self):
        """Test detection of missing join column"""
        model = SemanticModel(
            name="test_model",
            tables=[
                ModelTable(
                    name="fact_sales",
                    columns=[Column(name="order_id", type="INT")],
                    is_fact=True,
                    is_dimension=False
                ),
                ModelTable(
                    name="dim_customer",
                    columns=[Column(name="customer_id", type="INT")],
                    is_fact=False,
                    is_dimension=True
                )
            ],
            relationships=[
                Relationship(
                    from_table="fact_sales",
                    from_column="customer_id",  # This column doesn't exist
                    to_table="dim_customer",
                    to_column="customer_id",
                    cardinality=RelationshipCardinality.MANY_TO_ONE
                )
            ]
        )

        issues = self.checker.check(model)
        assert len(issues) >= 1
        # Should flag missing column
        missing_col_issues = [i for i in issues if "missing" in i.title.lower()]
        assert len(missing_col_issues) >= 1


class TestPerformanceChecker:
    """Test performance anti-pattern detection"""

    def setup_method(self):
        self.checker = PerformanceChecker()

    def test_wide_table_detection(self):
        """Test detection of wide tables"""
        # Create a table with 250 columns (exceeds threshold of 200)
        columns = [Column(name=f"col_{i}", type="STRING") for i in range(250)]
        
        model = SemanticModel(
            name="test_model",
            tables=[
                ModelTable(
                    name="wide_table",
                    columns=columns,
                    is_fact=True,
                    is_dimension=False
                )
            ]
        )

        issues = self.checker.check(model)
        wide_table_issues = [i for i in issues if "wide" in i.title.lower()]
        assert len(wide_table_issues) >= 1


class TestGovernanceChecker:
    """Test governance and compliance validation"""

    def setup_method(self):
        self.checker = GovernanceChecker()

    def test_pii_detection(self):
        """Test detection of PII columns"""
        model = SemanticModel(
            name="test_model",
            tables=[
                ModelTable(
                    name="customers",
                    columns=[
                        Column(
                            name="ssn",
                            type="STRING",
                            classification=DataClassification.PII
                        )
                    ],
                    is_fact=False,
                    is_dimension=True
                )
            ]
        )

        issues = self.checker.check(model)
        pii_issues = [i for i in issues if "pii" in i.title.lower()]
        assert len(pii_issues) >= 1
        assert pii_issues[0].severity.value == "High"

    def test_missing_description(self):
        """Test detection of missing descriptions"""
        model = SemanticModel(
            name="test_model",
            tables=[
                ModelTable(
                    name="test_table",
                    columns=[Column(name="id", type="INT")],
                    is_fact=True,
                    is_dimension=False,
                    description=""  # Missing description
                )
            ],
            measures=[
                Measure(
                    name="Total_Sales",
                    expression="SUM(Sales[Amount])",
                    description=""  # Missing description
                )
            ]
        )

        issues = self.checker.check(model)
        missing_desc_issues = [i for i in issues if "missing" in i.title.lower() and "description" in i.title.lower()]
        assert len(missing_desc_issues) >= 2  # One for table, one for measure


class TestValidatorService:
    """Test end-to-end validator service"""

    def setup_method(self):
        self.service = ValidatorService()

    def test_validate_clean_model(self):
        """Test validation of a clean model"""
        model = SemanticModel(
            name="clean_model",
            tables=[
                ModelTable(
                    name="fact_sales",
                    columns=[Column(name="amount", type="DECIMAL")],
                    is_fact=True,
                    is_dimension=False,
                    description="Sales transactions"
                )
            ],
            measures=[
                Measure(
                    name="Total_Sales",
                    expression="SUM(Sales[Amount])",
                    description="Total sales amount"
                )
            ]
        )

        report = self.service.validate_model(model)
        
        assert report.model_id == (model.id or "unknown")
        assert report.overall_status in ["Passed", "Warning", "Failed"]
        assert isinstance(report.issues, list)
        assert isinstance(report.recommendations, list)

    def test_validate_model_with_issues(self):
        """Test validation of a model with known issues"""
        model = SemanticModel(
            name="problematic_model",
            tables=[
                ModelTable(
                    name="customers",
                    columns=[
                        Column(
                            name="ssn",
                            type="STRING",
                            classification=DataClassification.PII
                        )
                    ],
                    is_fact=False,
                    is_dimension=True,
                    description=""  # Missing description
                )
            ]
        )

        report = self.service.validate_model(model)
        
        # Should have at least some issues
        assert len(report.issues) >= 1
        # Should have recommendations
        assert len(report.recommendations) >= 1
