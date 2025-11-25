import React, { useState, useEffect } from 'react';
import {
  Search,
  Filter,
  AlertTriangle,
  Package,
  ArrowRight,
  ExternalLink
} from 'lucide-react';
import { getComponents, getComponentDependencies, getComponentDependents } from '../services/api';
import './ComponentExplorer.css';

const ComponentExplorer = ({ architecture }) => {
  const [components, setComponents] = useState([]);
  const [filteredComponents, setFilteredComponents] = useState([]);
  const [selectedComponent, setSelectedComponent] = useState(null);
  const [dependencies, setDependencies] = useState([]);
  const [dependents, setDependents] = useState([]);
  const [loading, setLoading] = useState(true);

  const [searchTerm, setSearchTerm] = useState('');
  const [filterDomain, setFilterDomain] = useState('all');
  const [filterTier, setFilterTier] = useState('all');

  useEffect(() => {
    loadComponents();
  }, []);

  useEffect(() => {
    applyFilters();
  }, [searchTerm, filterDomain, filterTier, components]);

  const loadComponents = async () => {
    try {
      setLoading(true);
      const data = await getComponents();
      setComponents(data);
      setFilteredComponents(data);
    } catch (err) {
      console.error('Error loading components:', err);
    } finally {
      setLoading(false);
    }
  };

  const applyFilters = () => {
    let filtered = components;

    if (searchTerm) {
      const term = searchTerm.toLowerCase();
      filtered = filtered.filter(
        (c) =>
          c.name.toLowerCase().includes(term) ||
          c.id.toLowerCase().includes(term) ||
          c.framework.toLowerCase().includes(term)
      );
    }

    if (filterDomain !== 'all') {
      filtered = filtered.filter((c) => c.domain === filterDomain);
    }

    if (filterTier !== 'all') {
      filtered = filtered.filter((c) => c.tier === filterTier);
    }

    setFilteredComponents(filtered);
  };

  const selectComponent = async (component) => {
    setSelectedComponent(component);
    try {
      const [deps, depts] = await Promise.all([
        getComponentDependencies(component.id),
        getComponentDependents(component.id)
      ]);
      setDependencies(deps);
      setDependents(depts);
    } catch (err) {
      console.error('Error loading component details:', err);
    }
  };

  if (loading) {
    return <div className="loading-container"><div className="loading"></div></div>;
  }

  return (
    <div className="component-explorer">
      <div className="page-header">
        <h1 className="page-title">Component Explorer</h1>
        <p className="page-subtitle">
          Browse and explore {components.length} components
        </p>
      </div>

      <div className="explorer-layout">
        {/* Components list */}
        <div className="components-panel">
          <div className="panel-header">
            <div className="search-box">
              <Search size={16} />
              <input
                type="text"
                className="input"
                placeholder="Search components..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
              />
            </div>

            <div className="filters-row">
              <select
                className="select"
                value={filterDomain}
                onChange={(e) => setFilterDomain(e.target.value)}
              >
                <option value="all">All Domains</option>
                <option value="infrastructure">Infrastructure</option>
                <option value="application">Application</option>
                <option value="data">Data</option>
                <option value="security">Security</option>
                <option value="observability">Observability</option>
                <option value="workflow">Workflow</option>
              </select>

              <select
                className="select"
                value={filterTier}
                onChange={(e) => setFilterTier(e.target.value)}
              >
                <option value="all">All Tiers</option>
                <option value="presentation">Presentation</option>
                <option value="api-gateway">API Gateway</option>
                <option value="application">Application</option>
                <option value="data-access">Data Access</option>
                <option value="infrastructure">Infrastructure</option>
              </select>
            </div>
          </div>

          <div className="components-list">
            {filteredComponents.length === 0 ? (
              <div className="empty-state">
                <Package size={48} />
                <p>No components found</p>
              </div>
            ) : (
              filteredComponents.map((component) => (
                <div
                  key={component.id}
                  className={`component-list-item ${
                    selectedComponent?.id === component.id ? 'selected' : ''
                  }`}
                  onClick={() => selectComponent(component)}
                >
                  <div className="component-list-header">
                    <h3>{component.name}</h3>
                    {component.critical && (
                      <AlertTriangle size={16} className="critical-icon" />
                    )}
                  </div>
                  <p className="component-list-meta">
                    {component.framework} {component.version}
                  </p>
                  <div className="component-list-badges">
                    <span className={`badge badge-${component.domain}`}>
                      {component.domain}
                    </span>
                    {component.tier && (
                      <span className="badge badge-secondary">
                        {component.tier}
                      </span>
                    )}
                  </div>
                </div>
              ))
            )}
          </div>
        </div>

        {/* Component details */}
        <div className="details-panel">
          {selectedComponent ? (
            <>
              <div className="details-header">
                <div>
                  <h2>{selectedComponent.name}</h2>
                  <p className="details-id">{selectedComponent.id}</p>
                </div>
                {selectedComponent.critical && (
                  <span className="badge badge-critical">
                    <AlertTriangle size={14} />
                    Critical
                  </span>
                )}
              </div>

              <div className="details-section">
                <h3 className="section-title">Component Information</h3>
                <div className="info-grid">
                  <div className="info-item">
                    <span className="info-label">Framework</span>
                    <span className="info-value">
                      {selectedComponent.framework} {selectedComponent.version}
                    </span>
                  </div>
                  <div className="info-item">
                    <span className="info-label">Domain</span>
                    <span className="info-value">
                      <span className={`badge badge-${selectedComponent.domain}`}>
                        {selectedComponent.domain}
                      </span>
                    </span>
                  </div>
                  {selectedComponent.runtime && (
                    <div className="info-item">
                      <span className="info-label">Runtime</span>
                      <span className="info-value">
                        {selectedComponent.runtime} {selectedComponent.runtime_version}
                      </span>
                    </div>
                  )}
                  {selectedComponent.tier && (
                    <div className="info-item">
                      <span className="info-label">Tier</span>
                      <span className="info-value">{selectedComponent.tier}</span>
                    </div>
                  )}
                  {selectedComponent.replicas && (
                    <div className="info-item">
                      <span className="info-label">Replicas</span>
                      <span className="info-value">{selectedComponent.replicas}</span>
                    </div>
                  )}
                  {selectedComponent.stateless !== undefined && (
                    <div className="info-item">
                      <span className="info-label">Stateless</span>
                      <span className="info-value">
                        {selectedComponent.stateless ? 'Yes' : 'No'}
                      </span>
                    </div>
                  )}
                </div>
              </div>

              {dependencies.length > 0 && (
                <div className="details-section">
                  <h3 className="section-title">
                    Dependencies ({dependencies.length})
                  </h3>
                  <div className="dependency-list">
                    {dependencies.map((dep) => (
                      <div key={dep.id} className="dependency-item">
                        <div className="dependency-info">
                          <span className="dependency-name">{dep.name}</span>
                          <span className="dependency-meta">
                            {dep.framework} {dep.version}
                          </span>
                        </div>
                        <div className="dependency-badges">
                          <span className={`badge badge-${dep.dependency_type}`}>
                            {dep.dependency_type}
                          </span>
                          {dep.constraint && (
                            <span className="badge badge-secondary">
                              {dep.constraint}
                            </span>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {dependents.length > 0 && (
                <div className="details-section">
                  <h3 className="section-title">
                    Dependents ({dependents.length})
                  </h3>
                  <div className="dependency-list">
                    {dependents.map((dep) => (
                      <div key={dep.id} className="dependency-item">
                        <div className="dependency-info">
                          <span className="dependency-name">{dep.name}</span>
                          <span className="dependency-meta">
                            {dep.framework} {dep.version}
                          </span>
                        </div>
                        <span className={`badge badge-${dep.domain}`}>
                          {dep.domain}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </>
          ) : (
            <div className="empty-state">
              <Package size={64} />
              <p>Select a component to view details</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default ComponentExplorer;
