import api from "./axios.js";

export async function fetchMyDocuments() {
  const response = await api.get("/documents/my-documents");
  return response.data;
}

export async function uploadDocument(documentType, file) {
  const formData = new FormData();
  formData.append("document_type", documentType);
  formData.append("file", file);

  const response = await api.post("/documents/upload", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return response.data;
}
