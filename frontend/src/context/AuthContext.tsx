import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState,
} from "react";
import {
  apiClient,
  clearTokens,
  getStoredTokens,
  storeTokens,
} from "../services/apiClient";
import type { AccountPersona, User } from "../types/api";
import { useTheme } from "./ThemeContext";

interface AuthContextValue {
  user: User | null;
  loading: boolean;
  login: (identifier: string, password: string) => Promise<void>;
  register: (payload: {
    email: string;
    username: string;
    password: string;
    display_name: string;
    persona: AccountPersona;
    favorite_genres: string[];
  }) => Promise<void>;
  logout: () => void;
  refreshUser: () => Promise<void>;
  setUserDirect: (user: User) => void;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const { setTheme } = useTheme();

  const applyUserTheme = useCallback(
    (u: User) => {
      if (u.profile?.preferred_theme === "light" || u.profile?.preferred_theme === "dark") {
        setTheme(u.profile.preferred_theme);
      }
    },
    [setTheme]
  );

  const refreshUser = useCallback(async () => {
    const { accessToken, refreshToken } = getStoredTokens();
    if (!accessToken && !refreshToken) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const me = await apiClient.getMe();
      setUser(me);
      applyUserTheme(me);
    } catch {
      clearTokens();
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, [applyUserTheme]);

  useEffect(() => {
    void refreshUser();
  }, [refreshUser]);

  const login = async (identifier: string, password: string) => {
    const res = await apiClient.login({ identifier, password });
    storeTokens(res.access_token, res.refresh_token);
    setUser(res.user);
    applyUserTheme(res.user);
  };

  const register = async (payload: {
    email: string;
    username: string;
    password: string;
    display_name: string;
    persona: AccountPersona;
    favorite_genres: string[];
  }) => {
    const res = await apiClient.register(payload);
    storeTokens(res.access_token, res.refresh_token);
    setUser(res.user);
    applyUserTheme(res.user);
  };

  const logout = () => {
    clearTokens();
    setUser(null);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        login,
        register,
        logout,
        refreshUser,
        setUserDirect: setUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
}
