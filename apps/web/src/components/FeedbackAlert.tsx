import { Alert } from '@mui/material'

interface FeedbackAlertProps {
    error?: string | null
    success?: string | null
    onClose?: () => void
}

export function FeedbackAlert({ error, success, onClose }: FeedbackAlertProps) {
    if (!error && !success) return null

    return (
        <div className="mb-4 flex flex-col gap-2">
            {error && (
                <Alert severity="error" onClose={onClose}>
                    {error}
                </Alert>
            )}
            {success && (
                <Alert severity="success" onClose={onClose}>
                    {success}
                </Alert>
            )}
        </div>
    )
}
