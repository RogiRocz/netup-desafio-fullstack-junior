import { FormEvent, useState } from 'react'
import { Navigate, useNavigate } from 'react-router-dom'
import { Button, Card, CardContent, TextField, Typography } from '@mui/material'
import { FeedbackAlert } from '../components/FeedbackAlert'
import { useAsyncAction } from '../hooks/useAsyncAction'
import { useAuth } from '../hooks/useAuth'

export default function LoginPage() {
    const { user, signIn } = useAuth()
    const navigate = useNavigate()
    const { loading, error, run } = useAsyncAction()

    const [username, setUsername] = useState('')
    const [password, setPassword] = useState('')

    if (user) {
        return (
            <Navigate
                to={user.role === 'manager' ? '/dashboard' : '/expenses'}
                replace
            />
        )
    }

    const handleSubmit = async (e: FormEvent) => {
        e.preventDefault()
        const profile = await run(() => signIn(username, password), {
            errorMessage: 'Usuário ou senha inválidos.',
        })
        if (profile) {
            navigate(profile.role === 'manager' ? '/dashboard' : '/expenses', {
                replace: true,
            })
        }
    }

    return (
        <div className="flex min-h-screen items-center justify-center bg-slate-100 px-4">
            <Card className="w-full max-w-sm shadow-md">
                <CardContent className="p-6">
                    <Typography
                        variant="h5"
                        component="h1"
                        className="mb-1 font-bold text-slate-800"
                    >
                        Entrar
                    </Typography>
                    <Typography variant="body2" className="mb-5 text-slate-500">
                        Sistema de gestão de despesas corporativas
                    </Typography>

                    <FeedbackAlert error={error} />

                    <form
                        onSubmit={handleSubmit}
                        className="flex flex-col gap-4"
                    >
                        <TextField
                            label="Usuário"
                            value={username}
                            onChange={(e) => setUsername(e.target.value)}
                            required
                            fullWidth
                            autoFocus
                        />
                        <TextField
                            label="Senha"
                            type="password"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            required
                            fullWidth
                        />
                        <Button
                            type="submit"
                            variant="contained"
                            size="large"
                            disabled={loading}
                            fullWidth
                        >
                            {loading ? 'Entrando...' : 'Acessar'}
                        </Button>
                    </form>
                </CardContent>
            </Card>
        </div>
    )
}
