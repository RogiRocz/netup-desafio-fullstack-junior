import { useState } from 'react'
import {
    Button,
    Dialog,
    DialogActions,
    DialogContent,
    DialogTitle,
    TextField,
} from '@mui/material'

interface RejectExpenseDialogProps {
    open: boolean
    loading: boolean
    onClose: () => void
    onConfirm: (reason: string) => Promise<boolean>
}

export function RejectExpenseDialog({
    open,
    loading,
    onClose,
    onConfirm,
}: RejectExpenseDialogProps) {
    const [reason, setReason] = useState('')
    const [validationError, setValidationError] = useState<string | null>(null)

    const handleClose = () => {
        setReason('')
        setValidationError(null)
        onClose()
    }

    const handleSubmit = async () => {
        if (!reason.trim()) {
            setValidationError('Informe a justificativa da reprovação.')
            return
        }
        const ok = await onConfirm(reason.trim())
        if (ok) handleClose()
    }

    return (
        <Dialog open={open} onClose={handleClose} fullWidth maxWidth="xs">
            <DialogTitle>Reprovar despesa</DialogTitle>
            <DialogContent>
                <TextField
                    autoFocus
                    margin="dense"
                    label="Justificativa"
                    fullWidth
                    multiline
                    rows={3}
                    value={reason}
                    onChange={(e) => {
                        setReason(e.target.value)
                        if (validationError) setValidationError(null)
                    }}
                    error={Boolean(validationError)}
                    helperText={validationError}
                />
            </DialogContent>
            <DialogActions>
                <Button onClick={handleClose} disabled={loading}>
                    Cancelar
                </Button>
                <Button
                    onClick={handleSubmit}
                    color="error"
                    variant="contained"
                    disabled={loading}
                >
                    Confirmar reprovação
                </Button>
            </DialogActions>
        </Dialog>
    )
}
