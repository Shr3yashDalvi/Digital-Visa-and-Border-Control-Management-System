import api from "./axios.js";

export async function fetchTravellerDashboard() {
  const response = await api.get("/visa/dashboard");
  return response.data;
}

export async function fetchMyApplication() {
  const response = await api.get("/visa/my-application");
  return response.data;
}

export async function submitVisaApplication(payload) {
  const response = await api.post("/visa/apply", payload);
  return response.data;
}

export async function fetchStayCalculator() {
  const response = await api.get("/visa/stay-calculator");
  return response.data;
}
