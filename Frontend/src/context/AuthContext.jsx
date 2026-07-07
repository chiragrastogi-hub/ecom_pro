import { createContext, useContext, useEffect, useState } from "react";
import { tokenStore } from "../api/client";
import { authApi } from "../services";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  // Restore session on mount if a token exists.
  useEffect(() => {
    async function bootstrap() {
      if (tokenStore.access) {
        try {
          const me = await authApi.me();
          setUser(me);
        } catch {
          tokenStore.clear();
        }
      }
      setLoading(false);
    }
    bootstrap();
  }, []);

  // Global logout when a token refresh fails.
  useEffect(() => {
    const handler = () => {
      tokenStore.clear();
      setUser(null);
    };
    window.addEventListener("auth:logout", handler);
    return () => window.removeEventListener("auth:logout", handler);
  }, []);

  const login = async (email, password, remember = true) => {
    const data = await authApi.login(email, password);
    tokenStore.set(data);
    if (!remember) {
      // Session-only: still stored, but we could clear on unload if desired.
    }
    setUser(data.user);
    return data.user;
  };

  const register = async (payload) => {
    const data = await authApi.register(payload);
    tokenStore.set(data);
    setUser(data.user);
    return data.user;
  };

  const logout = () => {
    tokenStore.clear();
    setUser(null);
  };

  const updateUser = (partial) => setUser((prev) => ({ ...prev, ...partial }));

  const value = {
    user,
    loading,
    isAuthenticated: !!user,
    isAdmin: user?.role === "admin",
    login,
    register,
    logout,
    updateUser,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
