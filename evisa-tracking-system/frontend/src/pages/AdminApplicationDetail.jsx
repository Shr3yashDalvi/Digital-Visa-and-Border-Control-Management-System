import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import {
  approveApplication,
  blockVisa,
  fetchApplicationDetail,
  forceStopVisa,
  generateVisaCode,
  rejectApplication,
  rejectDocument,
  verifyDocument,
} from "../api/admin.js";
import AdminLayout from "../components/AdminLayout.jsx";
import ErrorAlert from "../components/ErrorAlert.jsx";
import LoadingSpinner from "../components/LoadingSpinner.jsx";
import StatusBadge from "../components/StatusBadge.jsx";
import SuccessAlert from "../components/SuccessAlert.jsx";
import { getErrorMessage } from "../utils/auth.js";
import {
  formatDate,
  formatDateTime,
  formatLabel,
  getUploadUrl,
} from "../utils/format.js";

const REVIEW_STATUSES = ["SUBMITTED", "DOCUMENTS_PENDING", "UNDER_REVIEW"];
const FINALIZED_STATUSES = ["REJECTED", "EXPIRED", "BLOCKED"];

export default function AdminApplicationDetail() {
  const { applicationId } = useParams();
  const [application, setApplication] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [busyAction, setBusyAction] = useState("");
  const [rejectingDocId, setRejectingDocId] = useState(null);
  const [docRejectReason, setDocRejectReason] = useState("");
  const [appRejectReason, setAppRejectReason] = useState("");
  const [showAppReject, setShowAppReject] = useState(false);

  const loadDetail = async ({ silent = false } = {}) => {
    if (!silent) {
      setLoading(true);
    }
    setError("");

    try {
      const data = await fetchApplicationDetail(applicationId);
      setApplication(data);
    } catch (err) {
      setError(getErrorMessage(err, "Failed to load application"));
    } finally {
      if (!silent) {
        setLoading(false);
      }
    }
  };

  useEffect(() => {
    loadDetail();
  }, [applicationId]);

  const runAction = async (actionKey, actionFn, successMessage) => {
    setBusyAction(actionKey);
    setError("");
    setSuccess("");

    try {
      const response = await actionFn();
      console.log(`${actionKey} response:`, response);
      setSuccess(successMessage || "Action completed successfully.");
      await loadDetail({ silent: true });
    } catch (err) {
      console.log("Admin action error:", err.response?.data || err);
      setError(getErrorMessage(err, "Action failed"));
    } finally {
      setBusyAction("");
    }
  };

  const handleVerifyDocument = (documentId) => {
    runAction(`verify-${documentId}`, () => verifyDocument(documentId));
  };

  const handleRejectDocument = async (documentId) => {
    if (docRejectReason.trim().length < 3) {
      setError("Document rejection reason must be at least 3 characters.");
      return;
    }

    await runAction(`reject-doc-${documentId}`, () =>
      rejectDocument(documentId, docRejectReason.trim()),
    );
    setRejectingDocId(null);
    setDocRejectReason("");
  };

  const handleApprove = () => {
    runAction("approve", () => approveApplication(applicationId));
  };

  const handleRejectApplication = async () => {
    if (appRejectReason.trim().length < 3) {
      setError("Application rejection reason must be at least 3 characters.");
      return;
    }

    await runAction("reject-app", () =>
      rejectApplication(applicationId, appRejectReason.trim()),
    );
    setShowAppReject(false);
    setAppRejectReason("");
  };

  const handleGenerateCode = () => {
    runAction(
      "generate-code",
      () => generateVisaCode(applicationId),
      "Visa code and QR generated successfully.",
    );
  };

  const handleForceStop = () => {
    if (!window.confirm("Force-stop this active visa? Entry will be denied.")) {
      return;
    }

    const reason = window.prompt("Enter reason for force-stopping this visa:");
    if (reason === null) {
      return;
    }
    if (!reason.trim() || reason.trim().length < 3) {
      setError("Force-stop reason is required (minimum 3 characters).");
      return;
    }

    runAction(
      "force-stop",
      () => forceStopVisa(applicationId, reason.trim()),
      "Visa force-stopped successfully.",
    );
  };

  const handleBlockVisa = () => {
    if (!window.confirm("Block this active visa? Entry will be denied.")) {
      return;
    }

    const reason = window.prompt("Enter reason for blocking this visa:");
    if (reason === null) {
      return;
    }
    if (!reason.trim() || reason.trim().length < 3) {
      setError("Block reason is required (minimum 3 characters).");
      return;
    }

    runAction(
      "block",
      () => blockVisa(applicationId, reason.trim()),
      "Visa blocked successfully.",
    );
  };

  const handleCopyCode = async (code) => {
    try {
      await navigator.clipboard.writeText(code);
      setSuccess(`Code ${code} copied to clipboard.`);
    } catch {
      setError("Unable to copy code. Please copy manually.");
    }
  };

  if (loading) {
    return (
      <AdminLayout>
        <LoadingSpinner label="Loading application details..." />
      </AdminLayout>
    );
  }

  if (!application) {
    return (
      <AdminLayout title="Application not found">
        <ErrorAlert message={error || "Application could not be loaded."} />
        <Link to="/admin/dashboard" className="portal-link mt-4 inline-flex text-sm">
          Back to applications
        </Link>
      </AdminLayout>
    );
  }

  const status = application.application_status;
  const canEditDocuments = REVIEW_STATUSES.includes(status);
  const canReviewApplication = REVIEW_STATUSES.includes(status);
  const allDocsVerified =
    application.documents.length > 0 &&
    application.documents.every((doc) => doc.status === "VERIFIED");
  const canApprove = canReviewApplication && allDocsVerified;
  const canGenerateCode = status === "APPROVED";
  const isActive = status === "ACTIVE";
  const isFinalized = FINALIZED_STATUSES.includes(status);
  const visaCode = application.visa_code;
  const qrUrl = getUploadUrl(visaCode?.qr_code_url);

  return (
    <AdminLayout
      title={`Application #${application.id}`}
      subtitle={`${application.traveller.name} — ${application.country}`}
    >
      <div className="space-y-6">
        <Link to="/admin/dashboard" className="portal-link inline-flex text-sm">
          Back to applications
        </Link>

        <ErrorAlert message={error} onRetry={loadDetail} />
        <SuccessAlert message={success} />

        <div className="grid gap-4 lg:grid-cols-3">
          <section className="portal-card lg:col-span-2">
            <div className="flex flex-wrap items-center gap-3">
              <h2 className="portal-section-title">Application</h2>
              <StatusBadge status={status} />
            </div>
            <dl className="mt-4 grid gap-3 text-sm sm:grid-cols-2">
              <div>
                <dt className="text-slate-500">Visa type</dt>
                <dd className="font-medium">{application.visa_type}</dd>
              </div>
              <div>
                <dt className="text-slate-500">Travel dates</dt>
                <dd className="font-medium">
                  {formatDate(application.travel_start_date)} →{" "}
                  {formatDate(application.travel_end_date)}
                </dd>
              </div>
              <div>
                <dt className="text-slate-500">Issue date</dt>
                <dd className="font-medium">{formatDate(application.issue_date)}</dd>
              </div>
              <div>
                <dt className="text-slate-500">Expiry date</dt>
                <dd className="font-medium">{formatDate(application.expiry_date)}</dd>
              </div>
              <div className="sm:col-span-2">
                <dt className="text-slate-500">Travel purpose</dt>
                <dd className="font-medium">{application.travel_purpose}</dd>
              </div>
              <div className="sm:col-span-2">
                <dt className="text-slate-500">Submitted</dt>
                <dd className="font-medium">{formatDateTime(application.created_at)}</dd>
              </div>
            </dl>
          </section>

          <section className="portal-card">
            <h2 className="portal-section-title">Traveller</h2>
            <dl className="mt-4 space-y-3 text-sm">
              <div>
                <dt className="text-slate-500">Name</dt>
                <dd className="font-medium">{application.traveller.name}</dd>
              </div>
              <div>
                <dt className="text-slate-500">Email</dt>
                <dd className="font-medium">{application.traveller.email}</dd>
              </div>
              <div>
                <dt className="text-slate-500">Passport</dt>
                <dd className="font-medium">
                  {application.traveller.passport_number || "—"}
                </dd>
              </div>
              <div>
                <dt className="text-slate-500">Nationality</dt>
                <dd className="font-medium">
                  {application.traveller.nationality || "—"}
                </dd>
              </div>
            </dl>
          </section>
        </div>

        <section className="portal-card">
          <h2 className="portal-section-title">Documents</h2>
          {application.documents.length === 0 ? (
            <p className="mt-4 text-sm text-slate-500">No documents uploaded.</p>
          ) : (
            <ul className="mt-4 space-y-4">
              {application.documents.map((doc) => (
                <li key={doc.id} className="rounded-lg border border-slate-200 px-4 py-4">
                  <div className="flex flex-wrap items-start justify-between gap-3">
                    <div>
                      <p className="font-medium capitalize text-slate-800">
                        {formatLabel(doc.document_type)}
                      </p>
                      <p className="mt-1 text-xs text-slate-500">
                        Uploaded {formatDateTime(doc.uploaded_at)}
                      </p>
                      {doc.rejection_reason && (
                        <p className="mt-2 text-sm text-red-600">
                          Rejected: {doc.rejection_reason}
                        </p>
                      )}
                    </div>
                    <StatusBadge status={doc.status} />
                  </div>

                  <div className="mt-3 flex flex-wrap gap-2">
                    {canEditDocuments && doc.status !== "VERIFIED" && (
                      <button
                        type="button"
                        onClick={() => handleVerifyDocument(doc.id)}
                        disabled={busyAction === `verify-${doc.id}`}
                        className="btn-success px-3 py-1.5 text-xs"
                      >
                        {busyAction === `verify-${doc.id}` ? "Verifying..." : "Verify"}
                      </button>
                    )}
                    {canEditDocuments && doc.status !== "REJECTED" && (
                      <button
                        type="button"
                        onClick={() => {
                          setRejectingDocId(doc.id);
                          setDocRejectReason("");
                        }}
                        className="btn-danger-outline px-3 py-1.5 text-xs"
                      >
                        Reject
                      </button>
                    )}
                    <a
                      href={getUploadUrl(doc.file_url)}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="btn-secondary px-3 py-1.5 text-xs"
                    >
                      View file
                    </a>
                  </div>

                  {canEditDocuments && rejectingDocId === doc.id && (
                    <div className="mt-3 space-y-2 rounded-lg bg-red-50 p-3">
                      <textarea
                        rows={3}
                        value={docRejectReason}
                        onChange={(event) => setDocRejectReason(event.target.value)}
                        placeholder="Reason for rejecting this document..."
                        className="input-field"
                      />
                      <div className="flex gap-2">
                        <button
                          type="button"
                          onClick={() => handleRejectDocument(doc.id)}
                          disabled={busyAction === `reject-doc-${doc.id}`}
                          className="btn-danger px-3 py-1.5 text-xs"
                        >
                          Confirm reject
                        </button>
                        <button
                          type="button"
                          onClick={() => setRejectingDocId(null)}
                          className="btn-secondary px-3 py-1.5 text-xs"
                        >
                          Cancel
                        </button>
                      </div>
                    </div>
                  )}
                </li>
              ))}
            </ul>
          )}
        </section>

        <section className="portal-card">
          <h2 className="portal-section-title">Application actions</h2>

          {canReviewApplication && !allDocsVerified && (
            <p className="mt-2 text-sm text-amber-700">
              All documents must be verified before approval.
            </p>
          )}

          {canApprove && (
            <div className="mt-4 flex flex-wrap gap-3">
              <button
                type="button"
                onClick={handleApprove}
                disabled={busyAction === "approve"}
                className="btn-success"
              >
                {busyAction === "approve" ? "Approving..." : "Approve application"}
              </button>
              <button
                type="button"
                onClick={() => setShowAppReject((prev) => !prev)}
                className="btn-danger-outline"
              >
                Reject application
              </button>
            </div>
          )}

          {canReviewApplication && !canApprove && (
            <div className="mt-4">
              <button
                type="button"
                onClick={() => setShowAppReject((prev) => !prev)}
                className="btn-danger-outline"
              >
                Reject application
              </button>
            </div>
          )}

          {showAppReject && canReviewApplication && (
            <div className="mt-4 space-y-2 rounded-lg bg-red-50 p-4">
              <textarea
                rows={3}
                value={appRejectReason}
                onChange={(event) => setAppRejectReason(event.target.value)}
                placeholder="Reason for rejecting this application..."
                className="input-field"
              />
              <button
                type="button"
                onClick={handleRejectApplication}
                disabled={busyAction === "reject-app"}
                className="btn-danger"
              >
                Confirm application rejection
              </button>
            </div>
          )}

          {canGenerateCode && (
            <div className="mt-4">
              <button
                type="button"
                onClick={handleGenerateCode}
                disabled={busyAction === "generate-code"}
                className="btn-primary"
              >
                {busyAction === "generate-code"
                  ? "Generating..."
                  : "Generate 6-digit Code & QR"}
              </button>
            </div>
          )}

          {isActive && visaCode && (
            <div className="mt-6 space-y-4">
              <div className="rounded-xl border border-slate-200 bg-slate-50 p-5">
                <h3 className="text-lg font-semibold text-slate-900">
                  Digital Visa Credential
                </h3>
                <dl className="mt-4 grid gap-3 text-sm sm:grid-cols-2">
                  <div className="sm:col-span-2">
                    <dt className="text-slate-500">6-Digit Visa Code</dt>
                    <dd className="mt-1 font-mono text-3xl font-bold tracking-[0.2em] text-slate-900">
                      {visaCode.code}
                    </dd>
                  </div>
                  <div>
                    <dt className="text-slate-500">Code Status</dt>
                    <dd className="mt-1">
                      <StatusBadge status={visaCode.status} />
                    </dd>
                  </div>
                  <div>
                    <dt className="text-slate-500">Expires At</dt>
                    <dd className="mt-1 font-medium">
                      {formatDateTime(visaCode.expires_at)}
                    </dd>
                  </div>
                </dl>

                {qrUrl && (
                  <img
                    src={qrUrl}
                    alt={`QR code for visa ${visaCode.code}`}
                    className="mt-4 h-40 w-40 rounded-lg border border-slate-200 bg-white p-2"
                  />
                )}

                <div className="mt-4 flex flex-wrap gap-2">
                  <button
                    type="button"
                    onClick={() => handleCopyCode(visaCode.code)}
                    className="btn-secondary"
                  >
                    Copy Code
                  </button>
                  {qrUrl && (
                    <a
                      href={qrUrl}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="btn-secondary"
                    >
                      Open QR
                    </a>
                  )}
                </div>
              </div>

              <div className="rounded-xl border border-red-300 bg-red-50 p-5">
                <h3 className="text-base font-semibold text-red-900">Danger Zone</h3>
                <p className="mt-2 text-sm text-red-800">
                  These actions immediately invalidate the traveller&apos;s digital visa
                  code.
                </p>
                <div className="mt-4 flex flex-wrap gap-2">
                  <button
                    type="button"
                    onClick={handleForceStop}
                    disabled={busyAction === "force-stop" || busyAction === "block"}
                    className="btn-danger-outline"
                  >
                    {busyAction === "force-stop" ? "Processing..." : "Force Stop Visa"}
                  </button>
                  <button
                    type="button"
                    onClick={handleBlockVisa}
                    disabled={busyAction === "block" || busyAction === "force-stop"}
                    className="btn-danger"
                  >
                    {busyAction === "block" ? "Processing..." : "Block Visa"}
                  </button>
                </div>
              </div>
            </div>
          )}

          {isActive && !visaCode && (
            <p className="mt-4 rounded-lg border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-800">
              Visa is active but no code was found. Please check backend data.
            </p>
          )}

          {isFinalized && (
            <div className="mt-4 rounded-lg border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-700">
              <p className="font-medium text-slate-900">
                This application is finalized. No further approval actions are available.
              </p>
              <p className="mt-1">
                This visa is no longer active. Airport verification will deny entry.
              </p>
            </div>
          )}
        </section>
      </div>
    </AdminLayout>
  );
}
