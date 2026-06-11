import axios from 'axios';

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,  // 增加超时时间
});

// ========== 请求拦截器：自动携带 Token ==========
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// ========== 响应拦截器：处理 401 未授权 ==========
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// ========== 认证相关 ==========
export const loginApi = (username: string, password: string) =>
  api.post('/auth/login', { username, password });

export const fetchCurrentUser = () =>
  api.get('/auth/me');

export const registerUser = (username: string, password: string, role: string) =>
  api.post('/auth/register', { username, password, role });

// ========== 用户管理 ==========
export const fetchUsers = () => api.get('/users/');

// ========== 审计日志 ==========
export const fetchAuditLogs = (params?: { page?: number; page_size?: number }) =>
  api.get('/audit-logs/', { params });

// ========== 事件相关 ==========
export const fetchEvents = (params?: { status?: string; severity?: string; limit?: number }) =>
  api.get('/events/', { params });

export const fetchEventDetail = (id: number) =>
  api.get(`/events/${id}`);

export const fetchEventAnalysis = (eventId: number) =>
  api.get(`/events/${eventId}/analysis`);

export const submitFeedback = (eventId: number, useful: boolean, feedback: string) =>
  api.post(`/events/${eventId}/analysis/feedback`, null, { params: { useful, feedback } });

// ========== 仪表盘统计（使用事件接口） ==========
export const fetchStats = async () => {
  const [allRes, criticalRes, warningRes] = await Promise.all([
    fetchEvents({ limit: 200 }),
    fetchEvents({ severity: 'critical', limit: 100 }),
    fetchEvents({ severity: 'warning', limit: 100 }),
  ]);
  return {
    total: allRes.data.total,
    critical: criticalRes.data.total,
    warning: warningRes.data.total,
    events: allRes.data.events,
  };
};

// ========== 通知配置 ==========
export const fetchNotificationConfig = () =>
  api.get('/settings/notification/');

export const updateNotificationConfig = (data: {
  webhook_url?: string;
  enabled?: boolean;
  severity_filter?: string;
}) => api.put('/settings/notification/', null, { params: data });

// ========== 告警处置（移除硬编码 admin，后端从 Token 获取用户） ==========
export const acknowledgeEvent = (eventId: number, acknowledgedBy?: string) =>
  api.patch(`/events/${eventId}/acknowledge`, null, { params: { acknowledged_by: acknowledgedBy } });

export const resolveEvent = (eventId: number, resolvedBy?: string) =>
  api.patch(`/events/${eventId}/resolve`, null, { params: { resolved_by: resolvedBy } });

// ========== 静默规则 ==========
export const fetchSilenceRules = () =>
  api.get('/silence-rules/');

export const createSilenceRule = (data: {
  name: string;
  description?: string;
  matchers: Record<string, string>;
  starts_at: string;
  ends_at: string;
  enabled?: boolean;
}) => api.post('/silence-rules/', data);

export const updateSilenceRule = (id: number, data: any) =>
  api.put(`/silence-rules/${id}`, data);

export const deleteSilenceRule = (id: number) =>
  api.delete(`/silence-rules/${id}`);

// ========== 报告历史 ==========
export const fetchReports = (params?: { report_type?: string; limit?: number; offset?: number }) =>
  api.get('/reports/', { params });

export const fetchReportDetail = (id: number) =>
  api.get(`/reports/${id}`);

// ========== 拓扑图 ==========
export const fetchTopology = () =>
  api.get('/topology/');

// ========== 知识库 ==========
export const fetchKnowledgeItems = (params?: { search?: string; limit?: number; offset?: number }) =>
  api.get('/knowledge/', { params });

export const fetchKnowledgeDetail = (id: number) =>
  api.get(`/knowledge/${id}`);

export default api;