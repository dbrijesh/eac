"""
Dependency Graph Builder and Analyzer
Builds dependency graph, detects cycles, finds transitive dependencies
"""

from typing import Dict, Set, List, Optional
from collections import deque, defaultdict
from .models import Component, Architecture, Dependency, DependencyType, ImpactAnalysis
from .version_resolver import VersionResolver


class DependencyGraph:
    """Builds and analyzes component dependency graph"""

    def __init__(self, architecture: Architecture):
        self.architecture = architecture
        self.adjacency_list: Dict[str, Set[str]] = defaultdict(set)
        self.reverse_adjacency_list: Dict[str, Set[str]] = defaultdict(set)
        self.dependency_details: Dict[tuple, Dependency] = {}
        self._build_graph()

    def _build_graph(self):
        """Build adjacency lists from architecture"""
        for component_id, component in self.architecture.components.items():
            for dep in component.dependencies:
                # Forward edge: component -> dependency
                self.adjacency_list[component_id].add(dep.id)

                # Reverse edge: dependency -> component (who depends on it)
                self.reverse_adjacency_list[dep.id].add(component_id)

                # Store dependency details
                self.dependency_details[(component_id, dep.id)] = dep

    def get_direct_dependencies(self, component_id: str) -> Set[Component]:
        """Get components that this component directly depends on"""
        dependencies = set()
        for dep_id in self.adjacency_list.get(component_id, set()):
            dep_component = self.architecture.get_component(dep_id)
            if dep_component:
                dependencies.add(dep_component)
        return dependencies

    def get_direct_dependents(self, component_id: str) -> Set[Component]:
        """Get components that directly depend on this component"""
        dependents = set()
        for dependent_id in self.reverse_adjacency_list.get(component_id, set()):
            dependent = self.architecture.get_component(dependent_id)
            if dependent:
                dependents.add(dependent)
        return dependents

    def get_transitive_dependencies(self, component_id: str) -> Set[Component]:
        """Get all transitive dependencies (DFS)"""
        visited = set()
        dependencies = set()

        def dfs(current_id: str):
            if current_id in visited:
                return
            visited.add(current_id)

            for dep_id in self.adjacency_list.get(current_id, set()):
                dep_component = self.architecture.get_component(dep_id)
                if dep_component:
                    dependencies.add(dep_component)
                    dfs(dep_id)

        dfs(component_id)
        return dependencies

    def get_transitive_dependents(self, component_id: str) -> Set[Component]:
        """Get all components that transitively depend on this component (BFS)"""
        visited = set()
        dependents = set()
        queue = deque([component_id])

        while queue:
            current_id = queue.popleft()
            if current_id in visited:
                continue
            visited.add(current_id)

            for dependent_id in self.reverse_adjacency_list.get(current_id, set()):
                if dependent_id not in visited:
                    dependent = self.architecture.get_component(dependent_id)
                    if dependent:
                        dependents.add(dependent)
                        queue.append(dependent_id)

        return dependents

    def get_dependency_type(self, from_id: str, to_id: str) -> Optional[DependencyType]:
        """Get the type of dependency between two components"""
        dep = self.dependency_details.get((from_id, to_id))
        return dep.type if dep else None

    def detect_cycles(self) -> List[List[str]]:
        """Detect circular dependencies"""
        cycles = []
        visited = set()
        rec_stack = set()

        def dfs(node: str, path: List[str]) -> bool:
            visited.add(node)
            rec_stack.add(node)
            path.append(node)

            for neighbor in self.adjacency_list.get(node, set()):
                if neighbor not in visited:
                    if dfs(neighbor, path):
                        return True
                elif neighbor in rec_stack:
                    # Found cycle
                    cycle_start = path.index(neighbor)
                    cycles.append(path[cycle_start:] + [neighbor])
                    return True

            path.pop()
            rec_stack.remove(node)
            return False

        for component_id in self.architecture.components.keys():
            if component_id not in visited:
                dfs(component_id, [])

        return cycles

    def get_topological_order(self) -> List[Component]:
        """Get components in topological order (dependencies first)"""
        in_degree = defaultdict(int)
        queue = deque()

        # Calculate in-degrees
        for component_id in self.architecture.components.keys():
            in_degree[component_id] = len(self.reverse_adjacency_list.get(component_id, set()))
            if in_degree[component_id] == 0:
                queue.append(component_id)

        result = []
        while queue:
            component_id = queue.popleft()
            component = self.architecture.get_component(component_id)
            if component:
                result.append(component)

            for dependent_id in self.reverse_adjacency_list.get(component_id, set()):
                in_degree[dependent_id] -= 1
                if in_degree[dependent_id] == 0:
                    queue.append(dependent_id)

        # If result doesn't contain all components, there's a cycle
        if len(result) != len(self.architecture.components):
            return []  # Cycle detected

        return result

    def analyze_impact(
        self,
        component_id: str,
        new_version: Optional[str] = None
    ) -> ImpactAnalysis:
        """Analyze impact of changing a component"""
        component = self.architecture.get_component(component_id)
        if not component:
            raise ValueError(f"Component {component_id} not found")

        analysis = ImpactAnalysis(changed_component=component)

        # Get directly affected components
        analysis.directly_affected = self.get_direct_dependents(component_id)

        # Get transitively affected components
        analysis.transitively_affected = self.get_transitive_dependents(component_id)

        # Remove directly affected from transitively affected
        analysis.transitively_affected -= analysis.directly_affected

        # Check version compatibility if new version provided
        if new_version:
            old_version = component.version

            # Check for breaking changes
            if VersionResolver.is_breaking_change(old_version, new_version):
                analysis.breaking_changes.append(
                    f"Major version change: {old_version} -> {new_version}"
                )

            # Check each dependent's constraints
            for dependent in analysis.directly_affected:
                # Find the dependency constraint
                for dep in dependent.dependencies:
                    if dep.id == component_id and dep.constraint:
                        is_compatible, reason = VersionResolver.check_compatibility(
                            dependent.version,
                            new_version,
                            dep.constraint
                        )
                        if not is_compatible:
                            analysis.compatibility_issues.append(
                                f"{dependent.name} ({dependent.id}): {reason}"
                            )

        # Analyze domain impacts
        affected_domains = set()
        for comp in analysis.directly_affected | analysis.transitively_affected:
            affected_domains.add(comp.domain)

        for domain in affected_domains:
            domain_components = [
                c.name for c in (analysis.directly_affected | analysis.transitively_affected)
                if c.domain == domain
            ]
            analysis.domain_impacts[domain] = domain_components

        return analysis

    def get_dependency_chain(
        self,
        from_component_id: str,
        to_component_id: str
    ) -> Optional[List[str]]:
        """Find dependency chain from one component to another (BFS)"""
        if from_component_id == to_component_id:
            return [from_component_id]

        visited = set()
        queue = deque([(from_component_id, [from_component_id])])

        while queue:
            current_id, path = queue.popleft()

            if current_id in visited:
                continue
            visited.add(current_id)

            for dep_id in self.adjacency_list.get(current_id, set()):
                if dep_id == to_component_id:
                    return path + [dep_id]

                if dep_id not in visited:
                    queue.append((dep_id, path + [dep_id]))

        return None  # No path found

    def get_critical_path(self) -> List[Component]:
        """Identify critical path (components marked as critical)"""
        critical_components = [
            comp for comp in self.architecture.components.values()
            if comp.is_critical()
        ]

        # Sort by number of dependents (most dependents first)
        critical_components.sort(
            key=lambda c: len(self.get_transitive_dependents(c.id)),
            reverse=True
        )

        return critical_components

    def get_update_order(self, component_ids: List[str]) -> List[str]:
        """Get optimal order to update components (dependencies first)"""
        # Create subgraph with only specified components
        subgraph_in_degree = {}
        subgraph_adj = defaultdict(set)

        component_set = set(component_ids)

        for comp_id in component_ids:
            subgraph_in_degree[comp_id] = 0

        # Build subgraph
        for comp_id in component_ids:
            for dep_id in self.adjacency_list.get(comp_id, set()):
                if dep_id in component_set:
                    subgraph_adj[dep_id].add(comp_id)
                    subgraph_in_degree[comp_id] += 1

        # Topological sort
        queue = deque([cid for cid, degree in subgraph_in_degree.items() if degree == 0])
        result = []

        while queue:
            comp_id = queue.popleft()
            result.append(comp_id)

            for dependent_id in subgraph_adj.get(comp_id, set()):
                subgraph_in_degree[dependent_id] -= 1
                if subgraph_in_degree[dependent_id] == 0:
                    queue.append(dependent_id)

        return result
