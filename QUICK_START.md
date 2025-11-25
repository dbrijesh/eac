# EAaC Quick Start Guide

## 5-Minute Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Demo
```bash
# Windows
python demo_win.py

# Linux/Mac
python demo.py
```

### 3. Validate Your First Architecture
```bash
python -m src.cli examples/enterprise-platform.yaml validate
```

## Common Commands

### View Architecture Summary
```bash
python -m src.cli examples/enterprise-platform.yaml summary
```

### List All Components
```bash
# All components
python -m src.cli examples/enterprise-platform.yaml list

# Application tier only
python -m src.cli examples/enterprise-platform.yaml list --tier application

# Infrastructure domain only
python -m src.cli examples/enterprise-platform.yaml list --domain infrastructure
```

### Show Component Details
```bash
python -m src.cli examples/enterprise-platform.yaml show svc-business-logic
```

### Analyze Impact of Changes
```bash
# See what would be affected by updating PostgreSQL
python -m src.cli examples/enterprise-platform.yaml impact db-primary-postgres --version 16.1

# See what depends on the API Gateway
python -m src.cli examples/enterprise-platform.yaml impact svc-api-gateway
```

### Generate Update Plans
```bash
# Generate plan to update Spring Boot
python -m src.cli examples/enterprise-platform.yaml update svc-business-logic 3.2.1

# Generate plan to update PostgreSQL
python -m src.cli examples/enterprise-platform.yaml update db-primary-postgres 16.1
```

### View Dependency Trees
```bash
# Show what a component depends on
python -m src.cli examples/enterprise-platform.yaml deps svc-business-logic

# Show dependency chain
python -m src.cli examples/enterprise-platform.yaml deps svc-web-frontend
```

## Creating Your Own Architecture

### 1. Create YAML File

```yaml
architecture:
  version: "1.0.0"
  name: "My Architecture"
  metadata:
    organization: "my-org"
    environment: "production"
    created: "2025-01-24"
    modified: "2025-01-24"

  domains:
    application:
      components:
        - id: "my-api"
          name: "My API Service"
          type: "microservice"
          framework: "spring-boot"
          version: "3.1.5"
          runtime: "java"
          runtime_version: "21"
          configuration:
            replicas: 2
          dependencies:
            - id: "my-database"
              type: "hard"
              constraint: ">=15.0"
          metadata:
            tier: "application"

    data:
      components:
        - id: "my-database"
          name: "My Database"
          type: "relational-database"
          framework: "postgresql"
          version: "15.2"
          configuration:
            replicas: 1
          metadata:
            tier: "infrastructure"
```

### 2. Validate It
```bash
python -m src.cli my-architecture.yaml validate
```

### 3. Explore It
```bash
python -m src.cli my-architecture.yaml summary
python -m src.cli my-architecture.yaml list
```

## Understanding Update Plans

When you run:
```bash
python -m src.cli examples/enterprise-platform.yaml update svc-business-logic 3.2.1
```

You get:
1. **Warnings** - Critical component alerts, blast radius
2. **Affected Components** - What needs updating
3. **Downtime Estimate** - Based on replicas and stateless/stateful
4. **Update Sequence** - Step-by-step phases:
   - Phase 1: Preparation (backups, verification)
   - Phase 2: Update target component
   - Phase 3: Update affected components
   - Phase 4: Validation (testing)
   - Phase 5: Post-deployment monitoring
5. **Testing Requirements** - Unit, integration, domain-specific tests
6. **Rollback Procedure** - How to revert if needed

## Common Scenarios

### Scenario: Update a Framework Version

```bash
# 1. Check current state
python -m src.cli my-arch.yaml show my-service

# 2. Analyze impact
python -m src.cli my-arch.yaml impact my-service --version 4.0.0

# 3. Generate update plan
python -m src.cli my-arch.yaml update my-service 4.0.0

# 4. Review plan and execute manually
```

### Scenario: Add a New Component

1. Edit your YAML file to add the component
2. Validate: `python -m src.cli my-arch.yaml validate`
3. Verify dependencies: `python -m src.cli my-arch.yaml show new-component-id`

### Scenario: Find Critical Components

```bash
# List all components
python -m src.cli my-arch.yaml list

# Components marked [CRITICAL] are business-critical
# These get extra warnings and longer update plans
```

### Scenario: Trace Dependency Chain

```bash
# See what frontend depends on
python -m src.cli my-arch.yaml deps svc-web-frontend

# Output shows tree:
# svc-web-frontend
#   └── svc-api-gateway
#       ├── svc-business-logic
#       │   ├── db-primary-postgres
#       │   └── cache-redis-cluster
#       └── sec-oauth-provider
```

## Python API Usage

```python
from src import ArchitectureParser, DependencyGraph, UpdateEngine

# Load architecture
arch = ArchitectureParser.parse_yaml_file("my-arch.yaml")

# Build graph
graph = DependencyGraph(arch)

# Analyze impact
impact = graph.analyze_impact("my-component", "2.0.0")
print(f"Affects {len(impact.directly_affected)} components")

# Generate update plan
engine = UpdateEngine(arch)
plan = engine.generate_update_plan("my-component", "2.0.0")

for step in plan.update_sequence:
    print(step)
```

## Troubleshooting

### "Component not found"
- Check the component ID (case-sensitive)
- Run `list` to see all available IDs

### "Circular dependency detected"
- Review the dependency chain in the error message
- Consider using event-driven patterns to break cycles
- Use soft dependencies where appropriate

### "Version constraint violated"
- Check the constraint syntax (>=, ^, ~)
- Verify the version format (major.minor.patch)
- Use `impact` command to see compatibility issues

### Validation errors
```bash
python -m src.cli my-arch.yaml validate
```
Shows all errors with specific messages

## Tips

1. **Mark Critical Components**: Add `critical: true` in metadata
2. **Use Replicas**: Set `replicas: N` for zero-downtime estimates
3. **Specify Tiers**: Add `tier: application` for proper cascade analysis
4. **Version Constraints**: Use `^` for same-major, `~` for same-minor
5. **Test First**: Always run `impact` before generating update plans

## Next Steps

- Review `README.md` for detailed documentation
- Explore `examples/enterprise-platform.yaml` for patterns
- Read `IMPLEMENTATION_SUMMARY.md` for technical details
- Run `demo_win.py` to see all scenarios

## Getting Help

```bash
# CLI help
python -m src.cli --help
python -m src.cli examples/enterprise-platform.yaml --help

# View example architecture
cat examples/enterprise-platform.yaml

# Review schema
cat schema/eaac_schema.yaml
```

---

**Ready to use!** Start with the demo, then create your own architecture.
