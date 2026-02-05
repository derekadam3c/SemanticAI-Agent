"""CLI runner for the Semantic Modeling Agent"""
import typer
from typing import Optional
from pathlib import Path
import json

from src.core.logging import configure_logging, get_logger
from src.core.models import SourceSchema, SemanticModel
from src.modeler.service import ModelerService
from src.artifacts.store import LocalFileArtifactStore

# Configure logging
configure_logging(log_level="INFO", json_format=False)
logger = get_logger(__name__)

app = typer.Typer(help="Fabric Semantic Modeling Agent CLI")

# Initialize services
artifact_store = LocalFileArtifactStore()
modeler_service = ModelerService()


@app.command()
def infer(
    schema: str = typer.Option(..., help="Path to schema JSON file"),
    output: Optional[str] = typer.Option(None, help="Output path for inferred model"),
    hierarchy_strategy: str = typer.Option("standard", help="Hierarchy strategy (minimal, standard, aggressive)")
):
    """
    Infer a semantic model from a schema file.
    
    Example:
        python -m src.agent.runner infer --schema schemas/retail.json --output models/retail_model.json
    """
    try:
        # Load schema from file
        schema_path = Path(schema)
        if not schema_path.exists():
            typer.echo(f"Error: Schema file not found: {schema}", err=True)
            raise typer.Exit(code=1)

        with open(schema_path, 'r', encoding='utf-8') as f:
            schema_data = json.load(f)

        # Parse as SourceSchema
        source_schema = SourceSchema(**schema_data)
        
        typer.echo(f"Inferring model from schema: {source_schema.name}")
        typer.echo(f"  Tables: {len(source_schema.tables)}")

        # Infer model
        model = modeler_service.infer_model(
            schema=source_schema,
            hierarchy_strategy=hierarchy_strategy
        )

        typer.echo(f"\n✓ Model inferred successfully:")
        typer.echo(f"  Model: {model.name}")
        typer.echo(f"  Status: {model.status}")
        typer.echo(f"  Tables: {len(model.tables)}")
        typer.echo(f"  Relationships: {len(model.relationships)}")
        typer.echo(f"  Measures: {len(model.measures)}")

        # Save to artifact store and output file
        artifact_store.save_artifact(
            artifact_type="model",
            artifact_id=model.id,
            data=model,
            metadata={"source_schema": source_schema.name}
        )

        if output:
            output_path = Path(output)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(model.model_dump(), f, indent=2, default=str)
            typer.echo(f"\n✓ Model saved to: {output_path}")

    except Exception as e:
        logger.error("Model inference failed", error=str(e))
        typer.echo(f"Error: {str(e)}", err=True)
        raise typer.Exit(code=1)


@app.command()
def validate(
    model: str = typer.Option(..., help="Path to model JSON file"),
    output: Optional[str] = typer.Option(None, help="Output path for validation report"),
    strict: bool = typer.Option(False, help="Enable strict validation mode")
):
    """
    Validate a semantic model and generate a report.
    
    Example:
        python -m src.agent.runner validate --model models/retail_model.json --output reports/validation.json
    """
    try:
        from src.validator.service import ValidatorService
        
        # Load model from file
        model_path = Path(model)
        if not model_path.exists():
            typer.echo(f"Error: Model file not found: {model}", err=True)
            raise typer.Exit(code=1)

        with open(model_path, 'r', encoding='utf-8') as f:
            model_data = json.load(f)

        # Parse as SemanticModel
        semantic_model = SemanticModel(**model_data)
        
        typer.echo(f"Validating model: {semantic_model.name}")
        typer.echo(f"  Strict mode: {strict}")

        # Validate model
        validator_service = ValidatorService()
        report = validator_service.validate_model(
            model=semantic_model,
            strict=strict
        )

        typer.echo(f"\n✓ Validation complete:")
        typer.echo(f"  Status: {report.overall_status}")
        typer.echo(f"  Total issues: {len(report.issues)}")
        if report.summary:
            typer.echo(f"  Critical: {report.summary.get('critical', 0)}")
            typer.echo(f"  High: {report.summary.get('high', 0)}")
            typer.echo(f"  Medium: {report.summary.get('medium', 0)}")
            typer.echo(f"  Low: {report.summary.get('low', 0)}")

        # Display issues
        if report.issues:
            typer.echo(f"\nIssues found:")
            for issue in report.issues[:10]:  # Show first 10
                typer.echo(f"  [{issue.severity.value}] {issue.title}: {issue.description}")

        # Display recommendations
        if report.recommendations:
            typer.echo(f"\nRecommendations:")
            for rec in report.recommendations:
                typer.echo(f"  • {rec}")

        # Save report
        artifact_store.save_artifact(
            artifact_type="validation_report",
            artifact_id=report.id,
            data=report,
            metadata={"model_id": semantic_model.id}
        )

        if output:
            output_path = Path(output)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(report.model_dump(), f, indent=2, default=str)
            typer.echo(f"\n✓ Report saved to: {output_path}")

    except Exception as e:
        logger.error("Validation failed", error=str(e))
        typer.echo(f"Error: {str(e)}", err=True)
        raise typer.Exit(code=1)


@app.command()
def optimize(
    model: str = typer.Option(..., help="Path to model JSON file"),
    strategy: str = typer.Option("standard", help="Optimization strategy"),
    target: str = typer.Option("DirectLake", help="Target platform"),
    output: Optional[str] = typer.Option(None, help="Output path for optimized model")
):
    """Optimize a semantic model (placeholder - will be implemented in Phase 5)"""
    typer.echo(f"Optimizing model: {model} (strategy={strategy}, target={target})")
    typer.echo("(Optimizer service not yet implemented)")


@app.command()
def deploy(
    model: str = typer.Option(..., help="Path to model JSON file"),
    workspace_id: str = typer.Option(..., help="Fabric workspace ID"),
    mode: str = typer.Option("dry-run", help="Deployment mode (dry-run, test, apply)"),
    approval_pr_url: Optional[str] = typer.Option(None, help="GitHub PR URL for approval")
):
    """Deploy a semantic model (placeholder - will be implemented in Phase 6)"""
    typer.echo(f"Deploying model: {model} to workspace {workspace_id} (mode={mode})")
    typer.echo("(Deployer service not yet implemented)")


@app.command()
def run(schema: str, workspace: Optional[str] = None, mode: str = "dry-run"):
    """
    Run full model generation and (optionally) deploy to Fabric workspace.
    
    [Legacy command - prefer using infer, validate, optimize, deploy separately]
    """
    typer.echo(f"Running agent on schema: {schema} (mode={mode})")
    typer.echo("(This is a legacy scaffold placeholder. Use 'infer' command instead.)")


if __name__ == "__main__":
    app()

