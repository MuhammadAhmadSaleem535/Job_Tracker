
import { useEffect, useState } from "react";
import { matchResume } from "../api/match";
import { errorText } from "../utils/errors";

const ALLOWED = [".pdf", ".docx", ".txt"];
const MAX_MB = 5;

function levelOf(score) {
  if (score >= 70) {
    return { label: "Strong match", color: "#10b981" };
  }

  if (score >= 40) {
    return { label: "Partial match", color: "#f59e0b" };
  }

  return { label: "Weak match", color: "#ef4444" };
}

export default function MatchChecker({ job }) {
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  // Reset the component when the displayed job changes.
  useEffect(() => {
    setFile(null);
    setResult(null);
    setError("");
    setLoading(false);
  }, [job?.id]);

  const handleFile = (e) => {
    const picked = e.target.files?.[0];

    setError("");
    setResult(null);

    if (!picked) {
      setFile(null);
      return;
    }

    const dotIndex = picked.name.lastIndexOf(".");

    const ext =
      dotIndex >= 0
        ? picked.name.slice(dotIndex).toLowerCase()
        : "";

    if (!ALLOWED.includes(ext)) {
      setError("Use a PDF, DOCX or TXT file.");
      e.target.value = "";
      setFile(null);
      return;
    }

    if (picked.size > MAX_MB * 1024 * 1024) {
      setError(`File must be under ${MAX_MB} MB.`);
      e.target.value = "";
      setFile(null);
      return;
    }

    setFile(picked);
  };

  const handleCheck = async () => {
    if (!file) {
      setError("Choose your resume first.");
      return;
    }

    if (!job?.id) {
      setError(
        "The job could not be identified. Refresh the page and try again."
      );
      return;
    }

    setError("");
    setResult(null);
    setLoading(true);

    try {
      const response = await matchResume(job.id, file);
      setResult(response);
    } catch (err) {
      setResult(null);
      setError(errorText(err));
    } finally {
      setLoading(false);
    }
  };

  // Protect the component against unexpected or incomplete API responses.
  const score =
    Number.isFinite(Number(result?.score))
      ? Math.max(0, Math.min(100, Number(result.score)))
      : 0;

  const level = result ? levelOf(score) : null;

  const matched = Array.isArray(result?.matched)
    ? result.matched
    : [];

  const partial = Array.isArray(result?.partial)
    ? result.partial
    : [];

  const missing = Array.isArray(result?.missing)
    ? result.missing
    : [];

  return (
    <div className="section match-box">
      <h4>How well does your resume match this job?</h4>

      <p className="muted">
        Upload your resume (PDF, DOCX or TXT) to compare it
        with this job description. Nothing is saved.
      </p>

      <div className="match-controls">
        <input
          type="file"
          accept=".pdf,.docx,.txt"
          onChange={handleFile}
          disabled={loading}
        />

        <button
          className="btn-primary"
          onClick={handleCheck}
          disabled={loading || !file}
        >
          {loading ? "Checking..." : "Check my match"}
        </button>
      </div>

      {file && (
        <p className="muted">
          Selected file: {file.name}
        </p>
      )}

      {error && (
        <p className="error">{error}</p>
      )}

      {result && (
        <div className="match-result">
          <div
            className="match-score"
            style={{ color: level.color }}
          >
            {score}%
            <span className="match-label">
              {level.label}
            </span>
          </div>

          <div className="match-bar">
            <div
              className="match-fill"
              style={{
                width: `${score}%`,
                background: level.color,
              }}
            />
          </div>

          <p className="muted">
            This score measures how many recognised job
            requirements are supported by your resume.
          </p>

          {Number.isFinite(Number(result.similarity)) && (
            <p className="muted">
              General text similarity: {result.similarity}%.
            </p>
          )}

          {matched.length > 0 && (
            <>
              <strong>Matched requirements</strong>

              <div className="chips">
                {matched.map((item) => (
                  <span
                    key={item}
                    className="chip chip-ok"
                  >
                    {item}
                  </span>
                ))}
              </div>
            </>
          )}

          {partial.length > 0 && (
            <>
              <strong>Partially matched requirements</strong>

              <div className="chips">
                {partial.map((item) => (
                  <span
                    key={item}
                    className="chip"
                  >
                    {item}
                  </span>
                ))}
              </div>

              <p className="muted">
                Your resume contains related evidence, but it
                may not clearly demonstrate the complete
                requirement.
              </p>
            </>
          )}

          {missing.length > 0 && (
            <>
              <strong>Requirements not found</strong>

              <div className="chips">
                {missing.map((item) => (
                  <span
                    key={item}
                    className="chip chip-miss"
                  >
                    {item}
                  </span>
                ))}
              </div>

              <p className="muted">
                If you genuinely have experience with these
                requirements, consider explaining it more
                clearly in your resume. Do not add skills or
                experience you do not have.
              </p>
            </>
          )}

          {result.method === "keyword_fallback" && (
            <p className="muted">
              This job did not contain requirements recognised
              by the skill catalogue, so this result uses
              general keyword matching instead.
            </p>
          )}

          <p className="muted match-note">
            This is an automated estimate based on the text
            in your resume and job description, not a hiring
            decision.
          </p>
        </div>
      )}
    </div>
  );
}
