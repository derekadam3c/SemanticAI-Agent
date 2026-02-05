"""Pydantic data models for all entities"""
from pydantic import BaseModel, Field
from typing import List, Optional, Any, Dict
from enum import Enum
from datetime import datetime


# Enums
class SchemaSourceType(str, Enum):
    """Source types for schema ingestion"""
    CSV = "CSV"
    SQL = "SQL"
    LAKEHOUSE = "Lakehouse"
    TABLEAU = "Tableau"
    WAREHOUSE = "Warehouse"


class DataClassification(str, Enum):
    """Data classification levels"""
    PUBLIC = "Public"
    CONFIDENTIAL = "Confidential"
    RESTRICTED = "Restricted"
    PII = "PII"


class ModelStatus(str, Enum):
    """Semantic model status"""
    DRAFT = "Draft"
    VALIDATED = "Validated"
    OPTIMIZED = "Optimized"
    DEPLOYED = "Deployed"
    FAILED = "Failed"


class DeploymentStatus(str, Enum):
    """Deployment job status"""
    PENDING = "pending"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


class ValidationSeverity(str, Enum):
    """Validation issue severity levels"""
    CRITICAL = "Critical"
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


class RelationshipCardinality(str, Enum):
    """Relationship cardinality types"""
    ONE_TO_ONE = "OneToOne"
    ONE_TO_MANY = "OneToMany"
    MANY_TO_ONE = "ManyToOne"
    MANY_TO_MANY = "ManyToMany"


# Core Entity Models
class Column(BaseModel):
    """Column definition"""
    name: str
    type: str = Field(alias="physicalType", default="STRING")
    description: Optional[str] = None
    classification: DataClassification = DataClassification.PUBLIC
    sample_values: Optional[List[Any]] = Field(default=None, alias="sampleValues")
    is_nullable: bool = Field(default=True, alias="isNullable")
    distinct_count: Optional[int] = Field(default=None, alias="distinctCount")
    null_percentage: Optional[float] = Field(default=None, alias="nullPercentage")

    class Config:
        populate_by_name = True


class SourceTable(BaseModel):
    """Source table from schema ingestion"""
    id: Optional[str] = None
    name: str
    schema_source: Optional[SchemaSourceType] = Field(default=None, alias="schemaSource")
    columns: List[Column] = Field(default_factory=list)
    row_count: Optional[int] = Field(default=0, alias="rowCount")
    cardinality_profile: Optional[Dict[str, Any]] = Field(default=None, alias="cardinalityProfile")
    description: Optional[str] = None

    class Config:
        populate_by_name = True


class SourceSchema(BaseModel):
    """Complete source schema"""
    name: str
    source_type: SchemaSourceType = Field(alias="sourceType")
    tables: List[SourceTable] = Field(default_factory=list)
    metadata: Optional[Dict[str, Any]] = None
    created_at: Optional[datetime] = Field(default_factory=datetime.now, alias="createdAt")

    class Config:
        populate_by_name = True


class InferenceTrace(BaseModel):
    """Traceability record for inference decisions"""
    rule_id: str = Field(alias="ruleId")
    confidence: float  # 0.0 to 1.0
    explanation: str
    metadata: Optional[Dict[str, Any]] = None

    class Config:
        populate_by_name = True


class Relationship(BaseModel):
    """Semantic model relationship"""
    id: Optional[str] = None
    from_table: str = Field(alias="fromTable")
    from_column: str = Field(alias="fromColumn")
    to_table: str = Field(alias="toTable")
    to_column: str = Field(alias="toColumn")
    cardinality: RelationshipCardinality
    is_active: bool = Field(default=True, alias="isActive")
    cross_filter_direction: Optional[str] = Field(default="Single", alias="crossFilterDirection")
    inference_trace: Optional[InferenceTrace] = Field(default=None, alias="inferenceTrace")

    class Config:
        populate_by_name = True


class Measure(BaseModel):
    """Semantic model measure"""
    id: Optional[str] = None
    name: str
    expression: str  # DAX expression
    format_string: Optional[str] = Field(default=None, alias="formatString")
    description: Optional[str] = None
    is_hidden: bool = Field(default=False, alias="isHidden")
    is_generated: bool = Field(default=False, alias="isGenerated")
    table: Optional[str] = None  # Measure container table
    inference_trace: Optional[InferenceTrace] = Field(default=None, alias="inferenceTrace")

    class Config:
        populate_by_name = True


class Hierarchy(BaseModel):
    """Semantic model hierarchy"""
    id: Optional[str] = None
    name: str
    table: str
    levels: List[str]  # Column names in hierarchy order
    is_hidden: bool = Field(default=False, alias="isHidden")

    class Config:
        populate_by_name = True


class ModelTable(BaseModel):
    """Semantic model table (derived from SourceTable)"""
    id: Optional[str] = None
    name: str
    source_table: Optional[str] = Field(default=None, alias="sourceTable")
    columns: List[Column] = Field(default_factory=list)
    is_fact: bool = Field(default=False, alias="isFact")
    is_dimension: bool = Field(default=False, alias="isDimension")
    is_hidden: bool = Field(default=False, alias="isHidden")
    description: Optional[str] = None
    measures: List[Measure] = Field(default_factory=list)
    hierarchies: List[Hierarchy] = Field(default_factory=list)
    inference_trace: Optional[InferenceTrace] = Field(default=None, alias="inferenceTrace")

    class Config:
        populate_by_name = True


class SemanticModel(BaseModel):
    """Complete semantic model"""
    id: Optional[str] = None
    name: str
    version: str = "1.0.0"
    status: ModelStatus = ModelStatus.DRAFT
    tables: List[ModelTable] = Field(default_factory=list)
    relationships: List[Relationship] = Field(default_factory=list)
    measures: List[Measure] = Field(default_factory=list)
    hierarchies: List[Hierarchy] = Field(default_factory=list)
    metadata: Optional[Dict[str, Any]] = None
    created_at: Optional[datetime] = Field(default_factory=datetime.now, alias="createdAt")
    updated_at: Optional[datetime] = Field(default_factory=datetime.now, alias="updatedAt")

    class Config:
        populate_by_name = True


class ValidationIssue(BaseModel):
    """Validation issue"""
    id: Optional[str] = None
    severity: ValidationSeverity
    category: str
    title: str
    description: str
    affected_object: Optional[str] = Field(default=None, alias="affectedObject")
    remediation: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

    class Config:
        populate_by_name = True


class ValidationReport(BaseModel):
    """Validation report"""
    id: Optional[str] = None
    model_id: str = Field(alias="modelId")
    overall_status: str = Field(default="Unknown", alias="overallStatus")
    issues: List[ValidationIssue] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    summary: Optional[Dict[str, Any]] = None
    created_at: Optional[datetime] = Field(default_factory=datetime.now, alias="createdAt")

    class Config:
        populate_by_name = True


class ApprovalRecord(BaseModel):
    """Deployment approval record"""
    id: Optional[str] = None
    approver: str
    timestamp: datetime = Field(default_factory=datetime.now)
    justification: Optional[str] = None
    pr_url: Optional[str] = Field(default=None, alias="prUrl")
    metadata: Optional[Dict[str, Any]] = None

    class Config:
        populate_by_name = True


class DeploymentJob(BaseModel):
    """Deployment job"""
    id: Optional[str] = None
    model_id: str = Field(alias="modelId")
    target_workspace: str = Field(alias="targetWorkspace")
    artifacts: List[str] = Field(default_factory=list)
    status: DeploymentStatus = DeploymentStatus.PENDING
    logs: Optional[str] = None
    diagnostics: Optional[Dict[str, Any]] = None
    approval_record: Optional[ApprovalRecord] = Field(default=None, alias="approvalRecord")
    created_at: Optional[datetime] = Field(default_factory=datetime.now, alias="createdAt")
    completed_at: Optional[datetime] = Field(default=None, alias="completedAt")

    class Config:
        populate_by_name = True
