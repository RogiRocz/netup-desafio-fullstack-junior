import { ReactNode } from 'react'
import {
    Link as RouterLink,
    Navigate,
    useLocation,
    useNavigate,
} from 'react-router-dom'
import {
    AppBar,
    Box,
    Button,
    CircularProgress,
    Container,
    Toolbar,
    Typography,
} from '@mui/material'
import LogoutIcon from '@mui/icons-material/Logout'
import { Role } from '../api/types'
import { useAuth } from '../hooks/useAuth'

export function ProtectedRoute({
    children,
    allowedRoles,
}: {
    children: ReactNode
    allowedRoles?: Role[]
}) {
    const { user, initializing } = useAuth()

    if (initializing) {
        return (
            <div className="flex min-h-screen items-center justify-center">
                <CircularProgress />
            </div>
        )
    }

    if (!user) {
        return <Navigate to="/login" replace />
    }

    if (allowedRoles && (!user.role || !allowedRoles.includes(user.role))) {
        return <Navigate to="/expenses" replace />
    }

    return <AppLayout>{children}</AppLayout>
}

function AppLayout({ children }: { children: ReactNode }) {
    const { user, isManager, signOut } = useAuth()
    const location = useLocation()
    const navigate = useNavigate()

    const handleLogout = () => {
        signOut()
        navigate('/login')
    }

    const navItems = [
        ...(isManager ? [{ label: 'Dashboard', to: '/dashboard' }] : []),
        { label: 'Despesas', to: '/expenses' },
    ]

    return (
        <Box className="min-h-screen bg-slate-50">
            <AppBar
                position="static"
                color="default"
                elevation={1}
                className="bg-white"
            >
                <Container maxWidth="lg">
                    <Toolbar disableGutters className="flex justify-between">
                        <div className="flex items-center gap-6">
                            <Typography
                                variant="subtitle1"
                                className="font-bold text-slate-800"
                            >
                                Gestão de Despesas
                            </Typography>
                            <nav className="flex gap-2">
                                {navItems.map((item) => (
                                    <Button
                                        key={item.to}
                                        component={RouterLink}
                                        to={item.to}
                                        variant={
                                            location.pathname === item.to
                                                ? 'contained'
                                                : 'text'
                                        }
                                        size="small"
                                    >
                                        {item.label}
                                    </Button>
                                ))}
                            </nav>
                        </div>

                        <div className="flex items-center gap-3">
                            <Typography
                                variant="body2"
                                className="hidden text-slate-600 sm:block"
                            >
                                {user?.username} (
                                {isManager ? 'Gestor' : 'Colaborador'})
                            </Typography>
                            <Button
                                size="small"
                                color="inherit"
                                startIcon={<LogoutIcon />}
                                onClick={handleLogout}
                            >
                                Sair
                            </Button>
                        </div>
                    </Toolbar>
                </Container>
            </AppBar>

            <Container maxWidth="lg" className="py-8">
                {children}
            </Container>
        </Box>
    )
}
