import axios, { AxiosError, InternalAxiosRequestConfig } from 'axios'

const TOKEN_STORAGE_KEY = 'expense_app_access_token'
const REFRESH_STORAGE_KEY = 'expense_app_refresh_token'

export const tokenStorage = {
    getAccess: (): string | null => localStorage.getItem(TOKEN_STORAGE_KEY),
    getRefresh: (): string | null => localStorage.getItem(REFRESH_STORAGE_KEY),
    setTokens: (access: string, refresh: string) => {
        localStorage.setItem(TOKEN_STORAGE_KEY, access)
        localStorage.setItem(REFRESH_STORAGE_KEY, refresh)
    },
    clear: () => {
        localStorage.removeItem(TOKEN_STORAGE_KEY)
        localStorage.removeItem(REFRESH_STORAGE_KEY)
    },
}

export const api = axios.create({
    baseURL: import.meta.env.VITE_API_URL ?? 'http://localhost:8000',
    headers: { 'Content-Type': 'application/json' },
})

api.interceptors.request.use((config: InternalAxiosRequestConfig) => {
    const token = tokenStorage.getAccess()
    if (token) {
        config.headers.Authorization = `Bearer ${token}`
    }
    return config
})

api.interceptors.response.use(
    (response) => response,
    (error: AxiosError) => {
        const isLoginRequest = error.config?.url?.includes('/api/auth/login/')
        if (error.response?.status === 401 && !isLoginRequest) {
            tokenStorage.clear()
            if (window.location.pathname !== '/login') {
                window.location.href = '/login'
            }
        }
        return Promise.reject(error)
    }
)

export function extractApiError(
    error: unknown,
    fallback = 'Ocorreu um erro inesperado.'
): string {
    if (axios.isAxiosError(error)) {
        const data = error.response?.data
        if (!data) return fallback
        if (typeof data.detail === 'string') return data.detail
        if (typeof data === 'object') {
            const firstKey = Object.keys(data)[0]
            const val = data[firstKey]
            if (Array.isArray(val) && val.length > 0) return String(val[0])
            if (typeof val === 'string') return val
        }
    }
    return fallback
}
