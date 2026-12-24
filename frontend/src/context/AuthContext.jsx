import { createContext, useContext, useEffect, useMemo, useState } from 'react';
import {
  changePassword as changePasswordRequest,
  clearAuthToken,
  getAuthToken,
  getCurrentUser,
  loginAccount,
  logoutAccount,
  registerAccount,
} from '../services/api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const token = getAuthToken();

    if (!token) {
      setIsLoading(false);
      return;
    }

    getCurrentUser()
      .then(setUser)
      .catch(() => {
        clearAuthToken();
        setUser(null);
      })
      .finally(() => setIsLoading(false));
  }, []);

  const login = async (credentials) => {
    const result = await loginAccount(credentials);
    setUser(result.user);
    return result.user;
  };

  const register = async (account) => {
    const result = await registerAccount(account);
    setUser(result.user);
    return result.user;
  };

  const logout = async () => {
    await logoutAccount();
    setUser(null);
  };

  const refreshUser = async () => {
    const currentUser = await getCurrentUser();
    setUser(currentUser);
    return currentUser;
  };

  const value = useMemo(() => ({
    user,
    isAuthenticated: Boolean(user),
    isLoading,
    login,
    register,
    logout,
    refreshUser,
    changePassword: changePasswordRequest,
  }), [user, isLoading]);

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error('useAuth must be used inside AuthProvider.');
  }

  return context;
}
