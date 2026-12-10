import axios from 'axios'

/**
 * HTTP client for the API. The base URL comes from VITE_API_URL.
 *
 * TODO (candidate): add an interceptor that sends the
 * `Authorization: Bearer <access>` header and handles 401 (refresh the token or go back to login).
 */
export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL ?? 'http://localhost:8000',
  headers: { 'Content-Type': 'application/json' },
})
