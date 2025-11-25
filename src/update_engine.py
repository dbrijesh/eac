"""
Update Propagation Engine
Generates update plans and propagates changes across architecture
"""

from typing import List, Set, Dict, Optional
from .models import (
    Component, Architecture, UpdatePlan, DependencyType, Tier
)
from .dependency_graph import DependencyGraph
from .version_resolver import VersionResolver, Version


class UpdateEngine:
    """Generates update plans and propagates changes"""

    def __init__(self, architecture: Architecture):
        self.architecture = architecture
        self.graph = DependencyGraph(architecture)
        self.version_resolver = VersionResolver()

    def generate_update_plan(
        self,
        component_id: str,
        target_version: str
    ) -> UpdatePlan:
        """Generate comprehensive update plan for component version change"""
        component = self.architecture.get_component(component_id)
        if not component:
            raise ValueError(f"Component {component_id} not found")

        plan = UpdatePlan(
            target_component=component,
            target_version=target_version
        )

        # Analyze impact
        impact = self.graph.analyze_impact(component_id, target_version)

        # Add affected components
        plan.affected_components = list(impact.directly_affected | impact.transitively_affected)

        # Check for breaking changes
        if self.version_resolver.is_breaking_change(component.version, target_version):
            plan.breaking_changes.append(
                f"Major version upgrade: {component.version} -> {target_version}"
            )

        # Add compatibility issues
        plan.breaking_changes.extend(impact.compatibility_issues)

        # Generate update sequence
        plan.update_sequence = self._generate_update_sequence(
            component_id,
            target_version,
            impact
        )

        # Generate rollback procedure
        plan.rollback_procedure = self._generate_rollback_procedure(
            component,
            plan.affected_components
        )

        # Generate testing requirements
        plan.testing_requirements = self._generate_testing_requirements(
            component,
            plan.affected_components,
            impact
        )

        # Estimate downtime
        plan.estimated_downtime_minutes = self._estimate_downtime(
            component,
            plan.affected_components
        )

        # Add warnings
        plan.warnings = self._generate_warnings(component, impact)

        return plan

    def _generate_update_sequence(
        self,
        component_id: str,
        target_version: str,
        impact
    ) -> List[str]:
        """Generate ordered sequence of update steps"""
        sequence = []
        component = self.architecture.get_component(component_id)

        # Phase 1: Preparation
        sequence.append("=== PHASE 1: PREPARATION ===")
        sequence.append(f"1. Review change log: {component.framework} {component.version} -> {target_version}")
        sequence.append(f"2. Backup current configuration for {component.name}")

        # Check runtime version requirements
        if component.runtime:
            sequence.append(f"3. Verify {component.runtime} {component.runtime_version} compatibility")

        # Check dependencies
        dependencies = self.graph.get_direct_dependencies(component_id)
        if dependencies:
            sequence.append(f"4. Verify compatibility with {len(dependencies)} dependencies")

        # Phase 2: Update target component
        sequence.append("\n=== PHASE 2: UPDATE TARGET COMPONENT ===")
        sequence.append(f"1. Update {component.name} configuration")

        tier = component.get_tier()
        if tier:
            sequence.append(f"   Tier: {tier.value}")

        if component.type.value == "microservice":
            sequence.append(f"2. Update build configuration ({component.configuration.get('build_tool', 'N/A')})")
            sequence.append(f"3. Update dependencies in package manifest")
            sequence.append(f"4. Run build and unit tests")

        replicas = component.get_replicas()
        if replicas > 1:
            sequence.append(f"5. Deploy using rolling update strategy ({replicas} replicas)")
        else:
            sequence.append(f"5. Deploy updated component")

        sequence.append(f"6. Verify {component.name} starts successfully")
        sequence.append(f"7. Run smoke tests")

        # Phase 3: Update affected components
        if impact.directly_affected:
            sequence.append("\n=== PHASE 3: UPDATE AFFECTED COMPONENTS ===")

            # Get update order (dependencies first)
            affected_ids = [c.id for c in impact.directly_affected]
            update_order = self.graph.get_update_order(affected_ids)

            for idx, comp_id in enumerate(update_order, 1):
                comp = self.architecture.get_component(comp_id)
                if comp:
                    sequence.append(f"{idx}. Update {comp.name} ({comp.id})")
                    sequence.append(f"   - Verify compatibility with {component.name} {target_version}")
                    sequence.append(f"   - Rebuild/redeploy if necessary")
                    sequence.append(f"   - Run integration tests")

        # Phase 4: Validation
        sequence.append("\n=== PHASE 4: VALIDATION ===")
        sequence.append("1. Run full integration test suite")
        sequence.append("2. Verify all services are healthy")
        sequence.append("3. Check monitoring dashboards for anomalies")
        sequence.append("4. Validate performance metrics")

        if component.is_critical():
            sequence.append("5. CRITICAL COMPONENT - Extra validation required")
            sequence.append("   - Load testing")
            sequence.append("   - Failover testing")

        # Phase 5: Post-deployment
        sequence.append("\n=== PHASE 5: POST-DEPLOYMENT ===")
        sequence.append("1. Monitor for 24 hours")
        sequence.append("2. Review error logs")
        sequence.append("3. Update documentation")
        sequence.append("4. Mark deployment as complete")

        return sequence

    def _generate_rollback_procedure(
        self,
        component: Component,
        affected_components: List[Component]
    ) -> List[str]:
        """Generate rollback procedure"""
        procedure = []

        procedure.append("=== ROLLBACK PROCEDURE ===")
        procedure.append(f"1. Revert {component.name} to version {component.version}")

        replicas = component.get_replicas()
        if replicas > 1:
            procedure.append(f"2. Perform rolling rollback ({replicas} replicas)")
        else:
            procedure.append(f"2. Redeploy previous version")

        procedure.append(f"3. Verify {component.name} functionality")

        if affected_components:
            procedure.append("4. Rollback affected components if updated:")
            for comp in affected_components:
                procedure.append(f"   - {comp.name}: revert to {comp.version}")

        procedure.append("5. Restore configuration from backup")
        procedure.append("6. Run smoke tests")
        procedure.append("7. Monitor for stability")

        return procedure

    def _generate_testing_requirements(
        self,
        component: Component,
        affected_components: List[Component],
        impact
    ) -> List[str]:
        """Generate testing requirements"""
        requirements = []

        # Unit tests
        requirements.append(f"Unit Tests: {component.name}")

        # Integration tests
        if affected_components:
            requirements.append(f"Integration Tests: {len(affected_components)} affected components")
            for comp in affected_components:
                requirements.append(f"  - {comp.name}")

        # Domain-specific tests
        for domain, comps in impact.domain_impacts.items():
            requirements.append(f"{domain.capitalize()} Domain Tests: {len(comps)} components")

        # Tier-specific tests
        tier = component.get_tier()
        if tier == Tier.DATA_ACCESS:
            requirements.append("Database connection pool tests")
            requirements.append("Query performance tests")
            requirements.append("Transaction integrity tests")
        elif tier == Tier.APPLICATION:
            requirements.append("Business logic tests")
            requirements.append("API contract tests")
            requirements.append("Service mesh tests")
        elif tier == Tier.API_GATEWAY:
            requirements.append("Routing tests")
            requirements.append("Rate limiting tests")
            requirements.append("Authentication/authorization tests")
        elif tier == Tier.PRESENTATION:
            requirements.append("UI functionality tests")
            requirements.append("API integration tests")
            requirements.append("Cross-browser/device tests")

        # Critical component tests
        if component.is_critical():
            requirements.append("Load/stress testing (CRITICAL COMPONENT)")
            requirements.append("Failover testing")
            requirements.append("Performance benchmarking")

        return requirements

    def _estimate_downtime(
        self,
        component: Component,
        affected_components: List[Component]
    ) -> int:
        """Estimate downtime in minutes"""
        downtime = 0

        # Stateless services with replicas have zero downtime
        if component.is_stateless() and component.get_replicas() > 1:
            downtime = 0
        else:
            # Base deployment time
            downtime = 5

        # Add time for affected components
        for comp in affected_components:
            if not comp.is_stateless() or comp.get_replicas() <= 1:
                downtime += 2

        # Critical components need more time
        if component.is_critical():
            downtime += 10

        return downtime

    def _generate_warnings(
        self,
        component: Component,
        impact
    ) -> List[str]:
        """Generate warnings about the update"""
        warnings = []

        # Breaking changes
        if impact.breaking_changes:
            warnings.append(f"⚠️  {len(impact.breaking_changes)} breaking changes identified")

        # Critical component
        if component.is_critical():
            warnings.append("⚠️  CRITICAL COMPONENT - Extra caution required")

        # Many affected components
        affected_count = len(impact.directly_affected | impact.transitively_affected)
        if affected_count > 5:
            warnings.append(f"⚠️  Large blast radius: {affected_count} components affected")

        # Multiple domains affected
        if len(impact.domain_impacts) > 2:
            warnings.append(f"⚠️  Cross-domain impact: {len(impact.domain_impacts)} domains affected")

        # Stateful component
        if not component.is_stateless():
            warnings.append("⚠️  Stateful component - data migration may be required")

        return warnings

    def propagate_update(
        self,
        component_id: str,
        target_version: str,
        auto_update: bool = False
    ) -> Dict[str, str]:
        """
        Propagate update to dependent components

        Returns: Dict mapping component_id to suggested new version
        """
        propagated_updates = {}
        component = self.architecture.get_component(component_id)

        if not component:
            return propagated_updates

        # Get all dependents
        dependents = self.graph.get_direct_dependents(component_id)

        for dependent in dependents:
            # Check if dependent needs updating
            needs_update = False
            suggested_version = dependent.version

            # Find dependency relationship
            for dep in dependent.dependencies:
                if dep.id == component_id and dep.constraint:
                    # Check if current dependent version is compatible
                    is_compatible, _ = self.version_resolver.check_compatibility(
                        dependent.version,
                        target_version,
                        dep.constraint
                    )

                    if not is_compatible:
                        needs_update = True
                        # Suggest compatible version
                        suggested = self.version_resolver.suggest_compatible_version(
                            dependent.version,
                            dep.constraint
                        )
                        if suggested:
                            suggested_version = suggested

            if needs_update:
                propagated_updates[dependent.id] = suggested_version

        return propagated_updates
