const TOKEN_KEY = "token";
const USER_KEY = "user";

export function saveAuth(token, user) {
  localStorage.setItem(TOKEN_KEY, token);
  localStorage.setItem(USER_KEY, JSON.stringify(user));
}

export function clearAuth() {
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(USER_KEY);
}

export function getToken() {
  return localStorage.getItem(TOKEN_KEY);
}

export function getStoredUser() {
  const raw = localStorage.getItem(USER_KEY);
  if (!raw) {
    return null;
  }

  try {
    return JSON.parse(raw);
  } catch {
    clearAuth();
    return null;
  }
}

/** Return dashboard path based on user role from the API. */
export function getDashboardPath(role) {
  switch (role) {
    case "admin":
      return "/admin/dashboard";
    case "officer":
      return "/officer/verify";
    case "traveller":
    default:
      return "/traveller/dashboard";
  }
}

/** Extract a readable error message from Axios / FastAPI errors. */
export function getErrorMessage(error, fallback = "Something went wrong") {
  const detail = error?.response?.data?.detail;

  if (typeof detail === "string") {
    return detail;
  }

  if (Array.isArray(detail) && detail.length > 0) {
    return detail.map((item) => item.msg || JSON.stringify(item)).join(", ");
  }

  return error?.message || fallback;
}
