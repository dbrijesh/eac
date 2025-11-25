import React, { useState } from 'react';
import { Search, TrendingUp, AlertCircle, CheckCircle } from 'lucide-react';
import { getComponents, analyzeImpact } from '../services/api';
import './ImpactAnalysis.css';

const ImpactAnalysis = ({ architecture }) => {
  const [selectedComponent, setSelectedComponent] = useState('');
  const [targetVersion, setTargetVersion] = useState('');
  const [impact, setImpact] = useState(null);
  const [loading, setLoading] = useState(false);
  const [components, setComponents] = useState([]);

  useState(() => {
    loadComponents();
  }, []);

  const loadComponents = async () => {
    try {
      const data = await getComponents();
      setComponents(data);
    } catch (err) {
      console.error('Error loading components:', err);
    }
  };

  const handleAnalyze = async () => {
    if (!selectedComponent) return;

    try {
      setLoading(true);
      const result = await analyzeImpact(selectedComponent, targetVersion || null);
      setImpact(result);
    } catch (err) {
      console.error('Error analyzing impact:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="impact-analysis">
      <div className="page-header">
        <h1 className="page-title">Impact Analysis</h1>
        <p className="page-subtitle">
          Analyze the impact of component version changes
        </p>
      </div>

      <div className="analysis-form card">
        <h2 className="card-title">Configure Analysis</h2>

        <div className="form-group">
          <label className="form-label">Component</label>
          <select
            className="select"
            value={selectedComponent}
            onChange={(e) => setSelectedComponent(e.target.value)}
          >
            <option value="">Select a component...</option>
            {components.map((comp) => (
              <option key={comp.id} value={comp.id}>
                {comp.name} ({comp.framework} {comp.version})
              </option>
            ))}
          </select>
        </div>

        <div className="form-group">
          <label className="form-label">
            Target Version (optional)
          </label>
          <input
            type="text"
            className="input"
            placeholder="e.g., 3.2.1"
            value={targetVersion}
            onChange={(e) => setTargetVersion(e.target.value)}
          />
          <p className="form-hint">
            Leave empty to analyze current dependencies
          </p>
        </div>

        <button
          className="btn btn-primary"
          onClick={handleAnalyze}
          disabled={!selectedComponent || loading}
        >
          {loading ? <div className="loading"></div> : <TrendingUp size={16} />}
          <span>{loading ? 'Analyzing...' : 'Analyze Impact'}</span>
        </button>
      </div>

      {impact && (
        <div className="impact-results">
          <div className="grid-2" style={{ marginBottom: '1.5rem' }}>
            <div className="stat-card">
              <div className="stat-icon" style={{ background: '#dbeafe', color: '#1e40af' }}>
                <TrendingUp size={24} />
              </div>
              <div className="stat-content">
                <p className="stat-label">Directly Affected</p>
                <p className="stat-value">{impact.directly_affected?.length || 0}</p>
              </div>
            </div>

            <div className="stat-card">
              <div className="stat-icon" style={{ background: '#fef3c7', color: '#92400e' }}>
                <AlertCircle size={24} />
              </div>
              <div className="stat-content">
                <p className="stat-label">Transitively Affected</p>
                <p className="stat-value">{impact.transitively_affected?.length || 0}</p>
              </div>
            </div>
          </div>

          {impact.breaking_changes && impact.breaking_changes.length > 0 && (
            <div className="card warning-card">
              <h2 className="card-title">
                <AlertCircle size={20} style={{ color: '#ef4444' }} />
                Breaking Changes
              </h2>
              <ul className="warning-list">
                {impact.breaking_changes.map((change, index) => (
                  <li key={index}>{change}</li>
                ))}
              </ul>
            </div>
          )}

          {impact.compatibility_issues && impact.compatibility_issues.length > 0 && (
            <div className="card warning-card">
              <h2 className="card-title">
                <AlertCircle size={20} style={{ color: '#f59e0b' }} />
                Compatibility Issues
              </h2>
              <ul className="warning-list">
                {impact.compatibility_issues.map((issue, index) => (
                  <li key={index}>{issue}</li>
                ))}
              </ul>
            </div>
          )}

          {impact.directly_affected && impact.directly_affected.length > 0 && (
            <div className="card">
              <h2 className="card-title">Directly Affected Components</h2>
              <div className="affected-list">
                {impact.directly_affected.map((comp) => (
                  <div key={comp.id} className="affected-item">
                    <div className="affected-info">
                      <h3>{comp.name}</h3>
                      <p>{comp.framework} {comp.version}</p>
                    </div>
                    <div className="affected-badges">
                      <span className={`badge badge-${comp.domain}`}>
                        {comp.domain}
                      </span>
                      {comp.tier && (
                        <span className="badge badge-secondary">{comp.tier}</span>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {impact.transitively_affected && impact.transitively_affected.length > 0 && (
            <div className="card">
              <h2 className="card-title">Transitively Affected Components</h2>
              <div className="affected-list">
                {impact.transitively_affected.map((comp) => (
                  <div key={comp.id} className="affected-item">
                    <div className="affected-info">
                      <h3>{comp.name}</h3>
                      <p>{comp.framework} {comp.version}</p>
                    </div>
                    <div className="affected-badges">
                      <span className={`badge badge-${comp.domain}`}>
                        {comp.domain}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {impact.domain_impacts && Object.keys(impact.domain_impacts).length > 0 && (
            <div className="card">
              <h2 className="card-title">Domain Impacts</h2>
              <div className="domain-impacts">
                {Object.entries(impact.domain_impacts).map(([domain, comps]) => (
                  <div key={domain} className="domain-impact-item">
                    <div className="domain-impact-header">
                      <span className={`badge badge-${domain}`}>{domain}</span>
                      <span className="domain-impact-count">{comps.length} components</span>
                    </div>
                    <ul className="domain-impact-list">
                      {comps.map((comp, index) => (
                        <li key={index}>{comp}</li>
                      ))}
                    </ul>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default ImpactAnalysis;
