import axios from "axios";

/**
 * API base URL:
 * - Local: defaults to http://localhost:8000/api/v1
 * - Vercel: set VITE_API_BASE_URL to your Render backend
 *
 * Also accepts older VITE_API_URL for backwards compatibility.
 */
const API_URL =
  import.meta.env.VITE_API_BASE_URL ||
  import.meta.env.VITE_API_URL ||
  "http://localhost:8000/api/v1";

/**
 * Shared Axios instance for all API calls.
 * - baseURL points to FastAPI backend
 * - JWT token is attached automatically when present
 */
const api = axios.create({
  baseURL: API_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export default api;
