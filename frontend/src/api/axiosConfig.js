import axios from 'axios';

const api = axios.create({
  baseURL: process.env.REACT_APP_API_URL || 'http://localhost:8000',
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const authAPI = {
  login: (data) => api.post('/auth/login', data),
  register: (data) => api.post('/auth/register', data),
  logout: () => api.post('/auth/logout'),
  setupMFA: () => api.post('/auth/mfa/setup'),
  verifyMFA: (data) => api.post('/auth/mfa/verify', data),
  changePassword: (data) => api.post('/auth/change-password', data),
};

export const usersAPI = {
  getMe: () => api.get('/users/me'),
  listUsers: () => api.get('/users/'),
  updateRole: (id, data) => api.patch(`/users/${id}/role`, data),
  deactivateUser: (id) => api.patch(`/users/${id}/deactivate`),
  getAuditLogs: () => api.get('/users/audit-logs'),
};

export const sessionsAPI = {
  getMySessions: () => api.get('/sessions/'),
  revokeSession: (id) => api.delete(`/sessions/${id}`),
  revokeAll: () => api.delete('/sessions/all/revoke'),
};

export const assetsAPI = {
  create: (data) => api.post('/assets/', data),
  list: (params) => api.get('/assets/', { params }),
  get: (id) => api.get(`/assets/${id}`),
  update: (id, data) => api.patch(`/assets/${id}`, data),
  delete: (id) => api.delete(`/assets/${id}`),
  getStats: () => api.get('/assets/stats/summary'),
};

export const discoveryAPI = {
  startScan: (data) => api.post('/discovery/scan', data),
  getStatus: (id) => api.get(`/discovery/scan/${id}/status`),
  getResults: (id) => api.get(`/discovery/scan/${id}/results`),
  getAssetScans: (id) => api.get(`/discovery/asset/${id}/scans`),
  checkSSL: (domain) => api.get(`/discovery/ssl/${domain}`),
  dnsLookup: (domain) => api.get(`/discovery/dns/${domain}`),
};

export const scanningAPI = {
  webScan: (id) => api.post(`/scanning/web/${id}`),
  niktoScan: (id) => api.post(`/scanning/nikto/${id}`),
  sslScan: (id) => api.post(`/scanning/ssl/${id}`),
  getAllScans: (params) => api.get('/scanning/scans', { params }),
  getScanDetail: (id) => api.get(`/scanning/scans/${id}`),
};

export const securityTestAPI = {
  sqli: (data) => api.post('/security-tests/sqli', data),
  xss: (data) => api.post('/security-tests/xss', data),
  csrf: (data) => api.post('/security-tests/csrf', data),
  cmdInjection: (data) => api.post('/security-tests/cmd-injection', data),
  lfi: (data) => api.post('/security-tests/lfi', data),
  auth: (data) => api.post('/security-tests/auth', data),
  brokenAccess: (data) => api.post('/security-tests/broken-access', data),
  headers: (data) => api.post('/security-tests/headers', data),
  fileUpload: (data) => api.post('/security-tests/file-upload', data),
  getResults: (id) => api.get(`/security-tests/results/${id}`),
};

export const riskAPI = {
  calculate: (id, data) => api.post(`/risk/calculate/${id}`, data),
  calculateAll: (id) => api.post(`/risk/calculate-all/${id}`),
  getSummary: () => api.get('/risk/summary'),
  getHeatmap: () => api.get('/risk/heatmap'),
  getTopVulns: (params) => api.get('/risk/top-vulnerabilities', { params }),
};

export const vulnAPI = {
  // Not explicitly requested as separate but will need for updates
};

export const reportsAPI = {
  generate: (data) => api.post('/reports/generate', data),
  list: () => api.get('/reports/'),
  download: (id) => api.get(`/reports/${id}/download`, { responseType: 'blob' }),
  delete: (id) => api.delete(`/reports/${id}`),
};

export const remediationAPI = {
  assign: (data) => api.post('/remediation/assign', data),
  getTasks: () => api.get('/remediation/tasks'),
  updateStatus: (id, status) => api.patch(`/remediation/tasks/${id}/status?status=${status}`),
  getStats: () => api.get('/remediation/stats'),
};

export const dashboardAPI = {
  getMetrics: () => api.get('/dashboard/metrics'),
  getTrend: (params) => api.get('/dashboard/trend', { params }),
  getAssetRiskRanking: () => api.get('/dashboard/asset-risk-ranking'),
};

export const integrationsAPI = {
  create: (data) => api.post('/integrations/', data),
  list: () => api.get('/integrations/'),
  createJiraTicket: (data) => api.post('/integrations/jira/ticket', data),
  delete: (id) => api.delete(`/integrations/${id}`),
};

export default api;
