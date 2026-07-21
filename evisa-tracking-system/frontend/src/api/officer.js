import api from "./axios.js";

export async function verifyVisaCode(code) {
  const response = await api.get(`/officer/verify/${code}`);
  return response.data;
}

export async function recordEntry(payload) {
  const response = await api.post("/officer/record-entry", payload);
  return response.data;
}

export async function recordExit(payload) {
  const response = await api.post("/officer/record-exit", payload);
  return response.data;
}
