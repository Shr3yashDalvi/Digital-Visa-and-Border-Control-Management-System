import { useEffect, useMemo, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { fetchMyDocuments, uploadDocument } from "../api/documents.js";
import { fetchMyApplication } from "../api/visa.js";
import EmptyState from "../components/EmptyState.jsx";
import ErrorAlert from "../components/ErrorAlert.jsx";
import LoadingSpinner from "../components/LoadingSpinner.jsx";
import StatusBadge from "../components/StatusBadge.jsx";
import TravellerLayout from "../components/TravellerLayout.jsx";
import { getErrorMessage } from "../utils/auth.js";
import { formatDateTime, formatLabel, getUploadUrl } from "../utils/format.js";

const DOCUMENT_TYPES = [
  { value: "passport", label: "Passport" },
  { value: "photo", label: "Photo" },
  { value: "insurance", label: "Travel Insurance" },
  { value: "ticket", label: "Flight Ticket" },
  { value: "hotel", label: "Hotel Booking" },
  { value: "bank_statement", label: "Bank Statement" },
];

const UPLOAD_ALLOWED_STATUSES = ["SUBMITTED", "DOCUMENTS_PENDING", "UNDER_REVIEW"];
const MAX_UPLOAD_SIZE_MB = 5;

function getDocumentLabel(documentType) {
  return (
    DOCUMENT_TYPES.find((type) => type.value === documentType)?.label ||
    formatLabel(documentType)
  );
}

function getStatusDisplay(doc) {
  if (!doc) {
    return { label: "Not Uploaded", status: null };
  }
  if (doc.status === "PENDING") {
    return { label: "Pending", status: doc.status };
  }
  if (doc.status === "VERIFIED") {
    return { label: "Verified", status: doc.status };
  }
  if (doc.status === "REJECTED") {
    return { label: "Rejected", status: doc.status };
  }
  return { label: formatLabel(doc.status), status: doc.status };
}

export default function DocumentUpload() {
  const [documents, setDocuments] = useState([]);
  const [applicationStatus, setApplicationStatus] = useState(null);
  const [documentType, setDocumentType] = useState("");
  const [file, setFile] = useState(null);
  const [helperText, setHelperText] = useState("");
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [noApplication, setNoApplication] = useState(false);

  const fileInputRef = useRef(null);
  const uploadFormRef = useRef(null);

  const documentsByType = useMemo(() => {
    const map = {};
    documents.forEach((doc) => {
      map[doc.document_type] = doc;
    });
    return map;
  }, [documents]);

  const rejectedDocuments = useMemo(
    () => documents.filter((doc) => doc.status === "REJECTED"),
    [documents],
  );

  const selectedLabel = documentType ? getDocumentLabel(documentType) : "";
  const selectedDocument = documentType ? documentsByType[documentType] : null;
  const canUpload = UPLOAD_ALLOWED_STATUSES.includes(applicationStatus);
  const isActive = applicationStatus === "ACTIVE";

  const loadPageData = async () => {
    setLoading(true);
    setError("");
    setNoApplication(false);

    try {
      const [docs, application] = await Promise.all([
        fetchMyDocuments(),
        fetchMyApplication(),
      ]);
      setDocuments(docs);
      setApplicationStatus(application.application_status);
    } catch (err) {
      if (err?.response?.status === 404) {
        setNoApplication(true);
      } else {
        setError(getErrorMessage(err, "Failed to load documents"));
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadPageData();
  }, []);

  const selectDocumentForUpload = (typeValue, options = {}) => {
    const label = getDocumentLabel(typeValue);
    setDocumentType(typeValue);
    setFile(null);
    setSuccess("");
    setError("");

    if (options.isRejected) {
      setHelperText(`Please choose a corrected file for ${label}.`);
    } else {
      setHelperText(`Selected document: ${label}`);
    }

    requestAnimationFrame(() => {
      uploadFormRef.current?.scrollIntoView({ behavior: "smooth", block: "center" });
      if (fileInputRef.current) {
        fileInputRef.current.value = "";
        fileInputRef.current.focus();
      }
    });
  };

  const handleSubmit = async (event) => {
    event.preventDefault();

    if (!canUpload) {
      setError("Document uploads are locked for the current application status.");
      return;
    }

    if (!documentType) {
      setError("Select a document from the checklist to upload.");
      return;
    }

    if (!file) {
      setError("Please choose a file to upload.");
      return;
    }

    setError("");
    setSuccess("");
    setUploading(true);

    try {
      const wasReupload = Boolean(documentsByType[documentType]);
      await uploadDocument(documentType, file);
      const label = getDocumentLabel(documentType);
      setSuccess(
        wasReupload
          ? `${label} re-uploaded successfully and is pending admin review.`
          : `${label} uploaded successfully and is pending admin review.`,
      );
      setFile(null);
      setHelperText("");
      if (fileInputRef.current) {
        fileInputRef.current.value = "";
      }
      await loadPageData();
    } catch (err) {
      setError(getErrorMessage(err, "Upload failed"));
    } finally {
      setUploading(false);
    }
  };

  if (loading) {
    return (
      <TravellerLayout>
        <LoadingSpinner label="Loading documents..." />
      </TravellerLayout>
    );
  }

  if (noApplication) {
    return (
      <TravellerLayout
        title="Upload Documents"
        subtitle="Submit all required documents for visa verification."
      >
        <EmptyState
          title="Apply for a visa first"
          description="You need a visa application before uploading documents."
          action={
            <Link to="/traveller/apply" className="btn-primary">
              Apply now
            </Link>
          }
        />
      </TravellerLayout>
    );
  }

  return (
    <TravellerLayout
      title="Upload Documents"
      subtitle="Submit all required documents for visa verification."
    >
      <div className="space-y-6">
        <ErrorAlert message={error} onRetry={loadPageData} />
        {success && (
          <div className="rounded-lg border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-800">
            {success}
          </div>
        )}

        {rejectedDocuments.length > 0 && canUpload && (
          <div className="rounded-xl border border-red-300 bg-red-50 px-5 py-4">
            <p className="font-semibold text-red-900">
              Action required:{" "}
              {rejectedDocuments.length === 1
                ? "1 document needs correction"
                : `${rejectedDocuments.length} documents need correction`}
            </p>
            <div className="mt-4 space-y-3">
              {rejectedDocuments.map((doc) => {
                const label = getDocumentLabel(doc.document_type);
                return (
                  <div
                    key={doc.id}
                    className="rounded-lg border border-red-200 bg-white px-4 py-3"
                  >
                    <p className="font-medium text-red-900">{label} was rejected</p>
                    <p className="mt-1 text-sm text-red-700">
                      Reason: {doc.rejection_reason || "Not specified"}
                    </p>
                    <p className="mt-1 text-sm text-slate-600">
                      Please upload a corrected {label} document as per the required format.
                    </p>
                    <button
                      type="button"
                      onClick={() =>
                        selectDocumentForUpload(doc.document_type, { isRejected: true })
                      }
                      className="btn-danger mt-3"
                    >
                      Re-upload {label}
                    </button>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {isActive && (
          <div className="rounded-xl border border-emerald-200 bg-emerald-50 px-5 py-4 text-sm text-emerald-900">
            Your visa is already active. Document changes are locked.
          </div>
        )}

        {!canUpload && !isActive && (
          <div className="rounded-xl border border-slate-200 bg-slate-50 px-5 py-4 text-sm text-slate-700">
            Document uploads are locked because this application is{" "}
            <span className="font-semibold">{formatLabel(applicationStatus)}</span>.
          </div>
        )}

        <div className="grid gap-6 lg:grid-cols-2">
          <section className="portal-card">
            <h2 className="portal-section-title">Required Documents Checklist</h2>
            <p className="mt-1 text-sm text-slate-600">
              Select a document to upload or re-upload. Status updates after admin review.
            </p>

            <ul className="mt-4 space-y-3">
              {DOCUMENT_TYPES.map((type) => {
                const doc = documentsByType[type.value];
                const display = getStatusDisplay(doc);
                const isRejected = doc?.status === "REJECTED";
                const isPending = doc?.status === "PENDING";
                const isVerified = doc?.status === "VERIFIED";
                const isSelected = documentType === type.value;

                return (
                  <li
                    key={type.value}
                    className={`rounded-lg border px-4 py-3 ${
                      isRejected
                        ? "border-red-200 bg-red-50"
                        : isSelected
                          ? "border-blue-300 bg-blue-50"
                          : "border-slate-200 bg-white"
                    }`}
                  >
                    <div className="flex flex-wrap items-center justify-between gap-3">
                      <div>
                        <p className="font-medium text-slate-900">{type.label}</p>
                        <div className="mt-1 flex flex-wrap items-center gap-2">
                          {display.status ? (
                            <StatusBadge status={display.status} />
                          ) : (
                            <span className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                              Not Uploaded
                            </span>
                          )}
                        </div>
                        {isRejected && (
                          <p className="mt-2 text-sm text-red-700">
                            Reason: {doc.rejection_reason || "Not specified"}
                          </p>
                        )}
                        {isPending && (
                          <p className="mt-2 text-sm text-amber-700">
                            Pending admin review
                          </p>
                        )}
                      </div>

                      <div className="flex flex-wrap gap-2">
                        {!doc && canUpload && (
                          <button
                            type="button"
                            onClick={() => selectDocumentForUpload(type.value)}
                            className="btn-primary px-3 py-1.5 text-xs"
                          >
                            Upload {type.label}
                          </button>
                        )}

                        {isPending && canUpload && (
                          <button
                            type="button"
                            onClick={() => selectDocumentForUpload(type.value)}
                            className="btn-secondary px-3 py-1.5 text-xs"
                          >
                            Replace file
                          </button>
                        )}

                        {isVerified && doc?.file_url && (
                          <a
                            href={getUploadUrl(doc.file_url)}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="btn-secondary px-3 py-1.5 text-xs"
                          >
                            View file
                          </a>
                        )}

                        {isRejected && canUpload && (
                          <button
                            type="button"
                            onClick={() =>
                              selectDocumentForUpload(type.value, { isRejected: true })
                            }
                            className="btn-danger px-3 py-1.5 text-xs"
                          >
                            Re-upload
                          </button>
                        )}
                      </div>
                    </div>
                  </li>
                );
              })}
            </ul>

            <div className="mt-5 rounded-lg border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-700">
              <p className="font-semibold text-slate-900">Upload Requirements</p>
              <ul className="mt-2 list-disc space-y-1 pl-5">
                <li>Accepted formats: PDF, JPG, JPEG, PNG</li>
                <li>Max file size: {MAX_UPLOAD_SIZE_MB} MB</li>
                <li>Upload clear scanned copies only</li>
                <li>Rejected documents can be re-uploaded</li>
              </ul>
            </div>
          </section>

          <section ref={uploadFormRef} className="portal-card">
            <h2 className="portal-section-title">
              {selectedDocument?.status === "REJECTED"
                ? "Re-upload Document"
                : "Upload Document"}
            </h2>

            {!canUpload ? (
              <p className="mt-4 text-sm text-slate-600">
                {isActive
                  ? "Your visa is already active. Document changes are locked."
                  : "Uploads are not available for the current application status."}
              </p>
            ) : (
              <form onSubmit={handleSubmit} className="mt-4 space-y-4">
                {!documentType ? (
                  <p className="rounded-lg border border-dashed border-slate-300 bg-slate-50 px-4 py-6 text-center text-sm text-slate-600">
                    Select a document from the checklist to upload.
                  </p>
                ) : (
                  <>
                    <div className="rounded-lg border border-blue-200 bg-blue-50 px-4 py-3 text-sm">
                      <p className="text-slate-600">Selected document</p>
                      <p className="mt-1 text-base font-semibold text-slate-900">
                        {selectedLabel}
                      </p>
                      {selectedDocument?.status === "REJECTED" && (
                        <p className="mt-2 text-red-700">
                          Reason for rejection:{" "}
                          {selectedDocument.rejection_reason || "Not specified"}
                        </p>
                      )}
                      {helperText && (
                        <p className="mt-2 text-blue-800">{helperText}</p>
                      )}
                    </div>

                    <div>
                      <label
                        htmlFor="document_type"
                        className="mb-1 block text-sm font-medium text-slate-700"
                      >
                        Document type (optional override)
                      </label>
                      <select
                        id="document_type"
                        value={documentType}
                        onChange={(event) =>
                          selectDocumentForUpload(event.target.value)
                        }
                        className="input-field"
                      >
                        {DOCUMENT_TYPES.map((type) => (
                          <option key={type.value} value={type.value}>
                            {type.label}
                          </option>
                        ))}
                      </select>
                    </div>

                    <div>
                      <label
                        htmlFor="file"
                        className="mb-1 block text-sm font-medium text-slate-700"
                      >
                        File
                      </label>
                      <input
                        id="file"
                        ref={fileInputRef}
                        name="file"
                        type="file"
                        accept=".pdf,.jpg,.jpeg,.png"
                        required
                        onChange={(event) =>
                          setFile(event.target.files?.[0] || null)
                        }
                        className="input-field file:mr-3 file:rounded-md file:border-0 file:bg-slate-100 file:px-3 file:py-1.5 file:text-sm file:font-medium"
                      />
                      {file && (
                        <p className="mt-1 text-xs text-slate-500">
                          Chosen file: {file.name}
                        </p>
                      )}
                    </div>

                    <button
                      type="submit"
                      disabled={uploading}
                      className="btn-primary w-full"
                    >
                      {uploading
                        ? "Uploading..."
                        : selectedDocument?.status === "REJECTED"
                          ? `Upload corrected ${selectedLabel}`
                          : `Upload ${selectedLabel}`}
                    </button>
                  </>
                )}
              </form>
            )}
          </section>
        </div>

        <section className="portal-card">
          <h2 className="portal-section-title">Uploaded Documents</h2>
          {documents.length === 0 ? (
            <p className="mt-4 text-sm text-slate-500">No documents uploaded yet.</p>
          ) : (
            <ul className="mt-4 space-y-3">
              {documents.map((doc) => {
                const label = getDocumentLabel(doc.document_type);
                return (
                  <li
                    key={doc.id}
                    className="rounded-lg border border-slate-200 px-4 py-3"
                  >
                    <div className="flex flex-wrap items-start justify-between gap-3">
                      <div>
                        <p className="font-medium text-slate-800">{label}</p>
                        <p className="mt-1 text-xs text-slate-500">
                          Uploaded {formatDateTime(doc.uploaded_at)}
                        </p>
                        {doc.status === "REJECTED" && (
                          <p className="mt-2 text-sm text-red-700">
                            Rejected: {doc.rejection_reason || "Not specified"}
                          </p>
                        )}
                      </div>
                      <div className="flex flex-wrap items-center gap-2">
                        <StatusBadge status={doc.status} />
                        {doc.file_url && (
                          <a
                            href={getUploadUrl(doc.file_url)}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="btn-secondary px-3 py-1.5 text-xs"
                          >
                            View file
                          </a>
                        )}
                        {doc.status === "REJECTED" && canUpload && (
                          <button
                            type="button"
                            onClick={() =>
                              selectDocumentForUpload(doc.document_type, {
                                isRejected: true,
                              })
                            }
                            className="btn-danger px-3 py-1.5 text-xs"
                          >
                            Re-upload
                          </button>
                        )}
                      </div>
                    </div>
                  </li>
                );
              })}
            </ul>
          )}
        </section>
      </div>
    </TravellerLayout>
  );
}
