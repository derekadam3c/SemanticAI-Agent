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
