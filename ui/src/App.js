import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  Network,
  Package,
  TrendingUp,
  GitBranch,
  AlertCircle
} from 'lucide-react';
import Dashboard from './components/Dashboard';
import DependencyGraph from './components/DependencyGraph';
import ComponentExplorer from './components/ComponentExplorer';
import ImpactAnalysis from './components/ImpactAnalysis';
import UpdatePlanner from './components/UpdatePlanner';
import { getArchitecture } from './services/api';
import './App.css';

function App() {
  const [architecture, setArchitecture] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadArchitecture();
  }, []);

  const loadArchitecture = async () => {
    try {
      setLoading(true);
      const data = await getArchitecture();
      setArchitecture(data);
      setError(null);
    } catch (err) {
      setError('Failed to load architecture: ' + err.message);
      console.error('Error loading architecture:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="loading-container">
        <div className="loading"></div>
        <p>Loading architecture...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="error-container">
        <AlertCircle size={48} />
        <h2>Error</h2>
        <p>{error}</p>
        <button className="btn btn-primary" onClick={loadArchitecture}>
          Retry
        </button>
      </div>
    );
  }

  return (
    <Router>
      <div className="app">
        <nav className="sidebar">
          <div className="sidebar-header">
            <h1>EAaC</h1>
            <p className="sidebar-subtitle">Enterprise Architecture-as-Code</p>
          </div>

          <div className="nav-links">
            <NavLink to="/" className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}>
              <LayoutDashboard size={20} />
              <span>Dashboard</span>
            </NavLink>

            <NavLink to="/graph" className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}>
              <Network size={20} />
              <span>Dependency Graph</span>
            </NavLink>

            <NavLink to="/components" className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}>
              <Package size={20} />
              <span>Components</span>
            </NavLink>

            <NavLink to="/impact" className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}>
              <TrendingUp size={20} />
              <span>Impact Analysis</span>
            </NavLink>

            <NavLink to="/update" className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}>
              <GitBranch size={20} />
              <span>Update Planner</span>
            </NavLink>
          </div>

          {architecture && (
            <div className="sidebar-footer">
              <div className="architecture-info">
                <p className="info-label">Architecture</p>
                <p className="info-value">{architecture.name}</p>
                <p className="info-meta">v{architecture.version}</p>
              </div>
            </div>
          )}
        </nav>

        <main className="main-content">
          <Routes>
            <Route path="/" element={<Dashboard architecture={architecture} />} />
            <Route path="/graph" element={<DependencyGraph architecture={architecture} />} />
            <Route path="/components" element={<ComponentExplorer architecture={architecture} />} />
            <Route path="/impact" element={<ImpactAnalysis architecture={architecture} />} />
            <Route path="/update" element={<UpdatePlanner architecture={architecture} />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;
