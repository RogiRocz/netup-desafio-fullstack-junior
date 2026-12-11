export function formatCurrency(value: string | number): string {
    const numeric = typeof value === 'string' ? parseFloat(value) : value
    if (Number.isNaN(numeric)) return 'R$ 0,00'
    return new Intl.NumberFormat('pt-BR', {
        style: 'currency',
        currency: 'BRL',
    }).format(numeric)
}

export function formatDate(isoDate: string | null): string {
    if (!isoDate) return '—'
    return new Intl.DateTimeFormat('pt-BR', {
        day: '2-digit',
        month: '2-digit',
        year: 'numeric',
    }).format(new Date(isoDate))
}
