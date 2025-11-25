"""
Version Constraint Resolution Engine
Handles semantic versioning, version constraints, and compatibility checking
"""

import re
from typing import Optional, Tuple
from dataclasses import dataclass


@dataclass
class Version:
    """Semantic version representation"""
    major: int
    minor: int
    patch: int
    prerelease: Optional[str] = None

    @staticmethod
    def parse(version_str: str) -> 'Version':
        """Parse version string into Version object"""
        # Handle 'latest' or similar keywords
        if version_str.lower() in ['latest', 'stable', 'current']:
            return Version(999, 999, 999)  # Placeholder for latest

        # Remove 'v' prefix if present
        version_str = version_str.lstrip('v')

        # Parse semantic version
        pattern = r'^(\d+)\.(\d+)\.(\d+)(-[\w.]+)?$'
        match = re.match(pattern, version_str)

        if not match:
            # Try major.minor format
            pattern = r'^(\d+)\.(\d+)$'
            match = re.match(pattern, version_str)
            if match:
                return Version(int(match.group(1)), int(match.group(2)), 0)

            # Try single number (major only)
            if version_str.isdigit():
                return Version(int(version_str), 0, 0)

            raise ValueError(f"Invalid version format: {version_str}")

        return Version(
            major=int(match.group(1)),
            minor=int(match.group(2)),
            patch=int(match.group(3)),
            prerelease=match.group(4)
        )

    def __str__(self) -> str:
        version = f"{self.major}.{self.minor}.{self.patch}"
        if self.prerelease:
            version += self.prerelease
        return version

    def __eq__(self, other) -> bool:
        if not isinstance(other, Version):
            return False
        return (self.major == other.major and
                self.minor == other.minor and
                self.patch == other.patch)

    def __lt__(self, other) -> bool:
        if not isinstance(other, Version):
            return NotImplemented
        if self.major != other.major:
            return self.major < other.major
        if self.minor != other.minor:
            return self.minor < other.minor
        return self.patch < other.patch

    def __le__(self, other) -> bool:
        return self == other or self < other

    def __gt__(self, other) -> bool:
        return not self.__le__(other)

    def __ge__(self, other) -> bool:
        return not self.__lt__(other)


class VersionConstraint:
    """Represents a version constraint (e.g., >=1.0.0, <2.0.0)"""

    def __init__(self, constraint_str: str):
        self.constraint_str = constraint_str.strip()
        self.operator, self.version = self._parse_constraint()

    def _parse_constraint(self) -> Tuple[str, Version]:
        """Parse constraint string into operator and version"""
        constraint = self.constraint_str

        # Handle caret (^) - compatible with same major version
        if constraint.startswith('^'):
            return '^', Version.parse(constraint[1:])

        # Handle tilde (~) - compatible with same minor version
        if constraint.startswith('~'):
            return '~', Version.parse(constraint[1:])

        # Handle comparison operators
        operators = ['>=', '<=', '>', '<', '=', '==']
        for op in operators:
            if constraint.startswith(op):
                version_str = constraint[len(op):].strip()
                return op, Version.parse(version_str)

        # No operator means exact match
        return '=', Version.parse(constraint)

    def satisfies(self, version: Version) -> bool:
        """Check if a version satisfies this constraint"""
        if self.operator == '=' or self.operator == '==':
            return version == self.version

        elif self.operator == '>':
            return version > self.version

        elif self.operator == '>=':
            return version >= self.version

        elif self.operator == '<':
            return version < self.version

        elif self.operator == '<=':
            return version <= self.version

        elif self.operator == '^':
            # Compatible with same major version (1.x.x)
            return (version.major == self.version.major and
                    version >= self.version)

        elif self.operator == '~':
            # Compatible with same minor version (1.2.x)
            return (version.major == self.version.major and
                    version.minor == self.version.minor and
                    version >= self.version)

        return False

    def __str__(self) -> str:
        return self.constraint_str


class VersionResolver:
    """Resolves version constraints and checks compatibility"""

    @staticmethod
    def satisfies_constraint(version_str: str, constraint_str: str) -> bool:
        """Check if a version satisfies a constraint"""
        if not constraint_str:
            return True  # No constraint means any version is acceptable

        version = Version.parse(version_str)

        # Handle multiple constraints separated by comma
        constraints = [c.strip() for c in constraint_str.split(',')]

        for constraint_str in constraints:
            constraint = VersionConstraint(constraint_str)
            if not constraint.satisfies(version):
                return False

        return True

    @staticmethod
    def is_breaking_change(old_version: str, new_version: str) -> bool:
        """Determine if version change is a breaking change"""
        old = Version.parse(old_version)
        new = Version.parse(new_version)

        # Major version change is breaking
        if new.major > old.major:
            return True

        # Going backwards is breaking
        if new < old:
            return True

        return False

    @staticmethod
    def suggest_compatible_version(
        current_version: str,
        constraint: str
    ) -> Optional[str]:
        """Suggest a compatible version based on constraint"""
        # This is a simplified implementation
        # In a real system, this would query available versions
        constraint_obj = VersionConstraint(constraint)

        if constraint_obj.operator in ['^', '>=']:
            # Suggest the constraint version itself
            return str(constraint_obj.version)

        return None

    @staticmethod
    def check_compatibility(
        component_version: str,
        dependency_version: str,
        constraint: Optional[str]
    ) -> Tuple[bool, Optional[str]]:
        """
        Check if component version is compatible with dependency version

        Returns:
            (is_compatible, reason)
        """
        if not constraint:
            return True, None

        if VersionResolver.satisfies_constraint(dependency_version, constraint):
            return True, None

        return False, f"Version {dependency_version} does not satisfy constraint {constraint}"

    @staticmethod
    def get_upgrade_path(
        current_version: str,
        target_version: str
    ) -> list[str]:
        """Get recommended upgrade path between versions"""
        current = Version.parse(current_version)
        target = Version.parse(target_version)

        if current >= target:
            return []

        path = []

        # If major version changes, recommend stepping through major versions
        if target.major > current.major:
            for major in range(current.major + 1, target.major + 1):
                path.append(f"{major}.0.0")

        # Add final target
        if str(target) not in path:
            path.append(str(target))

        return path
