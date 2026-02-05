from typing import Dict, Any


def infer_model(schema: Dict[str, Any]) -> Dict[str, Any]:
    """Infer a simple semantic model from a provided schema dict.

    This is a placeholder implementation used by unit tests and later
    replaced with full inference logic.
    """
    # Naive heuristic: first table is fact, others are dims
    tables = list(schema.get("tables", {}).keys())
    if not tables:
        return {"tables": [], "relationships": [], "measures": []}
    fact = tables[0]
    dims = tables[1:]
    relationships = []
    for d in dims:
        relationships.append({"from": fact, "to": d, "type": "FK"})
    measures = [{"table": fact, "name": "count", "expr": "COUNTROWS()"}]
    return {"tables": tables, "fact": fact, "dimensions": dims, "relationships": relationships, "measures": measures}
