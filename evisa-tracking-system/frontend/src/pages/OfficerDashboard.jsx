import { useState } from "react";
import { fetchEntryExitHistory } from "../api/entryExit.js";
import {
  recordEntry,
  recordExit,
  verifyVisaCode,
} from "../api/officer.js";
import ErrorAlert from "../components/ErrorAlert.jsx";
import OfficerLayout from "../components/OfficerLayout.jsx";
import SuccessAlert from "../components/SuccessAlert.jsx";
import StatusBadge from "../components/StatusBadge.jsx";
import { useAuth } from "../context/AuthContext.jsx";
import { getErrorMessage } from "../utils/auth.js";
import { formatDate, formatDateTime } from "../utils/format.js";

export default function OfficerDashboard() {
  const { user } = useAuth();
  const [code, setCode] = useState("");
  const [country, setCountry] = useState("");
  const [airport, setAirport] = useState("");
  const [verification, setVerification] = useState(null);
  const [travelHistory, setTravelHistory] = useState(null);
  const [historyError, setHistoryError] = useState("");
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [busyAction, setBusyAction] = useState("");

  const loadTravelHistory = async (travellerId) => {
    if (!travellerId) {
      setTravelHistory(null);
      return;
    }

    setHistoryError("");
    try {
      const history = await fetchEntryExitHistory(travellerId);
      setTravelHistory(history);
    } catch (err) {
      setTravelHistory(null);
      setHistoryError(getErrorMessage(err, "Failed to load traveller travel history"));
    }
  };

  const handleCodeChange = (event) => {
    const digitsOnly = event.target.value.replace(/\D/g, "").slice(0, 6);
    setCode(digitsOnly);
  };

  const handleVerify = async (event) => {
    event.preventDefault();
    setError("");
    setSuccess("");
    setHistoryError("");
    setVerification(null);
    setTravelHistory(null);

    if (code.length !== 6) {
      setError("Please enter a valid 6-digit visa code.");
      return;
    }

    setBusyAction("verify");
    try {
      const result = await verifyVisaCode(code);
      setVerification(result);
      setCountry(result.country || "");
      const travellerId = result.traveller_id || result.traveller?.id;
      await loadTravelHistory(travellerId);
    } catch (err) {
      setError(getErrorMessage(err, "Verification failed"));
    } finally {
      setBusyAction("");
    }
  };

  const handleRecord = async (type) => {
    setError("");
    setSuccess("");

    if (!verification) {
      setError("Verify a visa code first.");
      return;
    }

    if (!country.trim() || !airport.trim()) {
      setError("Country and airport are required to record entry/exit.");
      return;
    }

    const payload = {
      code: verification.code,
      country: country.trim(),
      airport: airport.trim(),
    };

    setBusyAction(type);
    try {
      const result =
        type === "entry" ? await recordEntry(payload) : await recordExit(payload);
      setSuccess(
        `${type === "entry" ? "Entry" : "Exit"} recorded successfully. Stay status: ${result.current_stay_status}`,
      );
      const travellerId = verification.traveller_id || verification.traveller?.id;
      await loadTravelHistory(travellerId);
    } catch (err) {
      setError(getErrorMessage(err, `Failed to record ${type}`));
    } finally {
      setBusyAction("");
    }
  };

  const entryAllowed = verification?.entry_allowed === "Yes";
  const traveller =
    verification?.traveller ||
    (verification
      ? {
          id: verification.traveller_id,
          name: verification.traveller_name,
          email: verification.traveller_email,
          passport_number: verification.passport_number,
          nationality: verification.nationality,
        }
      : null);

  return (
    <OfficerLayout
      title="Airport Verification"
      subtitle={`Officer ${user?.name} — verify visa codes and record border crossings`}
    >
      <div className="space-y-4">
        <ErrorAlert message={error} />
        <SuccessAlert message={success} />
      </div>

      <div className="mt-4 grid gap-6 lg:grid-cols-2">
        <div className="space-y-6">
          <section className="portal-card">
            <h2 className="portal-section-title">Verify Visa Code</h2>
            <p className="mt-1 text-sm text-slate-600">
              Enter the traveller&apos;s 6-digit digital visa code.
            </p>

            <form onSubmit={handleVerify} className="mt-5 space-y-4">
              <div>
                <label htmlFor="code" className="mb-1 block text-sm font-medium text-slate-700">
                  6-digit visa code
                </label>
                <input
                  id="code"
                  name="code"
                  inputMode="numeric"
                  pattern="[0-9]{6}"
                  maxLength={6}
                  required
                  value={code}
                  onChange={handleCodeChange}
                  className="input-field text-center font-mono text-2xl tracking-[0.4em]"
                  placeholder="000000"
                />
              </div>

              <button
                type="submit"
                disabled={busyAction === "verify"}
                className="btn-success w-full"
              >
                {busyAction === "verify" ? "Verifying..." : "Verify code"}
              </button>
            </form>
          </section>

          <section className="portal-card">
            <h2 className="portal-section-title">Record Border Crossing</h2>
            <p className="mt-1 text-sm text-slate-600">
              Entry is enabled only when verification shows Entry Allowed: Yes.
            </p>

            {!verification ? (
              <p className="mt-4 text-sm text-slate-500">
                Verify a visa code to enable entry/exit recording.
              </p>
            ) : (
              <div className="mt-4 space-y-4">
                <div className="grid gap-4 sm:grid-cols-2">
                  <div>
                    <label
                      htmlFor="country"
                      className="mb-1 block text-sm font-medium text-slate-700"
                    >
                      Country
                    </label>
                    <input
                      id="country"
                      value={country}
                      onChange={(event) => setCountry(event.target.value)}
                      className="input-field"
                      placeholder="Germany"
                    />
                  </div>
                  <div>
                    <label
                      htmlFor="airport"
                      className="mb-1 block text-sm font-medium text-slate-700"
                    >
                      Airport
                    </label>
                    <input
                      id="airport"
                      value={airport}
                      onChange={(event) => setAirport(event.target.value)}
                      className="input-field"
                      placeholder="Frankfurt Airport"
                    />
                  </div>
                </div>

                <div className="flex flex-wrap gap-3">
                  <button
                    type="button"
                    onClick={() => handleRecord("entry")}
                    disabled={!entryAllowed || busyAction === "entry"}
                    className="btn-success"
                  >
                    {busyAction === "entry" ? "Recording entry..." : "Record Entry"}
                  </button>
                  <button
                    type="button"
                    onClick={() => handleRecord("exit")}
                    disabled={busyAction === "exit"}
                    className="btn-secondary"
                  >
                    {busyAction === "exit" ? "Recording exit..." : "Record Exit"}
                  </button>
                </div>
              </div>
            )}
          </section>
        </div>

        <div className="space-y-6">
          <section className="portal-card">
            <h2 className="portal-section-title">Verification Result</h2>

            {!verification ? (
              <p className="mt-4 text-sm text-slate-500">
                Results appear here after you verify a code.
              </p>
            ) : (
              <div className="mt-4 space-y-4">
                <div
                  className={`rounded-xl px-4 py-5 text-center ${
                    entryAllowed
                      ? "border border-emerald-200 bg-emerald-50"
                      : "border border-red-200 bg-red-50"
                  }`}
                >
                  <p className="text-xs font-semibold uppercase tracking-wide text-slate-600">
                    Entry allowed
                  </p>
                  <p
                    className={`mt-1 text-3xl font-bold ${
                      entryAllowed ? "text-emerald-700" : "text-red-700"
                    }`}
                  >
                    {verification.entry_allowed}
                  </p>
                  {verification.reason && (
                    <p className="mt-2 text-sm text-red-700">{verification.reason}</p>
                  )}
                </div>

                <div>
                  <h3 className="text-sm font-semibold text-slate-800">Traveller identity</h3>
                  <dl className="mt-2 grid gap-3 text-sm sm:grid-cols-2">
                    <div>
                      <dt className="text-slate-500">Name</dt>
                      <dd className="font-medium">{traveller?.name}</dd>
                    </div>
                    <div>
                      <dt className="text-slate-500">Email</dt>
                      <dd className="font-medium">{traveller?.email}</dd>
                    </div>
                    <div>
                      <dt className="text-slate-500">Passport</dt>
                      <dd className="font-medium">{traveller?.passport_number || "—"}</dd>
                    </div>
                    <div>
                      <dt className="text-slate-500">Nationality</dt>
                      <dd className="font-medium">{traveller?.nationality || "—"}</dd>
                    </div>
                  </dl>
                </div>

                <div>
                  <h3 className="text-sm font-semibold text-slate-800">Visa details</h3>
                  <dl className="mt-2 grid gap-3 text-sm sm:grid-cols-2">
                    <div>
                      <dt className="text-slate-500">Destination</dt>
                      <dd className="font-medium">{verification.country}</dd>
                    </div>
                    <div>
                      <dt className="text-slate-500">Visa type</dt>
                      <dd className="font-medium">{verification.visa_type}</dd>
                    </div>
                    <div>
                      <dt className="text-slate-500">Visa status</dt>
                      <dd>
                        <StatusBadge status={verification.visa_status} />
                      </dd>
                    </div>
                    <div>
                      <dt className="text-slate-500">Code status</dt>
                      <dd>
                        <StatusBadge status={verification.code_status} />
                      </dd>
                    </div>
                    <div>
                      <dt className="text-slate-500">Issue date</dt>
                      <dd className="font-medium">{formatDate(verification.issue_date)}</dd>
                    </div>
                    <div>
                      <dt className="text-slate-500">Expiry date</dt>
                      <dd className="font-medium">{formatDate(verification.expiry_date)}</dd>
                    </div>
                  </dl>
                </div>
              </div>
            )}
          </section>

          <section className="portal-card">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 className="portal-section-title">Traveller Travel History</h2>
              {travelHistory && (
                <StatusBadge status={travelHistory.current_stay_status} />
              )}
            </div>

            {!verification ? (
              <p className="mt-4 text-sm text-slate-500">
                Travel history for the verified traveller will appear here.
              </p>
            ) : (
              <div className="mt-4">
                <ErrorAlert message={historyError} />
                {travelHistory ? (
                  <>
                    <p className="text-sm text-slate-600">
                      Current stay status:{" "}
                      <span className="font-semibold">
                        {travelHistory.current_stay_status}
                      </span>{" "}
                      · {travelHistory.total_records} record(s)
                    </p>

                    {travelHistory.records.length === 0 ? (
                      <p className="mt-4 text-sm text-slate-500">
                        No entry/exit records found for this traveller.
                      </p>
                    ) : (
                      <ul className="mt-4 max-h-80 space-y-3 overflow-y-auto">
                        {travelHistory.records.map((record) => (
                          <li
                            key={record.id}
                            className="rounded-lg border border-slate-200 px-4 py-3 text-sm"
                          >
                            <div className="flex flex-wrap items-center justify-between gap-2">
                              <StatusBadge status={record.type} />
                              <span className="text-xs text-slate-500">
                                {formatDateTime(record.recorded_at)}
                              </span>
                            </div>
                            <p className="mt-2 font-medium text-slate-800">
                              {record.airport}, {record.country}
                            </p>
                            {record.officer_name && (
                              <p className="mt-1 text-xs text-slate-500">
                                Officer: {record.officer_name}
                              </p>
                            )}
                          </li>
                        ))}
                      </ul>
                    )}
                  </>
                ) : (
                  !historyError && (
                    <p className="mt-4 text-sm text-slate-500">Loading travel history...</p>
                  )
                )}
              </div>
            )}
          </section>
        </div>
      </div>
    </OfficerLayout>
  );
}
