import React, { useEffect, useState } from 'react';
import {
  Package,
  Server,
  Database,
  Shield,
  Eye,
  Workflow,
  AlertTriangle,
  Activity,
  Layers
} from 'lucide-react';
import { getStatistics } from '../services/api';
import './Dashboard.css';

const Dashboard = ({ architecture }) => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadStatistics();
  }, []);

  const loadStatistics = async () => {
    try {
      setLoading(true);
      const data = await getStatistics();
      setStats(data);
    } catch (err) {
      console.error('Error loading statistics:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="loading-container"><div className="loading"></div></div>;
  }

  const domainIcons = {
    infrastructure: Server,
    application: Package,
    data: Database,
    security: Shield,
    observability: Eye,
    workflow: Workflow
  };

  const tierInfo = [
    { name: 'Presentation', value: 'presentation', color: '#3b82f6' },
    { name: 'API Gateway', value: 'api-gateway', color: '#8b5cf6' },
    { name: 'Application', value: 'application', color: '#10b981' },
    { name: 'Data Access', value: 'data-access', color: '#f59e0b' },
    { name: 'Infrastructure', value: 'infrastructure', color: '#64748b' }
  ];

  return (
    <div className="dashboard">
      <div className="page-header">
        <h1 className="page-title">Architecture Dashboard</h1>
        <p className="page-subtitle">
          Overview of {architecture?.name} - {architecture?.metadata?.environment}
        </p>
      </div>

      {/* Summary cards */}
      <div className="grid-4" style={{ marginBottom: '2rem' }}>
        <div className="stat-card">
          <div className="stat-icon" style={{ background: '#dbeafe', color: '#1e40af' }}>
            <Layers size={24} />
          </div>
          <div className="stat-content">
            <p className="stat-label">Total Components</p>
            <p className="stat-value">{stats?.total_components || 0}</p>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon" style={{ background: '#fef3c7', color: '#92400e' }}>
            <Activity size={24} />
          </div>
          <div className="stat-content">
            <p className="stat-label">Dependencies</p>
            <p className="stat-value">{stats?.total_dependencies || 0}</p>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon" style={{ background: '#fee2e2', color: '#991b1b' }}>
            <AlertTriangle size={24} />
          </div>
          <div className="stat-content">
            <p className="stat-label">Critical Components</p>
            <p className="stat-value">{stats?.critical_components || 0}</p>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon" style={{ background: '#e0e7ff', color: '#3730a3' }}>
            <Package size={24} />
          </div>
          <div className="stat-content">
            <p className="stat-label">Domains</p>
            <p className="stat-value">{stats?.total_domains || 6}</p>
          </div>
        </div>
      </div>

      <div className="grid-2">
        {/* Domain breakdown */}
        <div className="card">
          <h2 className="card-title">Components by Domain</h2>
          <div className="domain-list">
            {stats?.domains && Object.entries(stats.domains).map(([domain, count]) => {
              const Icon = domainIcons[domain] || Package;
              return (
                <div key={domain} className="domain-item">
                  <div className="domain-header">
                    <div className="domain-icon-wrapper">
                      <Icon size={20} />
                    </div>
                    <span className="domain-name">{domain}</span>
                  </div>
                  <div className="domain-count">
                    <span className="badge badge-{domain}">{count}</span>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Tier breakdown */}
        <div className="card">
          <h2 className="card-title">3-Tier Architecture</h2>
          <div className="tier-list">
            {stats?.tiers && tierInfo.map((tier) => {
              const count = stats.tiers[tier.value] || 0;
              if (count === 0) return null;

              return (
                <div key={tier.value} className="tier-item">
                  <div className="tier-header">
                    <div
                      className="tier-indicator"
                      style={{ background: tier.color }}
                    ></div>
                    <span className="tier-name">{tier.name}</span>
                  </div>
                  <div className="tier-count">
                    <span className="tier-value">{count}</span>
                    <span className="tier-label">components</span>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* Critical components */}
      {stats?.critical_component_list && stats.critical_component_list.length > 0 && (
        <div className="card" style={{ marginTop: '2rem' }}>
          <h2 className="card-title">
            <AlertTriangle size={20} style={{ color: '#ef4444' }} />
            Critical Components
          </h2>
          <div className="critical-components-grid">
            {stats.critical_component_list.map((component) => (
              <div key={component.id} className="critical-component-card">
                <div className="critical-component-header">
                  <h3>{component.name}</h3>
                  <span className={`badge badge-${component.domain}`}>
                    {component.domain}
                  </span>
                </div>
                <div className="critical-component-info">
                  <p className="component-framework">
                    {component.framework} {component.version}
                  </p>
                  <p className="component-dependents">
                    {component.dependents_count} dependents
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Most depended-upon components */}
      {stats?.most_depended_upon && (
        <div className="card" style={{ marginTop: '2rem' }}>
          <h2 className="card-title">Most Depended-Upon Components</h2>
          <div className="dependency-ranking">
            {stats.most_depended_upon.slice(0, 10).map((item, index) => (
              <div key={item.component_id} className="dependency-rank-item">
                <div className="rank-number">{index + 1}</div>
                <div className="rank-content">
                  <p className="rank-name">{item.component_name}</p>
                  <p className="rank-meta">
                    {item.framework} · {item.domain}
                  </p>
                </div>
                <div className="rank-count">
                  <span className="rank-value">{item.dependents_count}</span>
                  <span className="rank-label">dependents</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default Dashboard;
