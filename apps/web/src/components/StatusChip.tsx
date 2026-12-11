import { Chip, ChipProps } from '@mui/material'
import { ExpenseStatus } from '../api/types'

const STATUS_CONFIG: Record<
    ExpenseStatus,
    { label: string; color: ChipProps['color'] }
> = {
    pending: { label: 'Pendente', color: 'warning' },
    approved: { label: 'Aprovada', color: 'success' },
    rejected: { label: 'Reprovada', color: 'error' },
}

export function StatusChip({ status }: { status: ExpenseStatus }) {
    const { label, color } = STATUS_CONFIG[status]
    return <Chip label={label} color={color} size="small" variant="outlined" />
}
