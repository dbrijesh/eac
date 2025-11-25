import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Architecture endpoints
export const getArchitecture = async () => {
  const response = await api.get('/architecture');
  return response.data;
};

export const validateArchitecture = async () => {
  const response = await api.get('/architecture/validate');
  return response.data;
};

// Component endpoints
export const getComponents = async (filters = {}) => {
  const params = new URLSearchParams(filters);
  const response = await api.get(`/components?${params}`);
  return response.data;
};

export const getComponent = async (componentId) => {
  const response = await api.get(`/components/${componentId}`);
  return response.data;
};

export const getComponentDependencies = async (componentId) => {
  const response = await api.get(`/components/${componentId}/dependencies`);
  return response.data;
};

export const getComponentDependents = async (componentId) => {
  const response = await api.get(`/components/${componentId}/dependents`);
  return response.data;
};

// Dependency graph endpoints
export const getDependencyGraph = async () => {
  const response = await api.get('/graph');
  return response.data;
};

export const getDependencyChain = async (fromId, toId) => {
  const response = await api.get(`/graph/chain/${fromId}/${toId}`);
  return response.data;
};

// Impact analysis endpoints
export const analyzeImpact = async (componentId, newVersion = null) => {
  const params = newVersion ? { version: newVersion } : {};
  const response = await api.post(`/impact/${componentId}`, params);
  return response.data;
};

// Update plan endpoints
export const generateUpdatePlan = async (componentId, targetVersion) => {
  const response = await api.post(`/update/${componentId}`, {
    target_version: targetVersion,
  });
  return response.data;
};

// Statistics endpoints
export const getStatistics = async () => {
  const response = await api.get('/statistics');
  return response.data;
};

export default api;
