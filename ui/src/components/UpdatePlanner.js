import React, { useState, useEffect } from 'react';
import { GitBranch, AlertTriangle, CheckCircle, Clock, TestTube, RotateCcw } from 'lucide-react';
import { getComponents, generateUpdatePlan } from '../services/api';
import './UpdatePlanner.css';

const UpdatePlanner = ({ architecture }) => {
  const [components, setComponents] = useState([]);
  const [selectedComponent, setSelectedComponent] = useState('');
  const [targetVersion, setTargetVersion] = useState('');
  const [plan, setPlan] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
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

  const handleGeneratePlan = async () => {
    if (!selectedComponent || !targetVersion) return;

    try {
      setLoading(true);
      const result = await generateUpdatePlan(selectedComponent, targetVersion);
      setPlan(result);
    } catch (err) {
      console.error('Error generating update plan:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="update-planner">
      <div className="page-header">
        <h1 className="page-title">Update Planner</h1>
        <p className="page-subtitle">
          Generate comprehensive update plans with rollback procedures
        </p>
      </div>

      <div className="planner-form card">
        <h2 className="card-title">Configure Update</h2>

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
                {comp.name} - {comp.framework} {comp.version}
              </option>
            ))}
          </select>
        </div>

        <div className="form-group">
          <label className="form-label">Target Version *</label>
          <input
            type="text"
            className="input"
            placeholder="e.g., 3.2.1"
            value={targetVersion}
            onChange={(e) => setTargetVersion(e.target.value)}
          />
        </div>

        <button
          className="btn btn-primary"
          onClick={handleGeneratePlan}
          disabled={!selectedComponent || !targetVersion || loading}
        >
          {loading ? <div className="loading"></div> : <GitBranch size={16} />}
          <span>{loading ? 'Generating Plan...' : 'Generate Update Plan'}</span>
        </button>
      </div>

      {plan && (
        <div className="plan-results">
          {/* Summary cards */}
          <div className="grid-4" style={{ marginBottom: '1.5rem' }}>
            <div className="stat-card">
              <div className="stat-icon" style={{ background: '#dbeafe', color: '#1e40af' }}>
                <GitBranch size={24} />
              </div>
              <div className="stat-content">
                <p className="stat-label">Target Version</p>
                <p className="stat-value">{plan.target_version}</p>
              </div>
            </div>

            <div className="stat-card">
              <div className="stat-icon" style={{ background: '#fef3c7', color: '#92400e' }}>
                <AlertTriangle size={24} />
              </div>
              <div className="stat-content">
                <p className="stat-label">Affected Components</p>
                <p className="stat-value">{plan.affected_components?.length || 0}</p>
              </div>
            </div>

            <div className="stat-card">
              <div className="stat-icon" style={{ background: plan.estimated_downtime > 0 ? '#fee2e2' : '#d1fae5', color: plan.estimated_downtime > 0 ? '#991b1b' : '#065f46' }}>
                <Clock size={24} />
              </div>
              <div className="stat-content">
                <p className="stat-label">Estimated Downtime</p>
                <p className="stat-value">
                  {plan.estimated_downtime === 0 ? '0 min' : `${plan.estimated_downtime} min`}
                </p>
              </div>
            </div>

            <div className="stat-card">
              <div className="stat-icon" style={{ background: '#e0e7ff', color: '#3730a3' }}>
                <CheckCircle size={24} />
              </div>
              <div className="stat-content">
                <p className="stat-label">Update Steps</p>
                <p className="stat-value">{plan.update_sequence?.length || 0}</p>
              </div>
            </div>
          </div>

          {/* Warnings */}
          {plan.warnings && plan.warnings.length > 0 && (
            <div className="card warning-card">
              <h2 className="card-title">
                <AlertTriangle size={20} style={{ color: '#f59e0b' }} />
                Warnings
              </h2>
              <ul className="warning-list">
                {plan.warnings.map((warning, index) => (
                  <li key={index}>{warning}</li>
                ))}
              </ul>
            </div>
          )}

          {/* Breaking changes */}
          {plan.breaking_changes && plan.breaking_changes.length > 0 && (
            <div className="card warning-card">
              <h2 className="card-title">
                <AlertTriangle size={20} style={{ color: '#ef4444' }} />
                Breaking Changes
              </h2>
              <ul className="warning-list">
                {plan.breaking_changes.map((change, index) => (
                  <li key={index}>{change}</li>
                ))}
              </ul>
            </div>
          )}

          {/* Update sequence */}
          {plan.update_sequence && plan.update_sequence.length > 0 && (
            <div className="card">
              <h2 className="card-title">
                <GitBranch size={20} />
                Update Sequence
              </h2>
              <div className="update-sequence">
                {plan.update_sequence.map((step, index) => {
                  const isPhase = step.includes('===');
                  const isHeading = step.includes('PHASE');

                  return (
                    <div
                      key={index}
                      className={`sequence-step ${isPhase ? 'phase-header' : ''} ${
                        isHeading ? 'phase-title' : ''
                      }`}
                    >
                      {!isPhase && <span className="step-number">{index}</span>}
                      <span className="step-text">{step}</span>
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          {/* Testing requirements */}
          {plan.testing_requirements && plan.testing_requirements.length > 0 && (
            <div className="card">
              <h2 className="card-title">
                <TestTube size={20} />
                Testing Requirements
              </h2>
              <ul className="testing-list">
                {plan.testing_requirements.map((req, index) => (
                  <li key={index}>
                    <CheckCircle size={16} />
                    {req}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Rollback procedure */}
          {plan.rollback_procedure && plan.rollback_procedure.length > 0 && (
            <div className="card">
              <h2 className="card-title">
                <RotateCcw size={20} />
                Rollback Procedure
              </h2>
              <div className="rollback-sequence">
                {plan.rollback_procedure.map((step, index) => (
                  <div key={index} className="rollback-step">
                    <span className="rollback-number">{index + 1}</span>
                    <span className="rollback-text">{step}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Affected components */}
          {plan.affected_components && plan.affected_components.length > 0 && (
            <div className="card">
              <h2 className="card-title">Affected Components</h2>
              <div className="affected-grid">
                {plan.affected_components.map((comp) => (
                  <div key={comp.id} className="affected-card">
                    <h3>{comp.name}</h3>
                    <p>{comp.framework} {comp.version}</p>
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
        </div>
      )}
    </div>
  );
};

export default UpdatePlanner;
