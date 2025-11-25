"""
Architecture Parser and Validator
Parses YAML/JSON architecture definitions and validates them
"""

import yaml
from typing import Dict, List, Optional
from .models import (
    Architecture, Component, Dependency, ArchitectureMetadata,
    ComponentType, DependencyType
)


class ValidationError(Exception):
    """Raised when architecture validation fails"""
    pass


class ArchitectureParser:
    """Parses architecture definition from YAML/JSON"""

    @staticmethod
    def parse_yaml_file(file_path: str) -> Architecture:
        """Parse architecture from YAML file"""
        with open(file_path, 'r') as f:
            data = yaml.safe_load(f)

        return ArchitectureParser.parse_dict(data)

    @staticmethod
    def parse_dict(data: Dict) -> Architecture:
        """Parse architecture from dictionary"""
        arch_data = data.get('architecture', {})

        # Parse metadata
        metadata_data = arch_data.get('metadata', {})
        metadata = ArchitectureMetadata(
            organization=metadata_data.get('organization', ''),
            environment=metadata_data.get('environment', ''),
            created=metadata_data.get('created', ''),
            modified=metadata_data.get('modified', ''),
            owner=metadata_data.get('owner'),
            description=metadata_data.get('description')
        )

        # Create architecture
        architecture = Architecture(
            version=arch_data.get('version', '1.0.0'),
            name=arch_data.get('name', 'Unnamed Architecture'),
            metadata=metadata
        )

        # Parse domains and components
        domains = arch_data.get('domains', {})

        for domain_name, domain_data in domains.items():
            components_data = domain_data.get('components', [])

            for comp_data in components_data:
                component = ArchitectureParser._parse_component(comp_data, domain_name)
                architecture.components[component.id] = component

        return architecture

    @staticmethod
    def _parse_component(data: Dict, domain: str) -> Component:
        """Parse single component from data"""
        # Parse component type
        comp_type_str = data.get('type', '').replace('-', '_').upper()
        try:
            comp_type = ComponentType[comp_type_str]
        except KeyError:
            comp_type = ComponentType.MICROSERVICE  # Default

        # Parse dependencies
        dependencies = []
        for dep_data in data.get('dependencies', []):
            dependencies.append(ArchitectureParser._parse_dependency(dep_data))

        # Create component
        component = Component(
            id=data['id'],
            name=data['name'],
            type=comp_type,
            framework=data['framework'],
            version=data['version'],
            domain=domain,
            runtime=data.get('runtime'),
            runtime_version=data.get('runtime_version'),
            region=data.get('region'),
            configuration=data.get('configuration', {}),
            dependencies=dependencies,
            metadata=data.get('metadata', {})
        )

        return component

    @staticmethod
    def _parse_dependency(data: Dict) -> Dependency:
        """Parse dependency from data"""
        dep_type_str = data.get('type', 'hard').replace('-', '_').upper()
        try:
            dep_type = DependencyType[dep_type_str]
        except KeyError:
            dep_type = DependencyType.HARD  # Default

        return Dependency(
            id=data['id'],
            type=dep_type,
            constraint=data.get('constraint'),
            criticality=data.get('criticality', 'normal')
        )


class ArchitectureValidator:
    """Validates architecture definitions"""

    @staticmethod
    def validate(architecture: Architecture) -> List[str]:
        """
        Validate architecture and return list of validation errors

        Returns:
            List of error messages (empty if valid)
        """
        errors = []

        # Validate all component IDs are unique
        component_ids = set()
        for comp_id in architecture.components.keys():
            if comp_id in component_ids:
                errors.append(f"Duplicate component ID: {comp_id}")
            component_ids.add(comp_id)

        # Validate all dependencies reference existing components
        for component in architecture.components.values():
            for dep in component.dependencies:
                if dep.id not in architecture.components:
                    errors.append(
                        f"Component {component.id} depends on non-existent component {dep.id}"
                    )

        # Check for circular dependencies
        errors.extend(ArchitectureValidator._check_circular_dependencies(architecture))

        # Validate component-specific rules
        errors.extend(ArchitectureValidator._validate_component_rules(architecture))

        return errors

    @staticmethod
    def _check_circular_dependencies(architecture: Architecture) -> List[str]:
        """Check for circular dependencies"""
        from .dependency_graph import DependencyGraph

        errors = []
        graph = DependencyGraph(architecture)
        cycles = graph.detect_cycles()

        for cycle in cycles:
            cycle_str = " -> ".join(cycle)
            errors.append(f"Circular dependency detected: {cycle_str}")

        return errors

    @staticmethod
    def _validate_component_rules(architecture: Architecture) -> List[str]:
        """Validate domain-specific component rules"""
        errors = []

        for component in architecture.components.values():
            # Infrastructure components should be deployment targets
            if component.domain == 'infrastructure':
                # Check if other components reference it with deployment type
                from .dependency_graph import DependencyGraph
                graph = DependencyGraph(architecture)
                dependents = graph.get_direct_dependents(component.id)

                # Verify at least some dependents use it for deployment
                has_deployment_dependent = False
                for dependent in dependents:
                    for dep in dependent.dependencies:
                        if dep.id == component.id and dep.type == DependencyType.DEPLOYMENT:
                            has_deployment_dependent = True
                            break

                if not has_deployment_dependent and dependents:
                    # Warning, not error
                    pass

            # API Gateway should route to backend services
            if component.type == ComponentType.API_GATEWAY:
                has_backend_routing = any(
                    dep.type == DependencyType.BACKEND_ROUTING
                    for dep in component.dependencies
                )
                if not has_backend_routing:
                    errors.append(
                        f"API Gateway {component.id} should have backend-routing dependencies"
                    )

            # Frontend applications should depend on API Gateway
            if component.type in [ComponentType.FRONTEND_APPLICATION, ComponentType.MOBILE_APPLICATION]:
                has_api_gateway = any(
                    architecture.get_component(dep.id).type == ComponentType.API_GATEWAY
                    for dep in component.dependencies
                    if architecture.get_component(dep.id)
                )
                if not has_api_gateway:
                    errors.append(
                        f"Frontend {component.id} should depend on an API Gateway"
                    )

        return errors

    @staticmethod
    def validate_and_raise(architecture: Architecture):
        """Validate and raise exception if invalid"""
        errors = ArchitectureValidator.validate(architecture)
        if errors:
            raise ValidationError("\n".join(errors))
