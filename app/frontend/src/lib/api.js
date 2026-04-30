const API_BASE = (process.env.REACT_APP_BACKEND_URL || '') + '/api';

class ApiClient {
  constructor() {
    this.token = localStorage.getItem('lumibright_token') || null;
  }

  setToken(token) {
    this.token = token;
    if (token) {
      localStorage.setItem('lumibright_token', token);
    } else {
      localStorage.removeItem('lumibright_token');
    }
  }

  getToken() {
    return this.token || localStorage.getItem('lumibright_token');
  }

  async request(path, options = {}) {
    const url = `${API_BASE}${path}`;
    const headers = {
      'Content-Type': 'application/json',
      ...options.headers,
    };
    const token = this.getToken();
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }
    const response = await fetch(url, { ...options, headers });
    if (response.status === 401) {
      this.setToken(null);
      window.location.href = '/login';
      throw new Error('Unauthorized');
    }
    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Request failed' }));
      throw new Error(error.detail || `HTTP ${response.status}`);
    }
    return response.json();
  }

  get(path) { return this.request(path); }
  
  post(path, data) {
    return this.request(path, { method: 'POST', body: JSON.stringify(data) });
  }
  
  put(path, data) {
    return this.request(path, { method: 'PUT', body: JSON.stringify(data) });
  }
  
  delete(path) {
    return this.request(path, { method: 'DELETE' });
  }
}

export const api = new ApiClient();
export default api;
