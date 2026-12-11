import {
    createContext,
    createElement,
    ReactNode,
    useCallback,
    useContext,
    useEffect,
    useState,
} from 'react'
import { tokenStorage } from '../api/client'
import { authService } from '../api/services'
import { UserProfile } from '../api/types'

interface AuthContextValue {
    user: UserProfile | null
    initializing: boolean
    isManager: boolean
    isEmployee: boolean
    signIn: (username: string, password: string) => Promise<UserProfile>
    signOut: () => void
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined)

export function AuthProvider({ children }: { children: ReactNode }) {
    const [user, setUser] = useState<UserProfile | null>(null)
    const [initializing, setInitializing] = useState(true)

    useEffect(() => {
        const token = tokenStorage.getAccess()
        if (!token) {
            setInitializing(false)
            return
        }
        authService
            .me()
            .then(setUser)
            .catch(() => tokenStorage.clear())
            .finally(() => setInitializing(false))
    }, [])

    const signIn = useCallback(async (username: string, password: string) => {
        const tokens = await authService.login(username, password)
        tokenStorage.setTokens(tokens.access, tokens.refresh)
        const profile = await authService.me()
        setUser(profile)
        return profile
    }, [])

    const signOut = useCallback(() => {
        tokenStorage.clear()
        setUser(null)
    }, [])

    return createElement(
        AuthContext.Provider,
        {
            value: {
                user,
                initializing,
                isManager: user?.role === 'manager',
                isEmployee: user?.role === 'employee',
                signIn,
                signOut,
            },
        },
        children
    )
}

export function useAuth(): AuthContextValue {
    const ctx = useContext(AuthContext)
    if (!ctx) throw new Error('useAuth must be used inside AuthProvider')
    return ctx
}
