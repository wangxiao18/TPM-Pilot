import axios, { type AxiosRequestConfig } from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '',
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (res) => res.data,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      // Avoid redirect loop if already on login page
      if (!window.location.pathname.startsWith('/login')) {
        window.location.href = '/login';
      }
    }
    return Promise.reject(err);
  },
);

// Override so TypeScript knows the interceptor unwraps AxiosResponse → T
async function request<T = any>(config: AxiosRequestConfig): Promise<T> {
  return api(config) as unknown as Promise<T>;
}

export { request };
export default api;

// ── Auth ──
export const authApi = {
  login: (username: string, password: string) =>
    request({ method: 'POST', url: '/api/v1/auth/login', data: { username, password } }),
  me: () => request({ url: '/api/v1/auth/me' }),
};

// ── Schedules ──
export const scheduleApi = {
  list: () => request<any[]>({ url: '/api/v1/schedules/' }),
  get: (scheduleId: string) => request<any>({ url: `/api/v1/schedules/${scheduleId}` }),
  gantt: (scheduleId: string) => request<any>({ url: `/api/v1/schedules/${scheduleId}/gantt` }),
  exportExcel: (scheduleId: string) =>
    request<Blob>({ url: `/api/v1/export/excel/${scheduleId}`, responseType: 'blob' }),
  exportPptx: (scheduleId: string) =>
    request<Blob>({ url: `/api/v1/export/pptx/${scheduleId}`, responseType: 'blob' }),
};

// ── Agent (AI) ──
export const agentApi = {
  generateSchedule: (data: {
    project_type: string;
    product_line: string;
    product_model: string;
    deadline: string;
    constraints?: Record<string, unknown>;
    kb_query?: string;
  }) => request<any>({ method: 'POST', url: '/api/v1/agent/generate-schedule', data }),
  chat: (data: { message: string; context?: Record<string, unknown> }) =>
    request<any>({ method: 'POST', url: '/api/v1/agent/chat', data }),
};

// ── Design Risks ──
export const riskApi = {
  list: (params?: Record<string, string>) =>
    request<any[]>({ url: '/api/v1/design/risks/', params }),
  analyze: (data: {
    design_description: string;
    product_line?: string;
    product_model?: string;
    risk_types?: string[];
  }) => request<any>({ method: 'POST', url: '/api/v1/design/analyze-risk', data }),
};

// ── Defects ──
export const defectApi = {
  list: (params?: Record<string, string>) =>
    request<any[]>({ url: '/api/v1/defects/', params }),
  analyze: (data: {
    title: string;
    description: string;
    environment?: string;
    found_in_phase?: string;
    severity: string;
    product_line?: string;
    product_model?: string;
  }) => request<any>({ method: 'POST', url: '/api/v1/defects/analyze', data }),
};

// ── Knowledge ──
export const knowledgeApi = {
  search: (data: { query: string; kb_id?: string; top_k?: number }) =>
    request<any>({ method: 'POST', url: '/api/v1/search/', data }),
  upload: (kbId: string, formData: FormData) =>
    request<any>({
      method: 'POST',
      url: `/api/v1/documents/upload/${kbId}`,
      data: formData,
      headers: { 'Content-Type': 'multipart/form-data' },
    }),
  listBases: () => request<any[]>({ url: '/api/v1/knowledge-bases/' }),
  createBase: (data: { name: string; description?: string }) =>
    request<any>({ method: 'POST', url: '/api/v1/knowledge-bases/', data }),
};

// ── Plugins ──
export const pluginApi = {
  listAvailable: () => request<any[]>({ url: '/api/v1/plugins/available' }),
  listInstalled: () => request<any[]>({ url: '/api/v1/plugins/installed' }),
  install: (data: { plugin_id: string; config?: Record<string, unknown> }) =>
    request<any>({ method: 'POST', url: '/api/v1/plugins/install', data }),
};
