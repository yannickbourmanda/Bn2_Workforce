"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import { api, ApiError } from "@/lib/api";
import type { AppUser } from "@/lib/types";

type AuthState = "checking" | "authenticated" | "unauthenticated" | "error";
type AuthContextValue = {
  user: AppUser | null;
  state: AuthState;
  error: string | null;
  login: (username: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  refresh: () => Promise<void>;
};

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<AppUser | null>(null);
  const [state, setState] = useState<AuthState>("checking");
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    setState("checking");
    setError(null);
    try {
      const profile = await api<AppUser>("/auth/me");
      setUser(profile);
      setState("authenticated");
    } catch (reason) {
      if (reason instanceof ApiError && reason.status === 403) {
        setUser(null);
        setState("unauthenticated");
        return;
      }
      setUser(null);
      setState("error");
      setError(reason instanceof Error ? reason.message : "Could not verify your session.");
    }
  }, []);

  useEffect(() => {
    const publicAuthPaths = ["/login", "/forgot-password", "/register", "/reset-password"];
    if (typeof window !== "undefined" && publicAuthPaths.some((path) => window.location.pathname.startsWith(path))) {
      queueMicrotask(() => {
        setUser(null);
        setState("unauthenticated");
        setError(null);
      });
      return;
    }
    let active = true;
    api<AppUser>("/auth/me")
      .then((profile) => {
        if (!active) return;
        setUser(profile);
        setState("authenticated");
      })
      .catch((reason: unknown) => {
        if (!active) return;
        if (reason instanceof ApiError && reason.status === 403) {
          setUser(null);
          setState("unauthenticated");
          return;
        }
        setUser(null);
        setState("error");
        setError(reason instanceof Error ? reason.message : "Could not verify your session.");
      });
    return () => {
      active = false;
    };
  }, []);

  const login = useCallback(async (username: string, password: string) => {
    setError(null);
    const profile = await api<AppUser>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ username, password }),
    });
    setUser(profile);
    setState("authenticated");
  }, []);

  const logout = useCallback(async () => {
    await api<void>("/auth/logout", { method: "POST" });
    setUser(null);
    setState("unauthenticated");
  }, []);

  const value = useMemo(
    () => ({ user, state, error, login, logout, refresh }),
    [user, state, error, login, logout, refresh],
  );
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth must be used within AuthProvider.");
  return context;
}
