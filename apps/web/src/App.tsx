import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { ProtectedRoute } from './components/AppLayout'
import { AuthProvider } from './hooks/useAuth'
import DashboardPage from './pages/Dashboard'
import ExpenseFormPage from './pages/ExpenseForm'
import ExpenseListPage from './pages/ExpenseList'
import LoginPage from './pages/Login'

export default function App() {
    return (
        <AuthProvider>
            <BrowserRouter>
                <Routes>
                    <Route path="/login" element={<LoginPage />} />
                    <Route
                        path="/dashboard"
                        element={
                            <ProtectedRoute allowedRoles={['manager']}>
                                <DashboardPage />
                            </ProtectedRoute>
                        }
                    />
                    <Route
                        path="/expenses"
                        element={
                            <ProtectedRoute>
                                <ExpenseListPage />
                            </ProtectedRoute>
                        }
                    />
                    <Route
                        path="/expenses/new"
                        element={
                            <ProtectedRoute>
                                <ExpenseFormPage />
                            </ProtectedRoute>
                        }
                    />
                    <Route
                        path="/expenses/:id/edit"
                        element={
                            <ProtectedRoute>
                                <ExpenseFormPage />
                            </ProtectedRoute>
                        }
                    />
                    <Route
                        path="*"
                        element={<Navigate to="/login" replace />}
                    />
                </Routes>
            </BrowserRouter>
        </AuthProvider>
    )
}
