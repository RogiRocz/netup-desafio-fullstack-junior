/**
 * Types that mirror the API contract (see CONTRACT.md at the repository root).
 *
 * TODO (candidate): complete and review the types according to the contract.
 */
export type ExpenseStatus = 'pending' | 'approved' | 'rejected'

export type Role = 'manager' | 'employee'

export interface Expense {
  id: number
  title: string
  description: string
  /** Monetary amount: the API may return a string or a number. */
  amount: string | number
  category: string
  requester: number
  created_at: string
  status: ExpenseStatus
  rejection_reason: string | null
  approved_at: string | null
}

export interface DashboardData {
  total_requested: number
  total_pending: string | number
  total_approved_month: string | number
  total_rejected: string | number
  available_balance: string | number
}
