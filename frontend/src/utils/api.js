/**
 * API utility — Axios instance + all endpoint functions.
 */

import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60000,
  headers: { 'Content-Type': 'application/json' },
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    const message = error.response?.data?.detail || error.message || 'An error occurred';
    console.error('API Error:', message);
    return Promise.reject(error);
  }
);

export default api;

// ─── Chat ────────────────────────────────────────────
export const sendMessage = (message, sessionId) =>
  api.post('/chat/', { message, session_id: sessionId });

export const streamMessage = async (message, sessionId, onChunk, onDone, onError) => {
  try {
    const response = await fetch(`${API_BASE_URL}/chat/stream`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message, session_id: sessionId }),
    });

    const reader = response.body.getReader();
    const decoder = new TextDecoder();

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      const text = decoder.decode(value, { stream: true });
      const lines = text.split('\n').filter(line => line.startsWith('data: '));

      for (const line of lines) {
        try {
          const data = JSON.parse(line.slice(6));
          if (data.type === 'chunk') onChunk(data.content);
          if (data.type === 'session') onChunk('', data.session_id);
          if (data.type === 'done') onDone?.();
          if (data.type === 'error') onError?.(data.message);
        } catch (parseErr) {
          // Skip malformed SSE lines
        }
      }
    }
    onDone?.();
  } catch (err) {
    onError?.(err.message);
  }
};

export const clearSession = (sessionId) =>
  api.delete(`/chat/${sessionId}`);

// ─── Analyzer ────────────────────────────────────────
export const analyzeLog = (logText, jobName, buildNumber) =>
  api.post('/analyze/log', { log_text: logText, job_name: jobName, build_number: buildNumber });

export const analyzeJenkinsBuild = (jobName, buildNumber) =>
  api.post('/analyze/jenkins', { job_name: jobName, build_number: buildNumber });

export const getDemoLogs = () =>
  api.get('/analyze/demo-log');

// ─── Generator ───────────────────────────────────────
export const generateJenkinsfile = (config) =>
  api.post('/generate/jenkinsfile', config);

export const generateDockerfile = (config) =>
  api.post('/generate/dockerfile', config);

// ─── Jenkins ─────────────────────────────────────────
export const getJobs = () => api.get('/jenkins/jobs');

export const getBuilds = (jobName, limit = 10) =>
  api.get(`/jenkins/jobs/${jobName}/builds?limit=${limit}`);

export const getBuildLog = (jobName, buildNumber) =>
  api.get(`/jenkins/jobs/${jobName}/builds/${buildNumber}/log`);

export const triggerBuild = (jobName) =>
  api.post(`/jenkins/jobs/${jobName}/build`);

export const getDashboardStats = () =>
  api.get('/jenkins/dashboard/stats');

export const getAllBuilds = (limit = 30) =>
  api.get(`/jenkins/builds/all?limit=${limit}`);

export const getSystemStatus = () =>
  api.get('/jenkins/status');

// ─── Health ──────────────────────────────────────────
export const getHealth = () => api.get('/health');
