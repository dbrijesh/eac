"""
Enterprise Architecture-as-Code Demo (Windows Compatible)
Demonstrates the EAaC system with real-world scenarios
"""

import sys
import os
# Force UTF-8 output on Windows
if os.name == 'nt':
    sys.stdout.reconfigure(encoding='utf-8')

from src.parser import ArchitectureParser, ArchitectureValidator
from src.dependency_graph import DependencyGraph
from src.update_engine import UpdateEngine


def print_header(title: str):
    """Print section header"""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80 + "\n")


def print_subheader(title: str):
    """Print subsection header"""
    print(f"\n{'-' * 60}")
    print(f"  {title}")
    print('-' * 60)


def demo_scenario_1(architecture_file: str):
    """
    Scenario 1: Java Runtime Update (Java 17 → Java 21)
    in 3-Tier Application Business Logic Service
    """
    print_header("SCENARIO 1: Java Runtime Update in 3-Tier Application")
    print("[UPDATE] Java runtime from 17 to 21 in svc-business-logic")
    print("          This demonstrates update propagation through the application tier")

    # Load architecture
    architecture = ArchitectureParser.parse_yaml_file(architecture_file)
    graph = DependencyGraph(architecture)
    engine = UpdateEngine(architecture)

    # Get the business logic service
    component = architecture.get_component("svc-business-logic")
    print(f"\n[TARGET] Component:")
    print(f"   Name: {component.name}")
    print(f"   Framework: {component.framework} {component.version}")
    print(f"   Runtime: {component.runtime} {component.runtime_version}")
    print(f"   Tier: {component.get_tier().value}")
    print(f"   Critical: {component.is_critical()}")
    print(f"   Replicas: {component.get_replicas()}")

    # Analyze impact
    print_subheader("Impact Analysis")
    impact = graph.analyze_impact("svc-business-logic")

    print(f"Directly affected: {len(impact.directly_affected)} components")
    for comp in impact.directly_affected:
        print(f"  * {comp.name} [{comp.get_tier().value}] - {comp.framework}")

    print(f"\nDomain impacts:")
    for domain, comps in impact.domain_impacts.items():
        print(f"  {domain}: {len(comps)} components")

    # Generate update plan
    print_subheader("Update Plan")
    plan = engine.generate_update_plan("svc-business-logic", "3.2.1")

    if plan.warnings:
        print("\n[WARNING]:")
        for warning in plan.warnings:
            print(f"   {warning}")

    print(f"\nAffected components: {len(plan.affected_components)}")
    print(f"Estimated downtime: {plan.estimated_downtime_minutes} minutes")

    print("\n[UPDATE SEQUENCE] (first 15 steps):")
    for step in plan.update_sequence[:15]:
        print(step)


def demo_scenario_2(architecture_file: str):
    """
    Scenario 2: Database Framework Major Version Upgrade
    PostgreSQL 15.2 → 16.1
    """
    print_header("SCENARIO 2: PostgreSQL Major Version Upgrade (15.2 -> 16.1)")
    print("[UPDATE] Database upgrade affects Data Access Layer and all services")
    print("         This demonstrates cross-tier impact propagation")

    # Load architecture
    architecture = ArchitectureParser.parse_yaml_file(architecture_file)
    graph = DependencyGraph(architecture)
    engine = UpdateEngine(architecture)

    # Get the database
    component = architecture.get_component("db-primary-postgres")
    print(f"\n[TARGET] Component:")
    print(f"   Name: {component.name}")
    print(f"   Framework: {component.framework} {component.version}")
    print(f"   Type: {component.type.value}")
    print(f"   Critical: {component.is_critical()}")

    # Show what depends on this database
    print_subheader("Database Dependents")
    dependents = graph.get_direct_dependents("db-primary-postgres")
    print(f"Components directly using this database: {len(dependents)}")
    for dep in dependents:
        tier = dep.get_tier()
        tier_str = f"[{tier.value}]" if tier else ""
        print(f"  * {dep.name} {tier_str} - {dep.framework} {dep.version}")

    # Analyze impact with new version
    print_subheader("Impact Analysis: 15.2 -> 16.1")
    impact = graph.analyze_impact("db-primary-postgres", "16.1")

    print(f"Directly affected: {len(impact.directly_affected)} components")
    print(f"Transitively affected: {len(impact.transitively_affected)} components")

    # Show tier-by-tier impact
    print("\nImpact by tier:")
    from src.models import Tier
    for tier in [Tier.DATA_ACCESS, Tier.APPLICATION, Tier.API_GATEWAY, Tier.PRESENTATION]:
        tier_components = [c for c in (impact.directly_affected | impact.transitively_affected)
                          if c.get_tier() == tier]
        if tier_components:
            print(f"  {tier.value}: {len(tier_components)} components")
            for comp in tier_components:
                print(f"    - {comp.name}")

    # Generate update plan
    print_subheader("Update Plan")
    plan = engine.generate_update_plan("db-primary-postgres", "16.1")

    if plan.warnings:
        print("[WARNING]:")
        for warning in plan.warnings:
            print(f"   {warning}")

    print(f"\nAffected components: {len(plan.affected_components)}")
    print(f"Estimated downtime: {plan.estimated_downtime_minutes} minutes")

    print("\n[TESTING REQUIREMENTS]:")
    for req in plan.testing_requirements[:10]:
        print(f"   * {req}")

    print("\n[UPDATE SEQUENCE] (first 20 steps):")
    for step in plan.update_sequence[:20]:
        print(step)


def demo_scenario_3(architecture_file: str):
    """
    Scenario 3: Spring Boot Framework Upgrade
    Cascading through 3-Tier Application
    """
    print_header("SCENARIO 3: Spring Boot Framework Upgrade (3.1.5 -> 3.2.1)")
    print("[UPDATE] Business logic service framework affects dependent services")
    print("         This demonstrates framework upgrade cascading effects")

    # Load architecture
    architecture = ArchitectureParser.parse_yaml_file(architecture_file)
    graph = DependencyGraph(architecture)
    engine = UpdateEngine(architecture)

    # Get the business logic service
    component = architecture.get_component("svc-business-logic")
    print(f"\n[TARGET] Component:")
    print(f"   Name: {component.name}")
    print(f"   Framework: {component.framework} {component.version}")
    print(f"   Tier: {component.get_tier().value}")

    # Show dependency chain
    print_subheader("Dependency Analysis")

    print("Direct dependencies:")
    deps = graph.get_direct_dependencies("svc-business-logic")
    for dep in deps:
        dep_type = None
        for d in component.dependencies:
            if d.id == dep.id:
                dep_type = d.type.value
                break
        print(f"  * {dep.name} [{dep_type}]")

    print("\nComponents that depend on this service:")
    dependents = graph.get_direct_dependents("svc-business-logic")
    for dep in dependents:
        print(f"  * {dep.name} [{dep.get_tier().value if dep.get_tier() else 'N/A'}]")

    # Analyze impact
    print_subheader("Impact Analysis: 3.1.5 -> 3.2.1")
    impact = graph.analyze_impact("svc-business-logic", "3.2.1")

    print(f"Directly affected: {len(impact.directly_affected)} components")
    for comp in impact.directly_affected:
        print(f"  * {comp.name} - {comp.framework}")

    print(f"\nDomain impacts:")
    for domain, comps in impact.domain_impacts.items():
        print(f"  {domain}: {', '.join(comps)}")

    # Check compatibility
    print_subheader("Version Compatibility Check")
    from src.version_resolver import VersionResolver
    is_breaking = VersionResolver.is_breaking_change("3.1.5", "3.2.1")
    print(f"Breaking change: {'Yes' if is_breaking else 'No'}")

    # Generate update plan
    print_subheader("Update Plan")
    plan = engine.generate_update_plan("svc-business-logic", "3.2.1")

    if plan.warnings:
        print("[WARNING]:")
        for warning in plan.warnings:
            print(f"   {warning}")

    if plan.breaking_changes:
        print("\n[BREAKING CHANGES]:")
        for change in plan.breaking_changes:
            print(f"   * {change}")

    print(f"\nAffected components: {len(plan.affected_components)}")
    print(f"Estimated downtime: {plan.estimated_downtime_minutes} minutes")

    print("\n[UPDATE SEQUENCE] (phases 1-3):")
    phase_count = 0
    for step in plan.update_sequence:
        print(step)
        if "PHASE" in step:
            phase_count += 1
            if phase_count >= 3:
                break

    print("\n[ROLLBACK PROCEDURE]:")
    for step in plan.rollback_procedure:
        print(f"   {step}")


def demo_architecture_overview(architecture_file: str):
    """Show overall architecture structure"""
    print_header("ARCHITECTURE OVERVIEW")

    # Load and validate
    architecture = ArchitectureParser.parse_yaml_file(architecture_file)

    print(f"[ARCHITECTURE] {architecture.name}")
    print(f"   Version: {architecture.version}")
    print(f"   Organization: {architecture.metadata.organization}")
    print(f"   Environment: {architecture.metadata.environment}")

    # Validate
    print("\n[VALIDATING] architecture...")
    errors = ArchitectureValidator.validate(architecture)
    if errors:
        print(f"[ERROR] Validation failed with {len(errors)} errors")
        for error in errors:
            print(f"   * {error}")
    else:
        print("[SUCCESS] Architecture is valid!")

    # Component statistics
    print_subheader("Component Statistics")

    domain_counts = {}
    for component in architecture.components.values():
        domain_counts[component.domain] = domain_counts.get(component.domain, 0) + 1

    print("Components by domain:")
    for domain, count in domain_counts.items():
        print(f"   {domain}: {count} components")

    print(f"\nTotal: {len(architecture.components)} components")

    # Show 3-tier structure
    print_subheader("3-Tier Architecture Structure")

    from src.models import Tier
    for tier in [Tier.PRESENTATION, Tier.API_GATEWAY, Tier.APPLICATION,
                 Tier.DATA_ACCESS, Tier.INFRASTRUCTURE]:
        components = architecture.get_components_by_tier(tier)
        if components:
            print(f"\n{tier.value.upper()} ({len(components)} components):")
            for comp in components:
                critical = "[CRITICAL] " if comp.is_critical() else ""
                print(f"   {critical}{comp.name} - {comp.framework} {comp.version}")

    # Dependency graph stats
    print_subheader("Dependency Graph Statistics")
    graph = DependencyGraph(architecture)

    # Find most depended-upon components
    dependency_counts = []
    for comp_id, component in architecture.components.items():
        dependents = graph.get_direct_dependents(comp_id)
        if dependents:
            dependency_counts.append((component, len(dependents)))

    dependency_counts.sort(key=lambda x: x[1], reverse=True)

    print("\nMost depended-upon components (top 5):")
    for component, count in dependency_counts[:5]:
        print(f"   {component.name}: {count} dependents")

    # Critical path
    critical_components = graph.get_critical_path()
    print(f"\nCritical components: {len(critical_components)}")
    for comp in critical_components[:5]:
        dependents = len(graph.get_transitive_dependents(comp.id))
        print(f"   * {comp.name} (affects {dependents} components)")


def main():
    """Run all demo scenarios"""
    architecture_file = "examples/enterprise-platform.yaml"

    print("\n" + "#" * 80)
    print("#" + " " * 78 + "#")
    print("#" + " " * 20 + "Enterprise Architecture-as-Code" + " " * 26 + "#")
    print("#" + " " * 25 + "System Demonstration" + " " * 33 + "#")
    print("#" + " " * 78 + "#")
    print("#" * 80)

    try:
        # Overview
        demo_architecture_overview(architecture_file)

        # Scenario 1: Java runtime update
        demo_scenario_1(architecture_file)

        # Scenario 2: PostgreSQL upgrade
        demo_scenario_2(architecture_file)

        # Scenario 3: Spring Boot upgrade
        demo_scenario_3(architecture_file)

        print_header("DEMONSTRATION COMPLETE")
        print("[SUCCESS] All scenarios executed successfully!")
        print("\nKey capabilities demonstrated:")
        print("   1. [X] Dependency resolution and graph analysis")
        print("   2. [X] Version constraint checking")
        print("   3. [X] Impact analysis across tiers and domains")
        print("   4. [X] Automated update plan generation")
        print("   5. [X] Cross-tier change propagation")
        print("   6. [X] Rollback procedure generation")
        print("   7. [X] Testing requirement identification")
        print("\n" + "#" * 80 + "\n")

    except Exception as e:
        print(f"\n[ERROR]: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
