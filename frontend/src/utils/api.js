const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

const getHeaders = (isLoginForm = false) => {
  const headers = {};
  if (!isLoginForm) {
    headers['Content-Type'] = 'application/json';
  }
  
  const token = localStorage.getItem('token');
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }
  return headers;
};

const handleResponse = async (response) => {
  if (response.status === 401) {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    // Optional: window.location.href = '/login';
  }
  
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.detail || 'Something went wrong');
  }
  return data;
};

export const api = {
  // Authentication
  register: async (email, password) => {
    const response = await fetch(`${API_BASE_URL}/auth/register`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ email, password }),
    });
    return handleResponse(response);
  },
  
  login: async (email, password) => {
    // OAuth2 uses Form Data for logins
    const formData = new URLSearchParams();
    formData.append('username', email);
    formData.append('password', password);
    
    const response = await fetch(`${API_BASE_URL}/auth/login`, {
      method: 'POST',
      headers: getHeaders(true),
      body: formData,
    });
    const data = await handleResponse(response);
    if (data.access_token) {
      localStorage.setItem('token', data.access_token);
      // Fetch user profile info
      const user = await api.getMe();
      localStorage.setItem('user', JSON.stringify(user));
      return { token: data.access_token, user };
    }
    return data;
  },
  
  logout: () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
  },
  
  getMe: async () => {
    const response = await fetch(`${API_BASE_URL}/auth/me`, {
      method: 'GET',
      headers: getHeaders(),
    });
    return handleResponse(response);
  },
  
  // Profile
  getProfile: async () => {
    const response = await fetch(`${API_BASE_URL}/profile/`, {
      method: 'GET',
      headers: getHeaders(),
    });
    return handleResponse(response);
  },
  
  saveProfile: async (profileData) => {
    const response = await fetch(`${API_BASE_URL}/profile/`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify(profileData),
    });
    return handleResponse(response);
  },
  
  // Recommendations
  generateRecommendations: async () => {
    const response = await fetch(`${API_BASE_URL}/recommendations/generate`, {
      method: 'POST',
      headers: getHeaders(),
    });
    return handleResponse(response);
  },
  
  getHistory: async () => {
    const response = await fetch(`${API_BASE_URL}/recommendations/history`, {
      method: 'GET',
      headers: getHeaders(),
    });
    return handleResponse(response);
  },
  
  exportReportUrl: (recId) => {
    const token = localStorage.getItem('token');
    return `${API_BASE_URL}/recommendations/export/${recId}?token=${token}`;
  },
  
  // Dynamic Rules CRUD
  getRules: async () => {
    const response = await fetch(`${API_BASE_URL}/rules/`, {
      method: 'GET',
      headers: getHeaders(),
    });
    return handleResponse(response);
  },
  
  createRule: async (ruleData) => {
    const response = await fetch(`${API_BASE_URL}/rules/`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify(ruleData),
    });
    return handleResponse(response);
  },
  
  updateRule: async (ruleId, ruleData) => {
    const response = await fetch(`${API_BASE_URL}/rules/${ruleId}`, {
      method: 'PUT',
      headers: getHeaders(),
      body: JSON.stringify(ruleData),
    });
    return handleResponse(response);
  },
  
  deleteRule: async (ruleId) => {
    const response = await fetch(`${API_BASE_URL}/rules/${ruleId}`, {
      method: 'DELETE',
      headers: getHeaders(),
    });
    if (response.status === 204) return true;
    return handleResponse(response);
  },
  
  // Admin Portal
  getAdminStats: async () => {
    const response = await fetch(`${API_BASE_URL}/admin/stats`, {
      method: 'GET',
      headers: getHeaders(),
    });
    return handleResponse(response);
  },
  
  getAllRecommendations: async () => {
    const response = await fetch(`${API_BASE_URL}/admin/recommendations`, {
      method: 'GET',
      headers: getHeaders(),
    });
    return handleResponse(response);
  },
  
  getAuditLogs: async () => {
    const response = await fetch(`${API_BASE_URL}/admin/audit-logs`, {
      method: 'GET',
      headers: getHeaders(),
    });
    return handleResponse(response);
  }
};
