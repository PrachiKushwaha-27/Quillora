import type {
  AccountPersona,
  DashboardSummary,
  HealthStatus,
  TokenResponse,
  User,
} from "../types/api";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1";

const ACCESS_KEY = "novelnest_access_token";
const REFRESH_KEY = "novelnest_refresh_token";

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

export function getStoredTokens() {
  return {
    accessToken: localStorage.getItem(ACCESS_KEY),
    refreshToken: localStorage.getItem(REFRESH_KEY),
  };
}

export function storeTokens(access: string, refresh: string) {
  localStorage.setItem(ACCESS_KEY, access);
  localStorage.setItem(REFRESH_KEY, refresh);
}

export function clearTokens() {
  localStorage.removeItem(ACCESS_KEY);
  localStorage.removeItem(REFRESH_KEY);
}

async function parseError(res: Response): Promise<string> {
  try {
    const data = await res.json();
    if (typeof data?.detail === "string") return data.detail;
    if (Array.isArray(data?.detail)) {
      return data.detail.map((item: { msg?: string }) => item.msg || "Validation error").join(", ");
    }
  } catch {
    // Fallback to HTTP status text
  }
  return res.statusText || "Request failed";
}

async function request<T>(
  path: string,
  options: RequestInit = {},
  retryOnUnauthorized = true
): Promise<T> {
  const { accessToken, refreshToken } = getStoredTokens();
  const headers = new Headers(options.headers);
  if (!headers.has("Content-Type") && options.body) {
    headers.set("Content-Type", "application/json");
  }
  if (accessToken) {
    headers.set("Authorization", `Bearer ${accessToken}`);
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  });

  if (response.status === 401 && retryOnUnauthorized && refreshToken) {
    const refreshed = await fetch(`${API_BASE_URL}/auth/refresh`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh_token: refreshToken }),
    });

    if (refreshed.ok) {
      const tokenBundle: TokenResponse = await refreshed.json();
      storeTokens(tokenBundle.access_token, tokenBundle.refresh_token);
      return request<T>(path, options, false);
    }
    clearTokens();
  }

  if (!response.ok) {
    const message = await parseError(response);
    throw new ApiError(message, response.status);
  }

  return response.json() as Promise<T>;
}

export const apiClient = {
  health(): Promise<HealthStatus> {
    return request<HealthStatus>("/health", {}, false);
  },

  register(payload: {
    email: string;
    username: string;
    password: string;
    display_name: string;
    persona: AccountPersona;
    favorite_genres: string[];
  }): Promise<TokenResponse> {
    return request<TokenResponse>(
      "/auth/register",
      {
        method: "POST",
        body: JSON.stringify(payload),
      },
      false
    );
  },

  login(payload: { identifier: string; password: string }): Promise<TokenResponse> {
    return request<TokenResponse>(
      "/auth/login",
      {
        method: "POST",
        body: JSON.stringify(payload),
      },
      false
    );
  },

  getMe(): Promise<User> {
    return request<User>("/auth/me");
  },

  updateProfile(payload: {
    display_name?: string;
    pen_name?: string | null;
    bio?: string | null;
    persona?: AccountPersona;
    favorite_genres?: string[];
    preferred_theme?: "dark" | "light";
    daily_word_goal?: number;
  }): Promise<User> {
    return request<User>("/auth/profile", {
      method: "PATCH",
      body: JSON.stringify(payload),
    });
  },

  getDashboard(): Promise<DashboardSummary> {
    return request<DashboardSummary>("/dashboard");
  },
};
