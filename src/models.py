"""
Enterprise Architecture-as-Code Models
Core data models for components, dependencies, and architecture
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set
from enum import Enum


class DependencyType(Enum):
    """Types of dependencies between components"""
    HARD = "hard"  # Required - component cannot function without it
    SOFT = "soft"  # Optional - reduced functionality
    DEPLOYMENT = "deployment"  # Deployment target
    MONITORING = "monitoring"  # Observability
    CONFIGURATION = "configuration"  # Config source
    BACKEND_ROUTING = "backend-routing"  # API Gateway routing
    AUTHENTICATION = "authentication"  # Auth provider
    LOGGING = "logging"  # Logging target
    TRACING = "tracing"  # Distributed tracing
    CACHING = "caching"  # Cache dependency
    EVENT_STREAMING = "event-streaming"  # Message queue/streaming
    QUERY_CACHE = "query-cache"  # Query caching
    CONFIG_PROVIDER = "config-provider"  # Provides configuration


class ComponentType(Enum):
    """Types of architectural components"""
    # Infrastructure
    COMPUTE = "compute"
    CONTAINER_ORCHESTRATION = "container-orchestration"
    NETWORKING = "networking"
    STORAGE = "storage"
    LOAD_BALANCER = "load-balancer"

    # Application
    MICROSERVICE = "microservice"
    API_GATEWAY = "api-gateway"
    FRONTEND_APPLICATION = "frontend-application"
    MOBILE_APPLICATION = "mobile-application"
    DATA_ACCESS_SERVICE = "data-access-service"
    INFRASTRUCTURE_SERVICE = "infrastructure-service"

    # Data
    RELATIONAL_DATABASE = "relational-database"
    NOSQL_DATABASE = "nosql-database"
    MESSAGE_QUEUE = "message-queue"
    CACHE = "cache"
    DATA_WAREHOUSE = "data-warehouse"

    # Security
    IDENTITY_PROVIDER = "identity-provider"
    API_SECURITY = "api-security"
    SECRETS_MANAGER = "secrets-manager"

    # Observability
    METRICS_COLLECTOR = "metrics-collector"
    LOG_AGGREGATOR = "log-aggregator"
    DISTRIBUTED_TRACING = "distributed-tracing"
    APM = "apm"

    # Workflow
    CICD_PLATFORM = "cicd-platform"
    ORCHESTRATION = "orchestration"


class Tier(Enum):
    """3-Tier architecture tiers"""
    PRESENTATION = "presentation"
    API_GATEWAY = "api-gateway"
    APPLICATION = "application"
    DATA_ACCESS = "data-access"
    INFRASTRUCTURE = "infrastructure"


@dataclass
class Dependency:
    """Represents a dependency relationship"""
    id: str
    type: DependencyType
    constraint: Optional[str] = None
    criticality: str = "normal"  # low, normal, high, critical

    def __hash__(self):
        return hash(self.id)


@dataclass
class Component:
    """Represents an architectural component"""
    id: str
    name: str
    type: ComponentType
    framework: str
    version: str
    domain: str
    runtime: Optional[str] = None
    runtime_version: Optional[str] = None
    region: Optional[str] = None
    configuration: Dict = field(default_factory=dict)
    dependencies: List[Dependency] = field(default_factory=list)
    metadata: Dict = field(default_factory=dict)

    def get_tier(self) -> Optional[Tier]:
        """Get the tier this component belongs to"""
        tier_str = self.metadata.get("tier")
        if tier_str:
            try:
                return Tier(tier_str)
            except ValueError:
                return None
        return None

    def is_critical(self) -> bool:
        """Check if component is marked as critical"""
        return self.metadata.get("critical", False)

    def is_stateless(self) -> bool:
        """Check if component is stateless"""
        return self.metadata.get("stateless", False)

    def get_replicas(self) -> int:
        """Get number of replicas configured"""
        return self.configuration.get("replicas", 1)

    def __hash__(self):
        return hash(self.id)

    def __eq__(self, other):
        if isinstance(other, Component):
            return self.id == other.id
        return False


@dataclass
class ArchitectureMetadata:
    """Metadata about the architecture"""
    organization: str
    environment: str
    created: str
    modified: str
    owner: Optional[str] = None
    description: Optional[str] = None


@dataclass
class Architecture:
    """Complete enterprise architecture definition"""
    version: str
    name: str
    metadata: ArchitectureMetadata
    components: Dict[str, Component] = field(default_factory=dict)

    def get_component(self, component_id: str) -> Optional[Component]:
        """Get component by ID"""
        return self.components.get(component_id)

    def get_components_by_type(self, component_type: ComponentType) -> List[Component]:
        """Get all components of a specific type"""
        return [c for c in self.components.values() if c.type == component_type]

    def get_components_by_domain(self, domain: str) -> List[Component]:
        """Get all components in a domain"""
        return [c for c in self.components.values() if c.domain == domain]

    def get_components_by_tier(self, tier: Tier) -> List[Component]:
        """Get all components in a specific tier"""
        return [c for c in self.components.values() if c.get_tier() == tier]

    def get_components_by_framework(self, framework: str) -> List[Component]:
        """Get all components using a specific framework"""
        return [c for c in self.components.values() if c.framework.lower() == framework.lower()]


@dataclass
class UpdatePlan:
    """Plan for updating components"""
    target_component: Component
    target_version: str
    affected_components: List[Component] = field(default_factory=list)
    update_sequence: List[str] = field(default_factory=list)
    breaking_changes: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    estimated_downtime_minutes: int = 0
    rollback_procedure: List[str] = field(default_factory=list)
    testing_requirements: List[str] = field(default_factory=list)


@dataclass
class ImpactAnalysis:
    """Impact analysis of a component change"""
    changed_component: Component
    directly_affected: Set[Component] = field(default_factory=set)
    transitively_affected: Set[Component] = field(default_factory=set)
    domain_impacts: Dict[str, List[str]] = field(default_factory=dict)
    breaking_changes: List[str] = field(default_factory=list)
    compatibility_issues: List[str] = field(default_factory=list)
