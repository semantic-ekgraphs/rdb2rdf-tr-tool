import { useId, useRef, useState } from "react";

export default function FeedbackPanel({ busy, onFeedback, onApprove, disabled = false, reviewKey }) {
  return <ReviewForm key={reviewKey} busy={busy} onFeedback={onFeedback} onApprove={onApprove} disabled={disabled} />;
}

function ReviewForm({ busy, onFeedback, onApprove, disabled }) {
  const [feedback, setFeedback] = useState("");
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");
  const submitting = useRef(false);
  const inputId = useId();

  async function submit(action) {
    if (submitting.current || busy || disabled) return;
    submitting.current = true;
    setPending(true);
    setError("");
    try { await action(); }
    catch (e) { setError(e.message || "Unable to submit review. Please retry."); }
    finally { submitting.current = false; setPending(false); }
  }
  busy = busy || pending;

  async function submitFeedback() {
    if (!feedback.trim()) return;
    await onFeedback(feedback.trim());
    setFeedback("");
  }

  return (
    <section className="review-card">
      <div className="review-heading">
        <div className="review-icon">↻</div>
        <div>
          <h3>Human-in-the-loop (HITL)</h3>
          <p>You can request adjustments or proceed with the current output.</p>
          
        </div>
      </div>
      {error && <div role="alert" className="alert alert-error">{error}</div>}
      <label htmlFor={inputId}>Review instructions</label>
      
      <textarea
        id={inputId}
        maxLength={20000}
        value={feedback}
        onChange={(event) => setFeedback(event.target.value)}
        // placeholder="Ex.: corrija os nomes das propriedades, preserve estas entidades..."
        placeholder="E.g., correct the property names, preserve these entities..."
        rows={4}
        disabled={busy || disabled}
      />
      <div className="review-actions">
        <button
          type="button"
          className="button button-secondary"
          onClick={() => submit(submitFeedback)}
          disabled={busy || disabled || !feedback.trim()}
        >
          {busy ? "Sending..." : "Send feedback"}
          
        </button>
        <button
          type="button"
          className="button button-primary"
          onClick={() => submit(onApprove)}
          disabled={busy || disabled}
        >
          Proceed without changes <span aria-hidden="true">→</span>
          
        </button>
      </div>
      
    </section>
  );
}
