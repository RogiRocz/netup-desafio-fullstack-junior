import { useEffect, useState } from 'react'
import { Link as RouterLink } from 'react-router-dom'
import {
    Button,
    Card,
    CardContent,
    CircularProgress,
    LinearProgress,
    Typography,
} from '@mui/material'
import { dashboardService } from '../api/services'
import { DashboardData } from '../api/types'
import { FeedbackAlert } from '../components/FeedbackAlert'
import { PageHeader } from '../components/PageHeader'
import { useAsyncAction } from '../hooks/useAsyncAction'
import { formatCurrency } from '../utils/formatters'

const MONTHLY_BUDGET = 10000

export default function DashboardPage() {
    const [metrics, setMetrics] = useState<DashboardData | null>(null)
    const { loading, error, run } = useAsyncAction()

    useEffect(() => {
        run(() => dashboardService.getMetrics(), {
            errorMessage:
                'Não foi possível carregar os indicadores do dashboard.',
        }).then((data) => {
            if (data) setMetrics(data)
        })
    }, [run])

    const approvedMonth = Number(metrics?.total_approved_month ?? 0)
    const usagePercent = Math.min(100, (approvedMonth / MONTHLY_BUDGET) * 100)

    const cards = metrics
        ? [
              {
                  label: 'Despesas solicitadas',
                  value: String(metrics.total_requested),
                  accent: 'text-slate-800',
              },
              {
                  label: 'Total pendente',
                  value: formatCurrency(metrics.total_pending),
                  accent: 'text-amber-600',
              },
              {
                  label: 'Aprovado no mês',
                  value: formatCurrency(metrics.total_approved_month),
                  accent: 'text-emerald-600',
              },
              {
                  label: 'Total reprovado',
                  value: formatCurrency(metrics.total_rejected),
                  accent: 'text-rose-600',
              },
              {
                  label: 'Saldo disponível (mês)',
                  value: formatCurrency(metrics.available_balance),
                  accent: 'text-blue-600',
              },
          ]
        : []

    return (
        <div>
            <PageHeader
                title="Dashboard do Gestor"
                subtitle="Acompanhamento de solicitações e orçamento mensal (R$ 10.000,00)"
                action={
                    <Button
                        component={RouterLink}
                        to="/expenses"
                        variant="outlined"
                    >
                        Gerenciar despesas
                    </Button>
                }
            />

            <FeedbackAlert error={error} />

            {loading && !metrics ? (
                <div className="flex justify-center py-12">
                    <CircularProgress />
                </div>
            ) : (
                metrics && (
                    <>
                        <div className="mb-6 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-5">
                            {cards.map((card) => (
                                <Card key={card.label} variant="outlined">
                                    <CardContent>
                                        <Typography
                                            variant="caption"
                                            className="font-medium uppercase text-slate-500"
                                        >
                                            {card.label}
                                        </Typography>
                                        <Typography
                                            variant="h6"
                                            className={`mt-1 font-bold ${card.accent}`}
                                        >
                                            {card.value}
                                        </Typography>
                                    </CardContent>
                                </Card>
                            ))}
                        </div>

                        <Card variant="outlined">
                            <CardContent>
                                <div className="mb-2 flex justify-between text-sm">
                                    <span className="font-medium text-slate-700">
                                        Consumo do orçamento mensal
                                    </span>
                                    <span className="text-slate-600">
                                        {formatCurrency(approvedMonth)} de{' '}
                                        {formatCurrency(MONTHLY_BUDGET)} (
                                        {usagePercent.toFixed(1)}%)
                                    </span>
                                </div>
                                <LinearProgress
                                    variant="determinate"
                                    value={usagePercent}
                                    color={
                                        usagePercent > 90 ? 'error' : 'primary'
                                    }
                                    className="h-2.5 rounded"
                                />
                            </CardContent>
                        </Card>
                    </>
                )
            )}
        </div>
    )
}
