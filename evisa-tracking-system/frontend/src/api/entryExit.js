import api from "./axios.js";

export async function fetchEntryExitHistory(userId) {
  const response = await api.get("/entry-exit/history", {
    params: userId ? { user_id: userId } : undefined,
  });
  return response.data;
}