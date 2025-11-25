"""
Enterprise Architecture-as-Code CLI
Command-line interface for EAaC system
"""

import sys
import argparse
from typing import Optional
from .parser import ArchitectureParser, ArchitectureValidator
from .dependency_graph import DependencyGraph
from .update_engine import UpdateEngine
from .models import Architecture, Tier


class EAaCCLI:
    """CLI for Enterprise Architecture-as-Code"""

    def __init__(self, architecture_file: str):
        self.architecture = ArchitectureParser.parse_yaml_file(architecture_file)
        self.graph = DependencyGraph(self.architecture)
        self.engine = UpdateEngine(self.architecture)

    def validate(self):
        """Validate architecture"""
        print("🔍 Validating architecture...")
        errors = ArchitectureValidator.validate(self.architecture)

        if errors:
            print(f"❌ Validation failed with {len(errors)} errors:\n")
            for error in errors:
                print(f"  • {error}")
            return False
        else:
            print("✅ Architecture is valid!")
            return True

    def show_summary(self):
        """Show architecture summary"""
        print(f"\n📋 Architecture: {self.architecture.name}")
        print(f"   Version: {self.architecture.version}")
        print(f"   Organization: {self.architecture.metadata.organization}")
        print(f"   Environment: {self.architecture.metadata.environment}\n")

        # Count by domain
        domain_counts = {}
        for component in self.architecture.components.values():
            domain_counts[component.domain] = domain_counts.get(component.domain, 0) + 1

        print("📦 Components by domain:")
        for domain, count in domain_counts.items():
            print(f"   {domain}: {count} components")

        print(f"\n   Total: {len(self.architecture.components)} components")

    def show_component(self, component_id: str):
        """Show detailed component information"""
        component = self.architecture.get_component(component_id)
        if not component:
            print(f"❌ Component {component_id} not found")
            return

        print(f"\n🔧 Component: {component.name}")
        print(f"   ID: {component.id}")
        print(f"   Type: {component.type.value}")
        print(f"   Framework: {component.framework} {component.version}")

        if component.runtime:
            print(f"   Runtime: {component.runtime} {component.runtime_version}")

        tier = component.get_tier()
        if tier:
            print(f"   Tier: {tier.value}")

        print(f"   Domain: {component.domain}")

        if component.is_critical():
            print(f"   ⚠️  CRITICAL COMPONENT")

        if component.is_stateless():
            print(f"   Stateless: Yes")

        replicas = component.get_replicas()
        if replicas > 1:
            print(f"   Replicas: {replicas}")

        # Dependencies
        if component.dependencies:
            print(f"\n   Dependencies ({len(component.dependencies)}):")
            for dep in component.dependencies:
                dep_comp = self.architecture.get_component(dep.id)
                if dep_comp:
                    constraint = f" ({dep.constraint})" if dep.constraint else ""
                    print(f"     • [{dep.type.value}] {dep_comp.name}{constraint}")

        # Dependents
        dependents = self.graph.get_direct_dependents(component_id)
        if dependents:
            print(f"\n   Dependents ({len(dependents)}):")
            for dep_comp in dependents:
                print(f"     • {dep_comp.name} ({dep_comp.id})")

    def analyze_impact(self, component_id: str, new_version: Optional[str] = None):
        """Analyze impact of changing a component"""
        component = self.architecture.get_component(component_id)
        if not component:
            print(f"❌ Component {component_id} not found")
            return

        print(f"\n🔍 Impact Analysis: {component.name}")
        if new_version:
            print(f"   Version change: {component.version} → {new_version}")

        impact = self.graph.analyze_impact(component_id, new_version)

        # Direct impact
        if impact.directly_affected:
            print(f"\n   Directly affected ({len(impact.directly_affected)} components):")
            for comp in impact.directly_affected:
                tier = comp.get_tier()
                tier_str = f" [{tier.value}]" if tier else ""
                print(f"     • {comp.name}{tier_str}")

        # Transitive impact
        if impact.transitively_affected:
            print(f"\n   Transitively affected ({len(impact.transitively_affected)} components):")
            for comp in impact.transitively_affected:
                tier = comp.get_tier()
                tier_str = f" [{tier.value}]" if tier else ""
                print(f"     • {comp.name}{tier_str}")

        # Domain impacts
        if impact.domain_impacts:
            print(f"\n   Domain impacts:")
            for domain, comps in impact.domain_impacts.items():
                print(f"     {domain}: {len(comps)} components")

        # Breaking changes
        if impact.breaking_changes:
            print(f"\n   ⚠️  Breaking changes:")
            for change in impact.breaking_changes:
                print(f"     • {change}")

        # Compatibility issues
        if impact.compatibility_issues:
            print(f"\n   ❌ Compatibility issues:")
            for issue in impact.compatibility_issues:
                print(f"     • {issue}")

    def generate_update_plan(self, component_id: str, target_version: str):
        """Generate update plan"""
        component = self.architecture.get_component(component_id)
        if not component:
            print(f"❌ Component {component_id} not found")
            return

        print(f"\n📝 Generating update plan...")
        print(f"   Component: {component.name}")
        print(f"   Current version: {component.version}")
        print(f"   Target version: {target_version}")

        plan = self.engine.generate_update_plan(component_id, target_version)

        # Warnings
        if plan.warnings:
            print(f"\n⚠️  Warnings:")
            for warning in plan.warnings:
                print(f"   {warning}")

        # Breaking changes
        if plan.breaking_changes:
            print(f"\n❌ Breaking changes:")
            for change in plan.breaking_changes:
                print(f"   • {change}")

        # Affected components
        if plan.affected_components:
            print(f"\n📦 Affected components ({len(plan.affected_components)}):")
            for comp in plan.affected_components[:10]:  # Show first 10
                print(f"   • {comp.name} ({comp.framework} {comp.version})")
            if len(plan.affected_components) > 10:
                print(f"   ... and {len(plan.affected_components) - 10} more")

        # Downtime estimate
        if plan.estimated_downtime_minutes > 0:
            print(f"\n⏱️  Estimated downtime: {plan.estimated_downtime_minutes} minutes")
        else:
            print(f"\n✅ Zero-downtime deployment possible")

        # Update sequence
        print(f"\n📋 Update Sequence:")
        print("=" * 60)
        for step in plan.update_sequence:
            print(step)

        # Testing requirements
        if plan.testing_requirements:
            print(f"\n🧪 Testing Requirements:")
            for req in plan.testing_requirements:
                print(f"   • {req}")

        # Rollback procedure
        if plan.rollback_procedure:
            print(f"\n🔄 Rollback Procedure:")
            for step in plan.rollback_procedure:
                print(f"   {step}")

    def list_components(self, tier: Optional[str] = None, domain: Optional[str] = None):
        """List components"""
        components = list(self.architecture.components.values())

        if tier:
            try:
                tier_enum = Tier(tier)
                components = [c for c in components if c.get_tier() == tier_enum]
            except ValueError:
                print(f"❌ Invalid tier: {tier}")
                return

        if domain:
            components = [c for c in components if c.domain == domain]

        if not components:
            print("No components found")
            return

        print(f"\n📦 Components ({len(components)}):")
        print("=" * 80)

        for component in components:
            tier_str = f"[{component.get_tier().value}]" if component.get_tier() else ""
            critical = "⚠️ " if component.is_critical() else ""
            print(f"{critical}{component.name:40} {component.framework:20} {component.version:10} {tier_str}")

    def show_dependencies(self, component_id: str):
        """Show dependency tree"""
        component = self.architecture.get_component(component_id)
        if not component:
            print(f"❌ Component {component_id} not found")
            return

        print(f"\n🌲 Dependency Tree: {component.name}")
        self._print_dependency_tree(component_id, set(), "")

    def _print_dependency_tree(self, component_id: str, visited: set, prefix: str):
        """Recursively print dependency tree"""
        if component_id in visited:
            return

        visited.add(component_id)
        component = self.architecture.get_component(component_id)

        if not component:
            return

        dependencies = self.graph.get_direct_dependencies(component_id)

        for idx, dep in enumerate(dependencies):
            is_last = idx == len(dependencies) - 1
            branch = "└── " if is_last else "├── "
            print(f"{prefix}{branch}{dep.name} ({dep.framework} {dep.version})")

            extension = "    " if is_last else "│   "
            self._print_dependency_tree(dep.id, visited, prefix + extension)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Enterprise Architecture-as-Code CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument(
        'architecture_file',
        help='Path to architecture YAML file'
    )

    subparsers = parser.add_subparsers(dest='command', help='Commands')

    # Validate command
    subparsers.add_parser('validate', help='Validate architecture')

    # Summary command
    subparsers.add_parser('summary', help='Show architecture summary')

    # List command
    list_parser = subparsers.add_parser('list', help='List components')
    list_parser.add_argument('--tier', help='Filter by tier')
    list_parser.add_argument('--domain', help='Filter by domain')

    # Show command
    show_parser = subparsers.add_parser('show', help='Show component details')
    show_parser.add_argument('component_id', help='Component ID')

    # Impact command
    impact_parser = subparsers.add_parser('impact', help='Analyze impact')
    impact_parser.add_argument('component_id', help='Component ID')
    impact_parser.add_argument('--version', help='New version to analyze')

    # Update command
    update_parser = subparsers.add_parser('update', help='Generate update plan')
    update_parser.add_argument('component_id', help='Component ID')
    update_parser.add_argument('version', help='Target version')

    # Dependencies command
    deps_parser = subparsers.add_parser('deps', help='Show dependency tree')
    deps_parser.add_argument('component_id', help='Component ID')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    try:
        cli = EAaCCLI(args.architecture_file)

        if args.command == 'validate':
            cli.validate()

        elif args.command == 'summary':
            cli.validate()
            cli.show_summary()

        elif args.command == 'list':
            cli.list_components(tier=args.tier, domain=args.domain)

        elif args.command == 'show':
            cli.show_component(args.component_id)

        elif args.command == 'impact':
            cli.analyze_impact(args.component_id, args.version)

        elif args.command == 'update':
            cli.generate_update_plan(args.component_id, args.version)

        elif args.command == 'deps':
            cli.show_dependencies(args.component_id)

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
