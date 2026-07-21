import api from "./axios.js";

export async function fetchNotifications() {
  const response = await api.get("/notifications");
  return response.data;
}

export async function markNotificationRead(notificationId) {
  const response = await api.patch(`/notifications/${notificationId}/read`);
  return response.data;
}
