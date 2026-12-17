import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

export function extractApiError(error) {
  if (error?.response?.data?.error?.message) {
    const details = error.response.data.error.details;
    if (Array.isArray(details) && details.length > 0) {
      return `${error.response.data.error.message} (${details.map((d) => `${d.field}: ${d.message}`).join('; ')})`;
    }
    return error.response.data.error.message;
  }
  if (error?.response?.data?.detail) {
    return typeof error.response.data.detail === 'string'
      ? error.response.data.detail
      : JSON.stringify(error.response.data.detail);
  }
  return error?.message || 'Unexpected error communicating with backend API.';
}

export const api = {
  // Health & Settings
  getHealth: () => apiClient.get('/health').then((r) => r.data),

  // Targets
  listTargets: (enabledOnly = false) =>
    apiClient.get('/targets', { params: enabledOnly ? { enabled_only: true } : {} }).then((r) => r.data),
  getTarget: (id) => apiClient.get(`/targets/${id}`).then((r) => r.data),
  createTarget: (payload) => apiClient.post('/targets', payload).then((r) => r.data),
  updateTarget: (id, payload) => apiClient.patch(`/targets/${id}`, payload).then((r) => r.data),
  deleteTarget: (id) => apiClient.delete(`/targets/${id}`),

  // Security Modules
  listModules: () => apiClient.get('/modules').then((r) => r.data),

  // Scans
  listScans: (params = {}) => apiClient.get('/scans', { params }).then((r) => r.data),
  getScan: (id) => apiClient.get(`/scans/${id}`).then((r) => r.data),
  createScan: (payload) => apiClient.post('/scans', payload).then((r) => r.data),

  // Findings
  listFindings: (params = {}) => apiClient.get('/findings', { params }).then((r) => r.data),
  getFinding: (id) => apiClient.get(`/findings/${id}`).then((r) => r.data),

  // Frameworks
  listFrameworks: (params = {}) => apiClient.get('/frameworks', { params }).then((r) => r.data),

  // Reports
  getJsonReport: (scanId) => apiClient.get(`/reports/${scanId}/json`).then((r) => r.data),
  getPdfReportUrl: (scanId) => `${API_BASE_URL}/reports/${scanId}/pdf`,

  // Interactive Demo Chatbot
  demoChat: (payload) => apiClient.post('/demo/chat', payload).then((r) => r.data),
};
