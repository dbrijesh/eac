import React, { useEffect, useState, useCallback } from 'react';
import ReactFlow, {
  MiniMap,
  Controls,
  Background,
  useNodesState,
  useEdgesState,
  MarkerType
} from 'reactflow';
import 'reactflow/dist/style.css';
import { getDependencyGraph } from '../services/api';
import { Layers, Filter, Download } from 'lucide-react';
import './DependencyGraph.css';

const DependencyGraph = ({ architecture }) => {
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);
  const [loading, setLoading] = useState(true);
  const [filterDomain, setFilterDomain] = useState('all');
  const [filterTier, setFilterTier] = useState('all');
  const [allNodes, setAllNodes] = useState([]);
  const [allEdges, setAllEdges] = useState([]);

  useEffect(() => {
    loadGraph();
  }, []);

  useEffect(() => {
    applyFilters();
  }, [filterDomain, filterTier, allNodes, allEdges]);

  const loadGraph = async () => {
    try {
      setLoading(true);
      const data = await getDependencyGraph();

      // Convert to ReactFlow format
      const flowNodes = data.nodes.map((node, index) => ({
        id: node.id,
        type: node.critical ? 'default' : 'default',
        data: {
          label: (
            <div className="custom-node">
              <div className="node-name">{node.name}</div>
              <div className="node-meta">
                {node.framework} {node.version}
              </div>
            </div>
          ),
          ...node
        },
        position: calculatePosition(index, data.nodes.length, node.tier),
        className: `node-${node.domain} ${node.critical ? 'node-critical' : ''}`,
        style: {
          background: getDomainColor(node.domain),
          border: node.critical ? '2px solid #ef4444' : '1px solid #334155',
          borderRadius: '8px',
          padding: '10px',
          minWidth: '150px'
        }
      }));

      const flowEdges = data.edges.map((edge) => ({
        id: `${edge.source}-${edge.target}`,
        source: edge.source,
        target: edge.target,
        type: 'smoothstep',
        animated: edge.type === 'hard',
        label: edge.type,
        markerEnd: {
          type: MarkerType.ArrowClosed,
          color: '#64748b'
        },
        style: {
          stroke: edge.type === 'hard' ? '#3b82f6' : '#64748b',
          strokeWidth: edge.type === 'hard' ? 2 : 1
        }
      }));

      setAllNodes(flowNodes);
      setAllEdges(flowEdges);
      setNodes(flowNodes);
      setEdges(flowEdges);
    } catch (err) {
      console.error('Error loading graph:', err);
    } finally {
      setLoading(false);
    }
  };

  const calculatePosition = (index, total, tier) => {
    const tierY = {
      'presentation': 0,
      'api-gateway': 200,
      'application': 400,
      'data-access': 600,
      'infrastructure': 800
    };

    const columns = Math.ceil(Math.sqrt(total));
    const row = Math.floor(index / columns);
    const col = index % columns;

    return {
      x: col * 200 + 50,
      y: tierY[tier] || row * 150 + 50
    };
  };

  const getDomainColor = (domain) => {
    const colors = {
      infrastructure: '#1e3a5f',
      application: '#1e4d3a',
      data: '#4d3a1e',
      security: '#4d1e3a',
      observability: '#2e1e4d',
      workflow: '#3a1e4d'
    };
    return colors[domain] || '#1e293b';
  };

  const applyFilters = () => {
    let filteredNodes = allNodes;
    let filteredEdges = allEdges;

    if (filterDomain !== 'all') {
      filteredNodes = allNodes.filter(node => node.data.domain === filterDomain);
      const nodeIds = new Set(filteredNodes.map(n => n.id));
      filteredEdges = allEdges.filter(edge =>
        nodeIds.has(edge.source) && nodeIds.has(edge.target)
      );
    }

    if (filterTier !== 'all') {
      filteredNodes = filteredNodes.filter(node => node.data.tier === filterTier);
      const nodeIds = new Set(filteredNodes.map(n => n.id));
      filteredEdges = filteredEdges.filter(edge =>
        nodeIds.has(edge.source) && nodeIds.has(edge.target)
      );
    }

    setNodes(filteredNodes);
    setEdges(filteredEdges);
  };

  const resetFilters = () => {
    setFilterDomain('all');
    setFilterTier('all');
  };

  if (loading) {
    return <div className="loading-container"><div className="loading"></div></div>;
  }

  return (
    <div className="dependency-graph-page">
      <div className="graph-header">
        <div>
          <h1 className="page-title">Dependency Graph</h1>
          <p className="page-subtitle">
            Visualize component dependencies and relationships
          </p>
        </div>

        <div className="graph-controls">
          <div className="filter-group">
            <Filter size={16} />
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
          </div>

          <div className="filter-group">
            <Layers size={16} />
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

          <button className="btn btn-secondary" onClick={resetFilters}>
            Reset
          </button>
        </div>
      </div>

      <div className="graph-legend">
        <div className="legend-item">
          <div className="legend-indicator" style={{ background: '#3b82f6', width: '20px', height: '3px' }}></div>
          <span>Hard Dependency (Required)</span>
        </div>
        <div className="legend-item">
          <div className="legend-indicator" style={{ background: '#64748b', width: '20px', height: '3px' }}></div>
          <span>Soft/Optional Dependency</span>
        </div>
        <div className="legend-item">
          <div className="legend-indicator critical-indicator"></div>
          <span>Critical Component</span>
        </div>
      </div>

      <div className="graph-container">
        <ReactFlow
          nodes={nodes}
          edges={edges}
          onNodesChange={onNodesChange}
          onEdgesChange={onEdgesChange}
          fitView
          attributionPosition="bottom-left"
        >
          <Controls />
          <MiniMap
            nodeColor={(node) => {
              return node.data.critical ? '#ef4444' : getDomainColor(node.data.domain);
            }}
            style={{
              background: '#1e293b',
              border: '1px solid #334155'
            }}
          />
          <Background color="#334155" gap={16} />
        </ReactFlow>
      </div>
    </div>
  );
};

export default DependencyGraph;
