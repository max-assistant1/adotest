[.agents/skills/azure-devops/SKILL.md](.agents/skills/azure-devops/SKILL.md])
**check of dit echt iets toevoegt
## ADO ≠ GitHub — behaviors to keep in mind



Create spike:
The
investigation reviewer.....it inline. -> is dat waar? leg uit
## Configuration

Read `ado.config.yml` at the example root — connection details, state tag
names, and marker/token values; every tag or marker name in this skill means
the value configured there (`tags.*` / `markers.*` / `tokens.*`). The
investigation reviewer runs in the **code repo**, which does not contain
`ado.config.yml`, so pass any config-derived values (e.g. `docs_impact_paths`)
to it inline.