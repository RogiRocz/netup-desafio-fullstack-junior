import { useCallback, useState } from 'react'
import { extractApiError } from '../api/client'

export function useAsyncAction() {
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState<string | null>(null)
    const [success, setSuccess] = useState<string | null>(null)

    const clearFeedback = useCallback(() => {
        setError(null)
        setSuccess(null)
    }, [])

    const run = useCallback(
        async <T>(
            action: () => Promise<T>,
            options?: { successMessage?: string; errorMessage?: string }
        ): Promise<T | null> => {
            setLoading(true)
            setError(null)
            if (options?.successMessage) setSuccess(null)

            try {
                const result = await action()
                if (options?.successMessage) {
                    setSuccess(options.successMessage)
                }
                return result
            } catch (err) {
                setError(extractApiError(err, options?.errorMessage))
                return null
            } finally {
                setLoading(false)
            }
        },
        []
    )

    return { loading, error, success, setError, setSuccess, clearFeedback, run }
}
