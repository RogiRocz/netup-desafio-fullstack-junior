import { ReactNode } from 'react'
import { Typography } from '@mui/material'

interface PageHeaderProps {
    title: string
    subtitle?: string
    action?: ReactNode
}

export function PageHeader({ title, subtitle, action }: PageHeaderProps) {
    return (
        <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
            <div>
                <Typography
                    variant="h5"
                    component="h1"
                    className="font-semibold text-slate-800"
                >
                    {title}
                </Typography>
                {subtitle && (
                    <Typography
                        variant="body2"
                        className="mt-0.5 text-slate-500"
                    >
                        {subtitle}
                    </Typography>
                )}
            </div>
            {action && <div>{action}</div>}
        </div>
    )
}
