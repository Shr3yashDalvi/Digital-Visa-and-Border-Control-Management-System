/** Build a full URL for files served by the FastAPI /uploads mount. */
export function getBackendFileUrl(path) {
  if (!path) {
    return null;
  }
  if (path.startsWith("http")) {
    return path;
  }

  const apiUrl =
    import.meta.env.VITE_API_BASE_URL ||
    import.meta.env.VITE_API_URL ||
    "http://localhost:8000/api/v1";
  const baseUrl = apiUrl.replace(/\/api\/v1\/?$/, "");
  const normalized = path.replace(/\\/g, "/").replace(/^\//, "");
  return `${baseUrl}/${normalized}`;
}

/** Alias used by admin document links. */
export const getUploadUrl = getBackendFileUrl;

export function formatDate(value) {
  if (!value) {
    return "—";
  }
  return new Date(value).toLocaleDateString();
}

export function formatDateTime(value) {
  if (!value) {
    return "—";
  }
  return new Date(value).toLocaleString();
}

export function formatLabel(value) {
  if (!value) {
    return "—";
  }
  return String(value).replace(/_/g, " ");
}
