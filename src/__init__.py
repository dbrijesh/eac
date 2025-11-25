"""
Enterprise Architecture-as-Code (EAaC) Package
"""

__version__ = "1.0.0"

from .models import (
    Architecture,
    Component,
    Dependency,
    ComponentType,
    DependencyType,
    Tier,
    UpdatePlan,
    ImpactAnalysis
)

from .parser import ArchitectureParser, ArchitectureValidator
from .dependency_graph import DependencyGraph
from .update_engine import UpdateEngine
from .version_resolver import Version, VersionConstraint, VersionResolver

__all__ = [
    'Architecture',
    'Component',
    'Dependency',
    'ComponentType',
    'DependencyType',
    'Tier',
    'UpdatePlan',
    'ImpactAnalysis',
    'ArchitectureParser',
    'ArchitectureValidator',
    'DependencyGraph',
    'UpdateEngine',
    'Version',
    'VersionConstraint',
    'VersionResolver',
]
