import api from "./axios.js";

export async function fetchAllApplications() {
  const response = await api.get("/admin/applications");
  return response.data;
}

export async function fetchApplicationDetail(applicationId) {
  const response = await api.get(`/admin/applications/${applicationId}`);
  return response.data;
}

export async function verifyDocument(documentId) {
  const response = await api.post(`/admin/documents/${documentId}/verify`);
  return response.data;
}

export async function rejectDocument(documentId, rejectionReason) {
  const response = await api.post(`/admin/documents/${documentId}/reject`, {
    rejection_reason: rejectionReason,
  });
  return response.data;
}

export async function approveApplication(applicationId) {
  const response = await api.post(`/admin/applications/${applicationId}/approve`);
  return response.data;
}

export async function rejectApplication(applicationId, rejectionReason) {
  const response = await api.post(`/admin/applications/${applicationId}/reject`, {
    rejection_reason: rejectionReason,
  });
  return response.data;
}

export async function generateVisaCode(applicationId) {
  const response = await api.post(
    `/admin/applications/${applicationId}/generate-code`,
  );
  return response.data;
}

export async function forceStopVisa(applicationId, reason) {
  const response = await api.post(
    `/admin/applications/${applicationId}/force-stop`,
    { reason },
  );
  console.log("Force stop response:", response.data);
  return response.data;
}

export async function blockVisa(applicationId, reason) {
  const response = await api.post(`/admin/applications/${applicationId}/block`, {
    reason,
  });
  console.log("Block visa response:", response.data);
  return response.data;
}
