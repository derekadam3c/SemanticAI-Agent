"""Request and Response schemas for the API (OpenAPI contract)"""
from pydantic import BaseModel, Field
from typing import List, Optional, Any, Dict
from datetime import datetime
from src.core.models import (
    SemanticModel,
    SourceSchema,
    ValidationReport,
    DeploymentJob,
    SchemaSourceType,
    ModelStatus
)


# Request Schemas
class SchemaIngestRequest(BaseModel):
    """Request to ingest a dataset schema"""
    name: str
    source_type: SchemaSourceType = Field(alias="sourceType")
    source_path: Optional[str] = Field(default=None, alias="sourcePath")
    description: Optional[str] = None
    source_tables: List[Dict[str, Any]] = Field(alias="sourceTables")
    metadata: Optional[Dict[str, Any]] = None

    class Config:
        populate_by_name = True


class ModelInferenceRequest(BaseModel):
    """Request to infer a semantic model from schema"""
    schema_id: str = Field(alias="schemaId")
    model_name: Optional[str] = Field(default=None, alias="modelName")
    hierarchy_strategy: str = Field(default="standard", alias="hierarchyStrategy")
    options: Optional[Dict[str, Any]] = None

    class Config:
        populate_by_name = True


class ModelUpdateRequest(BaseModel):
    """Request to update a semantic model"""
    relationships: Optional[List[Dict[str, Any]]] = None
    measures: Optional[List[Dict[str, Any]]] = None
    hierarchies: Optional[List[Dict[str, Any]]] = None
    metadata: Optional[Dict[str, Any]] = None


class ValidationRequest(BaseModel):
    """Request to validate a model"""
    strict: bool = False
    rules: Optional[List[str]] = None
    options: Optional[Dict[str, Any]] = None


class OptimizationRequest(BaseModel):
    """Request to optimize a model"""
    strategy: str = "standard"  # minimal, standard, aggressive
    target_platform: str = Field(default="DirectLake", alias="targetPlatform")
    options: Optional[Dict[str, Any]] = None

    class Config:
        populate_by_name = True


class DeploymentRequest(BaseModel):
    """Request to deploy a model"""
    workspace_id: str = Field(alias="workspaceId")
    mode: str = "dry-run"  # dry-run, test, apply
    approval_record: Optional[Dict[str, Any]] = Field(default=None, alias="approvalRecord")
    options: Optional[Dict[str, Any]] = None

    class Config:
        populate_by_name = True


# Response Schemas
class SchemaIngestResponse(BaseModel):
    """Response after schema ingestion"""
    schema_id: str = Field(alias="schemaId")
    name: str
    source_type: SchemaSourceType = Field(alias="sourceType")
    ingestion_date: datetime = Field(default_factory=datetime.now, alias="ingestionDate")
    table_count: int = Field(alias="tableCount")
    status: str = "ingested"

    class Config:
        populate_by_name = True


class SourceSchemaInfo(BaseModel):
    """Summary info about a source schema"""
    id: str
    name: str
    source_type: str = Field(alias="sourceType")
    ingestion_date: datetime = Field(alias="ingestionDate")
    table_count: int = Field(alias="tableCount")

    class Config:
        populate_by_name = True


class ErrorResponse(BaseModel):
    """Error response structure"""
    error: str
    code: str
    message: str
    details: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.now)


class HealthResponse(BaseModel):
    """Health check response"""
    status: str  # healthy, degraded, unhealthy
    version: str
    timestamp: datetime = Field(default_factory=datetime.now)
    dependencies: Optional[Dict[str, str]] = None


class DeploymentStatusResponse(BaseModel):
    """Deployment status response"""
    id: str
    model_id: str = Field(alias="modelId")
    workspace_id: str = Field(alias="workspaceId")
    status: str
    progress: int  # 0-100
    logs: Optional[List[str]] = None
    artifacts: Optional[List[str]] = None
    diagnostics: Optional[Dict[str, Any]] = None

    class Config:
        populate_by_name = True


class ModelListResponse(BaseModel):
    """List of models response"""
    items: List[SemanticModel]
    total: int
    limit: int
    offset: int


class SchemaListResponse(BaseModel):
    """List of schemas response"""
    items: List[SourceSchemaInfo]
    total: int
    limit: int
    offset: int
