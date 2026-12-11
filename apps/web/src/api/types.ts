export type ExpenseStatus = 'pending' | 'approved' | 'rejected'

export type Role = 'manager' | 'employee'

export interface UserProfile {
    id: number
    username: string
    role: Role | null
}

export interface AuthTokens {
    access: string
    refresh: string
}

export interface PaginationMeta {
    total_items: number
    total_pages: number
    items_per_page: number
    page: number
}

export interface PaginatedResponse<T> {
    meta: PaginationMeta
    results: T[]
}

export interface Expense {
    id: number
    title: string
    description: string
    amount: string | number
    category: string
    requester: number
    created_at: string
    updated_at?: string
    status: ExpenseStatus
    rejection_reason: string | null
    approved_at: string | null
}

export interface ExpensePayload {
    title: string
    description: string
    amount: string | number
    category: string
}

export interface DashboardData {
    total_requested: number
    total_pending: string | number
    total_approved_month: string | number
    total_rejected: string | number
    available_balance: string | number
}
