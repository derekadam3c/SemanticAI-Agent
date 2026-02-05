# Power BI Semantic Modeling & Deployment Agent

An autonomous, Fabric-native agent that designs, validates, and deploys Power BI semantic models (TMSL/TMDL) into Microsoft Fabric workspaces.

Features
- Schema ingestion: CSV, SQL INFORMATION_SCHEMA, Lakehouse/Warehouse schema exports, Tableau TWB metadata
- Model inference: facts/dimensions, relationships, measures, hierarchies
- Validation: anti-pattern detection and remediation suggestions
- Optimizations for Direct Lake and Fabric
- Deployment: TMSL/TMDL artifact generation and Fabric API-driven deploys

Getting started
1. Install dependencies: `pip install -r requirements.txt` or `pip install .`
2. Run tests: `pytest`
3. Run CLI: `python -m src.agent.runner --help` (CLI TBD)

Contributing
Follow the Constitution in `.doit/memory/constitution.md` and create feature specs using `/doit.specit`.
