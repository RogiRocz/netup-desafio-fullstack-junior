import { useCallback, useEffect, useState } from 'react'
import { expenseService } from '../api/services'
import { Expense, ExpenseStatus, PaginationMeta } from '../api/types'
import { useAsyncAction } from './useAsyncAction'

const DEFAULT_META: PaginationMeta = {
    total_items: 0,
    total_pages: 1,
    items_per_page: 20,
    page: 1,
}

export function useExpenses() {
    const [expenses, setExpenses] = useState<Expense[]>([])
    const [meta, setMeta] = useState<PaginationMeta>(DEFAULT_META)
    const [statusFilter, setStatusFilter] = useState<ExpenseStatus | ''>('')
    const [page, setPage] = useState(1)
    const { loading, error, success, clearFeedback, run } = useAsyncAction()

    const fetchExpenses = useCallback(async () => {
        const response = await run(
            () => expenseService.list({ status: statusFilter, page }),
            { errorMessage: 'Não foi possível carregar as despesas.' }
        )
        if (response) {
            setExpenses(response.results)
            setMeta(response.meta)
        }
    }, [statusFilter, page, run])

    useEffect(() => {
        fetchExpenses()
    }, [fetchExpenses])

    const changeStatusFilter = (nextStatus: ExpenseStatus | '') => {
        setStatusFilter(nextStatus)
        setPage(1)
    }

    const approveExpense = async (id: number) => {
        const updated = await run(() => expenseService.approve(id), {
            successMessage: 'Despesa aprovada com sucesso.',
            errorMessage: 'Não foi possível aprovar a despesa.',
        })
        if (updated) await fetchExpenses()
    }

    const rejectExpense = async (id: number, reason: string) => {
        const updated = await run(() => expenseService.reject(id, reason), {
            successMessage: 'Despesa reprovada.',
            errorMessage: 'Não foi possível reprovar a despesa.',
        })
        if (updated) await fetchExpenses()
        return Boolean(updated)
    }

    const deleteExpense = async (id: number) => {
        const ok = await run(
            async () => {
                await expenseService.remove(id)
                return true
            },
            {
                successMessage: 'Despesa excluída.',
                errorMessage: 'Não foi possível excluir a despesa.',
            }
        )
        if (ok) await fetchExpenses()
    }

    return {
        expenses,
        meta,
        page,
        setPage,
        statusFilter,
        changeStatusFilter,
        loading,
        error,
        success,
        clearFeedback,
        approveExpense,
        rejectExpense,
        deleteExpense,
    }
}
