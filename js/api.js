/**
 * HireMind AI - API Client
 * Connects frontend to Flask backend
 */
const API = {
  base: window.location.origin,

  getToken() {
    return localStorage.getItem('hiremind-token');
  },

  setToken(token) {
    if (token) localStorage.setItem('hiremind-token', token);
    else localStorage.removeItem('hiremind-token');
  },

  headers(isJson = true) {
    const h = {};
    if (isJson) h['Content-Type'] = 'application/json';
    const token = this.getToken();
    if (token) h['Authorization'] = `Bearer ${token}`;
    return h;
  },

  async request(path, options = {}) {
    const url = `${this.base}${path}`;
    const res = await fetch(url, {
      ...options,
      headers: { ...this.headers(options.body && !(options.body instanceof FormData)), ...options.headers },
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || data.message || `Request failed (${res.status})`);
    return data;
  },

  // Auth
  async register(payload) {
    const data = await this.request('/api/auth/register', { method: 'POST', body: JSON.stringify(payload) });
    this.setToken(data.token);
    localStorage.setItem('hiremind-role', data.user.role);
    localStorage.setItem('hiremind-user', JSON.stringify(data.user));
    return data;
  },

  async login(email, password) {
    const data = await this.request('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });
    this.setToken(data.token);
    localStorage.setItem('hiremind-role', data.user.role);
    localStorage.setItem('hiremind-user', JSON.stringify(data.user));
    return data;
  },

  async getMe() {
    return this.request('/api/auth/me');
  },

  logout() {
    this.setToken(null);
    localStorage.removeItem('hiremind-user');
    window.location.href = '/index.html';
  },

  // Profile
  async getProfile() {
    return this.request('/api/profile');
  },

  async updateProfile(data) {
    return this.request('/api/profile', { method: 'PUT', body: JSON.stringify(data) });
  },

  async uploadPhoto(file) {
    const form = new FormData();
    form.append('photo', file);
    return this.request('/api/profile/photo', { method: 'POST', body: form, headers: { Authorization: `Bearer ${this.getToken()}` } });
  },

  photoUrl(path) {
    if (!path) return null;
    if (path.startsWith('http')) return path;
    return `${this.base}${path}`;
  },

  // Jobs
  async getJobs(filters = {}) {
    const params = new URLSearchParams(filters);
    return this.request(`/api/jobs?${params}`);
  },

  async postJob(job) {
    return this.request('/api/jobs', { method: 'POST', body: JSON.stringify(job) });
  },

  // Applications & Resumes
  async uploadResume(file) {
    const form = new FormData();
    form.append('resume', file);
    return this.request('/api/resumes/upload', {
      method: 'POST',
      body: form,
      headers: { Authorization: `Bearer ${this.getToken()}` },
    });
  },

  async applyJob(payload) {
    return this.request('/api/applications', { method: 'POST', body: JSON.stringify(payload) });
  },

  async getRecruiterCandidates(jobId, sort) {
    const params = new URLSearchParams();
    if (jobId) params.set('job_id', jobId);
    if (sort) params.set('sort', sort);
    return this.request(`/api/applications/recruiter/review?${params}`);
  },

  // AI
  async analyzeATS(formDataOrPayload) {
    const isForm = formDataOrPayload instanceof FormData;
    return this.request('/api/ats/analyze', {
      method: 'POST',
      body: isForm ? formDataOrPayload : JSON.stringify(formDataOrPayload),
      headers: isForm ? { Authorization: `Bearer ${this.getToken()}` } : this.headers(),
    });
  },

  async skillGap(resumeSkills, jobSkills) {
    return this.request('/api/skills/gap', {
      method: 'POST',
      body: JSON.stringify({ resume_skills: resumeSkills, job_skills: jobSkills }),
    });
  },

  // Blog
  async getBlogPosts(category) {
    const params = category ? `?category=${encodeURIComponent(category)}` : '';
    return this.request(`/api/blog${params}`);
  },

  async createBlogPost(post) {
    return this.request('/api/blog', { method: 'POST', body: JSON.stringify(post) });
  },

  async likeBlogPost(postId) {
    return this.request(`/api/blog/${postId}/like`, { method: 'POST' });
  },
};

window.API = API;
