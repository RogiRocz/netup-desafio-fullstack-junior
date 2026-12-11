import { api } from './client'
import {
    AuthTokens,
    DashboardData,
    Expense,
    ExpensePayload,
    ExpenseStatus,
    PaginatedResponse,
    UserProfile,
} from './types'

export const authService = {
    login: async (username: string, password: string): Promise<AuthTokens> => {
        const { data } = await api.post<AuthTokens>('/api/auth/login/', {
            username,
            password,
        })
        return data
    },
    me: async (): Promise<UserProfile> => {
        const { data } = await api.get<UserProfile>('/api/auth/me/')
        return data
    },
}

export const expenseService = {
    list: async (params?: {
        status?: ExpenseStatus | ''
        page?: number
        items_per_page?: number
    }): Promise<PaginatedResponse<Expense>> => {
        const cleanParams = Object.fromEntries(
            Object.entries(params ?? {}).filter(
                ([, v]) => v !== '' && v !== undefined
            )
        )
        const { data } = await api.get<PaginatedResponse<Expense>>(
            '/api/expenses/',
            {
                params: cleanParams,
            }
        )
        return data
    },
    getById: async (id: number | string): Promise<Expense> => {
        const { data } = await api.get<Expense>(`/api/expenses/${id}/`)
        return data
    },
    create: async (payload: ExpensePayload): Promise<Expense> => {
        const { data } = await api.post<Expense>('/api/expenses/', payload)
        return data
    },
    update: async (
        id: number | string,
        payload: Partial<ExpensePayload>
    ): Promise<Expense> => {
        const { data } = await api.patch<Expense>(
            `/api/expenses/${id}/`,
            payload
        )
        return data
    },
    remove: async (id: number | string): Promise<void> => {
        await api.delete(`/api/expenses/${id}/`)
    },
    approve: async (id: number | string): Promise<Expense> => {
        const { data } = await api.post<Expense>(`/api/expenses/${id}/approve/`)
        return data
    },
    reject: async (
        id: number | string,
        rejection_reason: string
    ): Promise<Expense> => {
        const { data } = await api.post<Expense>(
            `/api/expenses/${id}/reject/`,
            {
                rejection_reason,
            }
        )
        return data
    },
}

export const dashboardService = {
    getMetrics: async (): Promise<DashboardData> => {
        const { data } = await api.get<DashboardData>('/api/dashboard/')
        return data
    },
}
