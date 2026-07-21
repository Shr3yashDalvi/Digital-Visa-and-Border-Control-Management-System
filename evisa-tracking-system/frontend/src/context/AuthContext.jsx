import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { fetchCurrentUser, loginUser, registerUser } from "../api/auth.js";
import {
  clearAuth,
  getStoredUser,
  getToken,
  saveAuth,
} from "../utils/auth.js";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(getStoredUser);
  const [loading, setLoading] = useState(true);

  const logout = useCallback(() => {
    clearAuth();
    setUser(null);
  }, []);

  const login = useCallback(async (credentials) => {
    const data = await loginUser(credentials);
    saveAuth(data.access_token, data.user);
    setUser(data.user);
    return data.user;
  }, []);

  const register = useCallback(async (userData) => {
    try {
      await registerUser(userData);
    } catch (error) {
      error.authStep = "register";
      throw error;
    }

    try {
      return await login({ email: userData.email, password: userData.password });
    } catch (error) {
      error.authStep = "auto-login";
      throw error;
    }
  }, [login]);

  useEffect(() => {
    const restoreSession = async () => {
      const token = getToken();
      if (!token) {
        setLoading(false);
        return;
      }

      try {
        const currentUser = await fetchCurrentUser();
        saveAuth(token, currentUser);
        setUser(currentUser);
      } catch {
        logout();
      } finally {
        setLoading(false);
      }
    };

    restoreSession();
  }, [logout]);

  const value = useMemo(
    () => ({
      user,
      loading,
      isAuthenticated: Boolean(user),
      login,
      register,
      logout,
    }),
    [user, loading, login, register, logout],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used inside AuthProvider");
  }
  return context;
}
