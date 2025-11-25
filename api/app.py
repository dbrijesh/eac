"""
Flask API Backend for EAaC Web UI
Provides REST API endpoints for the React frontend
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
import sys
import os

# Add parent directory to path to import EAaC modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.parser import ArchitectureParser, ArchitectureValidator
from src.dependency_graph import DependencyGraph
from src.update_engine import UpdateEngine

app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# Load architecture at startup
ARCHITECTURE_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    'examples',
    'enterprise-platform.yaml'
)

# Global variables
architecture = None
graph = None
engine = None


def load_architecture():
    """Load architecture and initialize engines"""
    global architecture, graph, engine

    try:
        architecture = ArchitectureParser.parse_yaml_file(ARCHITECTURE_FILE)
        graph = DependencyGraph(architecture)
        engine = UpdateEngine(architecture)
        print(f"[OK] Loaded architecture: {architecture.name}")
        return True
    except Exception as e:
        print(f"[ERROR] Error loading architecture: {e}")
        return False


# Load architecture on startup
load_architecture()


@app.route('/api/architecture', methods=['GET'])
def get_architecture():
    """Get architecture overview"""
    return jsonify({
        'version': architecture.version,
        'name': architecture.name,
        'metadata': {
            'organization': architecture.metadata.organization,
            'environment': architecture.metadata.environment,
            'created': architecture.metadata.created,
            'modified': architecture.metadata.modified
        }
    })


@app.route('/api/architecture/validate', methods=['GET'])
def validate_architecture():
    """Validate architecture"""
    errors = ArchitectureValidator.validate(architecture)
    return jsonify({
        'valid': len(errors) == 0,
        'errors': errors
    })


@app.route('/api/components', methods=['GET'])
def get_components():
    """Get all components with optional filtering"""
    domain = request.args.get('domain')
    tier = request.args.get('tier')

    components = []
    for comp_id, comp in architecture.components.items():
        component_data = {
            'id': comp.id,
            'name': comp.name,
            'type': comp.type.value,
            'framework': comp.framework,
            'version': comp.version,
            'domain': comp.domain,
            'runtime': comp.runtime,
            'runtime_version': comp.runtime_version,
            'tier': comp.get_tier().value if comp.get_tier() else None,
            'critical': comp.is_critical(),
            'stateless': comp.is_stateless(),
            'replicas': comp.get_replicas()
        }

        # Apply filters
        if domain and comp.domain != domain:
            continue
        if tier and (comp.get_tier() and comp.get_tier().value != tier):
            continue

        components.append(component_data)

    return jsonify(components)


@app.route('/api/components/<component_id>', methods=['GET'])
def get_component(component_id):
    """Get component details"""
    comp = architecture.get_component(component_id)
    if not comp:
        return jsonify({'error': 'Component not found'}), 404

    return jsonify({
        'id': comp.id,
        'name': comp.name,
        'type': comp.type.value,
        'framework': comp.framework,
        'version': comp.version,
        'domain': comp.domain,
        'runtime': comp.runtime,
        'runtime_version': comp.runtime_version,
        'tier': comp.get_tier().value if comp.get_tier() else None,
        'critical': comp.is_critical(),
        'stateless': comp.is_stateless(),
        'replicas': comp.get_replicas(),
        'configuration': comp.configuration,
        'metadata': comp.metadata
    })


@app.route('/api/components/<component_id>/dependencies', methods=['GET'])
def get_component_dependencies(component_id):
    """Get component dependencies"""
    dependencies = graph.get_direct_dependencies(component_id)

    deps_list = []
    comp = architecture.get_component(component_id)
    if comp:
        for dep in comp.dependencies:
            dep_comp = architecture.get_component(dep.id)
            if dep_comp:
                deps_list.append({
                    'id': dep_comp.id,
                    'name': dep_comp.name,
                    'framework': dep_comp.framework,
                    'version': dep_comp.version,
                    'domain': dep_comp.domain,
                    'dependency_type': dep.type.value,
                    'constraint': dep.constraint
                })

    return jsonify(deps_list)


@app.route('/api/components/<component_id>/dependents', methods=['GET'])
def get_component_dependents(component_id):
    """Get components that depend on this component"""
    dependents = graph.get_direct_dependents(component_id)

    deps_list = []
    for dep in dependents:
        deps_list.append({
            'id': dep.id,
            'name': dep.name,
            'framework': dep.framework,
            'version': dep.version,
            'domain': dep.domain
        })

    return jsonify(deps_list)


@app.route('/api/graph', methods=['GET'])
def get_dependency_graph():
    """Get dependency graph for visualization"""
    nodes = []
    edges = []

    # Build nodes
    for comp_id, comp in architecture.components.items():
        nodes.append({
            'id': comp.id,
            'name': comp.name,
            'framework': comp.framework,
            'version': comp.version,
            'domain': comp.domain,
            'tier': comp.get_tier().value if comp.get_tier() else None,
            'critical': comp.is_critical()
        })

    # Build edges
    for comp_id, comp in architecture.components.items():
        for dep in comp.dependencies:
            edges.append({
                'source': comp.id,
                'target': dep.id,
                'type': dep.type.value
            })

    return jsonify({
        'nodes': nodes,
        'edges': edges
    })


@app.route('/api/impact/<component_id>', methods=['POST'])
def analyze_impact(component_id):
    """Analyze impact of component change"""
    data = request.get_json() or {}
    new_version = data.get('version')

    impact = graph.analyze_impact(component_id, new_version)

    # Convert sets to lists for JSON serialization
    directly_affected = []
    for comp in impact.directly_affected:
        directly_affected.append({
            'id': comp.id,
            'name': comp.name,
            'framework': comp.framework,
            'version': comp.version,
            'domain': comp.domain,
            'tier': comp.get_tier().value if comp.get_tier() else None
        })

    transitively_affected = []
    for comp in impact.transitively_affected:
        transitively_affected.append({
            'id': comp.id,
            'name': comp.name,
            'framework': comp.framework,
            'version': comp.version,
            'domain': comp.domain,
            'tier': comp.get_tier().value if comp.get_tier() else None
        })

    return jsonify({
        'directly_affected': directly_affected,
        'transitively_affected': transitively_affected,
        'domain_impacts': impact.domain_impacts,
        'breaking_changes': impact.breaking_changes,
        'compatibility_issues': impact.compatibility_issues
    })


@app.route('/api/update/<component_id>', methods=['POST'])
def generate_update_plan(component_id):
    """Generate update plan"""
    data = request.get_json()
    target_version = data.get('target_version')

    if not target_version:
        return jsonify({'error': 'target_version is required'}), 400

    plan = engine.generate_update_plan(component_id, target_version)

    # Convert plan to JSON-serializable format
    affected = []
    for comp in plan.affected_components:
        affected.append({
            'id': comp.id,
            'name': comp.name,
            'framework': comp.framework,
            'version': comp.version,
            'domain': comp.domain,
            'tier': comp.get_tier().value if comp.get_tier() else None
        })

    return jsonify({
        'target_component': plan.target_component.name,
        'target_version': plan.target_version,
        'affected_components': affected,
        'update_sequence': plan.update_sequence,
        'breaking_changes': plan.breaking_changes,
        'warnings': plan.warnings,
        'estimated_downtime': plan.estimated_downtime_minutes,
        'rollback_procedure': plan.rollback_procedure,
        'testing_requirements': plan.testing_requirements
    })


@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """Get architecture statistics"""
    # Count by domain
    domains = {}
    tiers = {}
    critical_components = []
    most_depended_upon = []

    for comp in architecture.components.values():
        # Domain counts
        domains[comp.domain] = domains.get(comp.domain, 0) + 1

        # Tier counts
        tier = comp.get_tier()
        if tier:
            tiers[tier.value] = tiers.get(tier.value, 0) + 1

        # Critical components
        if comp.is_critical():
            dependents = graph.get_transitive_dependents(comp.id)
            critical_components.append({
                'id': comp.id,
                'name': comp.name,
                'framework': comp.framework,
                'version': comp.version,
                'domain': comp.domain,
                'dependents_count': len(dependents)
            })

    # Most depended-upon components
    for comp_id, comp in architecture.components.items():
        dependents = graph.get_direct_dependents(comp_id)
        if dependents:
            most_depended_upon.append({
                'component_id': comp.id,
                'component_name': comp.name,
                'framework': comp.framework,
                'domain': comp.domain,
                'dependents_count': len(dependents)
            })

    most_depended_upon.sort(key=lambda x: x['dependents_count'], reverse=True)

    return jsonify({
        'total_components': len(architecture.components),
        'total_dependencies': sum(len(comp.dependencies) for comp in architecture.components.values()),
        'critical_components': len([c for c in architecture.components.values() if c.is_critical()]),
        'total_domains': len(domains),
        'domains': domains,
        'tiers': tiers,
        'critical_component_list': critical_components,
        'most_depended_upon': most_depended_upon
    })


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'architecture_loaded': architecture is not None
    })


if __name__ == '__main__':
    print("\n" + "=" * 60)
    print("  EAaC API Server")
    print("=" * 60)
    print(f"Architecture: {architecture.name if architecture else 'Not loaded'}")
    print(f"Components: {len(architecture.components) if architecture else 0}")
    print("=" * 60 + "\n")

    app.run(debug=True, host='0.0.0.0', port=5000)
