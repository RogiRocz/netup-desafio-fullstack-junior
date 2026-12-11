import { FormEvent, useEffect, useState } from 'react'
import { Link as RouterLink, useNavigate, useParams } from 'react-router-dom'
import {
    Button,
    Card,
    CardContent,
    CircularProgress,
    MenuItem,
    TextField,
} from '@mui/material'
import { expenseService } from '../api/services'
import { FeedbackAlert } from '../components/FeedbackAlert'
import { PageHeader } from '../components/PageHeader'
import { useAsyncAction } from '../hooks/useAsyncAction'

const CATEGORIES = [
    'Alimentação',
    'Transporte',
    'Hospedagem',
    'Equipamentos',
    'Software',
    'Outros',
]

export default function ExpenseFormPage() {
    const { id } = useParams<{ id: string }>()
    const isEditing = Boolean(id)
    const navigate = useNavigate()
    const { loading, error, setError, run } = useAsyncAction()

    const [title, setTitle] = useState('')
    const [description, setDescription] = useState('')
    const [amount, setAmount] = useState('')
    const [category, setCategory] = useState(CATEGORIES[0])
    const [loadingInitial, setLoadingInitial] = useState(isEditing)

    useEffect(() => {
        if (!id) return
        expenseService
            .getById(id)
            .then((expense) => {
                setTitle(expense.title)
                setDescription(expense.description)
                setAmount(String(expense.amount))
                setCategory(expense.category)
            })
            .catch(() =>
                setError('Não foi possível carregar os dados da despesa.')
            )
            .finally(() => setLoadingInitial(false))
    }, [id, setError])

    const handleSubmit = async (e: FormEvent) => {
        e.preventDefault()

        const numericAmount = parseFloat(amount)
        if (Number.isNaN(numericAmount) || numericAmount <= 0) {
            setError('O valor da despesa deve ser maior que zero.')
            return
        }

        const payload = {
            title,
            description,
            amount: numericAmount.toFixed(2),
            category,
        }

        const result = await run(
            () =>
                isEditing && id
                    ? expenseService.update(id, payload)
                    : expenseService.create(payload),
            { errorMessage: 'Não foi possível salvar a despesa.' }
        )

        if (result) {
            navigate('/expenses')
        }
    }

    if (loadingInitial) {
        return (
            <div className="flex justify-center py-12">
                <CircularProgress />
            </div>
        )
    }

    return (
        <div className="mx-auto max-w-xl">
            <PageHeader
                title={isEditing ? 'Editar despesa' : 'Nova despesa'}
                subtitle="Preencha os detalhes da despesa corporativa"
            />

            <FeedbackAlert error={error} />

            <Card variant="outlined">
                <CardContent className="p-6">
                    <form
                        onSubmit={handleSubmit}
                        className="flex flex-col gap-4"
                    >
                        <TextField
                            label="Título"
                            value={title}
                            onChange={(e) => setTitle(e.target.value)}
                            required
                            fullWidth
                        />
                        <TextField
                            label="Descrição"
                            value={description}
                            onChange={(e) => setDescription(e.target.value)}
                            multiline
                            rows={3}
                            required
                            fullWidth
                        />
                        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                            <TextField
                                label="Valor (R$)"
                                type="number"
                                slotProps={{
                                    htmlInput: { step: '0.01', min: '0.01' },
                                }}
                                value={amount}
                                onChange={(e) => setAmount(e.target.value)}
                                required
                                fullWidth
                            />
                            <TextField
                                select
                                label="Categoria"
                                value={category}
                                onChange={(e) => setCategory(e.target.value)}
                                required
                                fullWidth
                            >
                                {CATEGORIES.map((cat) => (
                                    <MenuItem key={cat} value={cat}>
                                        {cat}
                                    </MenuItem>
                                ))}
                            </TextField>
                        </div>

                        <div className="mt-2 flex justify-end gap-3">
                            <Button
                                component={RouterLink}
                                to="/expenses"
                                disabled={loading}
                            >
                                Cancelar
                            </Button>
                            <Button
                                type="submit"
                                variant="contained"
                                disabled={loading}
                            >
                                {loading ? 'Salvando...' : 'Salvar despesa'}
                            </Button>
                        </div>
                    </form>
                </CardContent>
            </Card>
        </div>
    )
}
