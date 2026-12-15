import { useState } from 'react'
import { Link as RouterLink } from 'react-router-dom'
import {
    Button,
    CircularProgress,
    IconButton,
    MenuItem,
    Pagination,
    Paper,
    Table,
    TableBody,
    TableCell,
    TableContainer,
    TableHead,
    TableRow,
    TextField,
    Tooltip,
    Typography,
} from '@mui/material'
import AddIcon from '@mui/icons-material/Add'
import CheckCircleIcon from '@mui/icons-material/CheckCircle'
import CancelIcon from '@mui/icons-material/Cancel'
import EditIcon from '@mui/icons-material/Edit'
import DeleteIcon from '@mui/icons-material/Delete'
import { ExpenseStatus } from '../api/types'
import { FeedbackAlert } from '../components/FeedbackAlert'
import { PageHeader } from '../components/PageHeader'
import { RejectExpenseDialog } from '../components/RejectExpenseDialog'
import { StatusChip } from '../components/StatusChip'
import { useAuth } from '../hooks/useAuth'
import { useExpenses } from '../hooks/useExpenses'
import { formatCurrency, formatDate } from '../utils/formatters'

const STATUS_OPTIONS: { value: ExpenseStatus | ''; label: string }[] = [
    { value: '', label: 'Todos os status' },
    { value: 'pending', label: 'Pendentes' },
    { value: 'approved', label: 'Aprovadas' },
    { value: 'rejected', label: 'Reprovadas' },
]

export default function ExpenseListPage() {
    const { user, isManager } = useAuth()
    const {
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
    } = useExpenses()

    const [rejectTargetId, setRejectTargetId] = useState<number | null>(null)

    const handleDelete = async (id: number, title: string) => {
        if (window.confirm(`Deseja realmente excluir a despesa "${title}"?`)) {
            await deleteExpense(id)
        }
    }

    return (
        <div>
            <PageHeader
                title="Despesas"
                subtitle={
                    isManager
                        ? 'Analise, aprove ou reprove solicitações da equipe'
                        : 'Acompanhe e gerencie suas solicitações de reembolso'
                }
                action={
                    <Button
                        component={RouterLink}
                        to="/expenses/new"
                        variant="contained"
                        startIcon={<AddIcon />}
                    >
                        Nova despesa
                    </Button>
                }
            />

            <FeedbackAlert
                error={error}
                success={success}
                onClose={clearFeedback}
            />

            <div className="mb-4 flex items-center justify-between">
                <TextField
                    select
                    size="small"
                    label="Filtrar por status"
                    value={statusFilter}
                    onChange={(e) =>
                        changeStatusFilter(e.target.value as ExpenseStatus | '')
                    }
                    className="w-56 bg-white"
                >
                    {STATUS_OPTIONS.map((opt) => (
                        <MenuItem key={opt.value} value={opt.value}>
                            {opt.label}
                        </MenuItem>
                    ))}
                </TextField>

                <Typography variant="body2" className="text-slate-500">
                    Total: {meta.total_items} registro(s)
                </Typography>
            </div>

            {loading ? (
                <div className="flex justify-center py-12">
                    <CircularProgress />
                </div>
            ) : (
                <TableContainer component={Paper} variant="outlined">
                    <Table>
                        <TableHead className="bg-slate-100">
                            <TableRow>
                                <TableCell>Título</TableCell>
                                <TableCell>Categoria</TableCell>
                                <TableCell>Valor</TableCell>
                                <TableCell>Data</TableCell>
                                <TableCell>Status</TableCell>
                                <TableCell align="right">Ações</TableCell>
                            </TableRow>
                        </TableHead>
                        <TableBody>
                            {expenses.length === 0 ? (
                                <TableRow>
                                    <TableCell
                                        colSpan={6}
                                        align="center"
                                        className="py-8 text-slate-500"
                                    >
                                        Nenhuma despesa encontrada.
                                    </TableCell>
                                </TableRow>
                            ) : (
                                expenses.map((expense) => {
                                    const isPending =
                                        expense.status === 'pending'
                                    const isOwner =
                                        expense.requester === user?.id
                                    const canApproveOrReject =
                                        isManager && isPending
                                    const canModify = isOwner && isPending

                                    const modifyTooltip = !isOwner
                                        ? 'Apenas o solicitante pode alterar'
                                        : !isPending
                                          ? 'Despesa já finalizada'
                                          : null

                                    return (
                                        <TableRow key={expense.id} hover>
                                            <TableCell>
                                                <div className="font-medium text-slate-800">
                                                    {expense.title}
                                                </div>
                                                <div className="text-xs text-slate-500">
                                                    {expense.description}
                                                </div>
                                                {expense.rejection_reason && (
                                                    <div className="mt-1 text-xs text-rose-600">
                                                        Motivo:{' '}
                                                        {
                                                            expense.rejection_reason
                                                        }
                                                    </div>
                                                )}
                                            </TableCell>
                                            <TableCell>
                                                {expense.category}
                                            </TableCell>
                                            <TableCell className="font-medium">
                                                {formatCurrency(expense.amount)}
                                            </TableCell>
                                            <TableCell>
                                                {formatDate(expense.created_at)}
                                            </TableCell>
                                            <TableCell>
                                                <StatusChip
                                                    status={expense.status}
                                                />
                                            </TableCell>
                                            <TableCell align="right">
                                                {isManager && (
                                                    <>
                                                        <Tooltip
                                                            title={
                                                                canApproveOrReject
                                                                    ? 'Aprovar'
                                                                    : 'Despesa já finalizada'
                                                            }
                                                        >
                                                            <span>
                                                                <IconButton
                                                                    color="success"
                                                                    size="small"
                                                                    disabled={
                                                                        !canApproveOrReject
                                                                    }
                                                                    onClick={() =>
                                                                        approveExpense(
                                                                            expense.id
                                                                        )
                                                                    }
                                                                >
                                                                    <CheckCircleIcon fontSize="small" />
                                                                </IconButton>
                                                            </span>
                                                        </Tooltip>
                                                        <Tooltip
                                                            title={
                                                                canApproveOrReject
                                                                    ? 'Reprovar'
                                                                    : 'Despesa já finalizada'
                                                            }
                                                        >
                                                            <span>
                                                                <IconButton
                                                                    color="error"
                                                                    size="small"
                                                                    disabled={
                                                                        !canApproveOrReject
                                                                    }
                                                                    onClick={() =>
                                                                        setRejectTargetId(
                                                                            expense.id
                                                                        )
                                                                    }
                                                                >
                                                                    <CancelIcon fontSize="small" />
                                                                </IconButton>
                                                            </span>
                                                        </Tooltip>
                                                    </>
                                                )}

                                                <Tooltip
                                                    title={
                                                        modifyTooltip ??
                                                        'Editar'
                                                    }
                                                >
                                                    <span>
                                                        <IconButton
                                                            {...(canModify
                                                                ? {
                                                                      component:
                                                                          RouterLink,
                                                                      to: `/expenses/${expense.id}/edit`,
                                                                  }
                                                                : {})}
                                                            size="small"
                                                            disabled={
                                                                !canModify
                                                            }
                                                        >
                                                            <EditIcon fontSize="small" />
                                                        </IconButton>
                                                    </span>
                                                </Tooltip>

                                                <Tooltip
                                                    title={
                                                        modifyTooltip ??
                                                        'Excluir'
                                                    }
                                                >
                                                    <span>
                                                        <IconButton
                                                            color="error"
                                                            size="small"
                                                            disabled={
                                                                !canModify
                                                            }
                                                            onClick={() =>
                                                                handleDelete(
                                                                    expense.id,
                                                                    expense.title
                                                                )
                                                            }
                                                        >
                                                            <DeleteIcon fontSize="small" />
                                                        </IconButton>
                                                    </span>
                                                </Tooltip>
                                            </TableCell>
                                        </TableRow>
                                    )
                                })
                            )}
                        </TableBody>
                    </Table>
                </TableContainer>
            )}

            {meta.total_pages > 1 && (
                <div className="mt-4 flex justify-center">
                    <Pagination
                        count={meta.total_pages}
                        page={page}
                        onChange={(_e, next) => setPage(next)}
                        color="primary"
                    />
                </div>
            )}

            <RejectExpenseDialog
                open={rejectTargetId !== null}
                loading={loading}
                onClose={() => setRejectTargetId(null)}
                onConfirm={(reason) =>
                    rejectTargetId !== null
                        ? rejectExpense(rejectTargetId, reason)
                        : Promise.resolve(false)
                }
            />
        </div>
    )
}
