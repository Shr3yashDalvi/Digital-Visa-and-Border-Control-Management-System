export default function ErrorAlert({ message, onRetry }) {
  if (!message) {
    return null;
  }

  return (
    <div className="flex items-start gap-3 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800">
      <span className="mt-0.5 text-base leading-none">⚠</span>
      <div className="flex-1">
        <p>{message}</p>
        {onRetry && (
          <button
            type="button"
            onClick={onRetry}
            className="mt-2 font-semibold text-red-900 underline underline-offset-2"
          >
            Try again
          </button>
        )}
      </div>
    </div>
  );
}
