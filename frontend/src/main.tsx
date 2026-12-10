import React, { useCallback, useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import { api, type State } from "./api";
import "./style.css";
import { Flourish, FrameCorners } from "./Ornament";

function App() {
  const [state, setState] = useState<State | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [loadedImage, setLoadedImage] = useState<string | null>(null);
  const [failedImage, setFailedImage] = useState<string | null>(null);
  const imageReady = Boolean(state?.item && loadedImage === state.item.id);
  const imageError = Boolean(state?.item && failedImage === state.item.id);
  const [history, setHistory] = useState<string[]>([]);
  const lock = useRef(false);
  // Keep a failed request's identity until its persistence outcome is known.
  const pending = useRef<{ item: string; liked: boolean; id: string } | null>(
    null,
  );
  const [retryPending, setRetryPending] = useState(false);
  const [needsRefresh, setNeedsRefresh] = useState(false);
  const update = useCallback(async () => {
    const next = await api.state();
    setState(next);
    setNeedsRefresh(false);
  }, []);
  const refresh = useCallback(async () => {
    if (lock.current) return;
    lock.current = true;
    setBusy(true);
    setError("");
    try {
      await update();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      lock.current = false;
      setBusy(false);
    }
  }, [update]);
  useEffect(() => {
    void refresh();
  }, [refresh]);

  const rate = useCallback(
    async (liked: boolean) => {
      if (
        lock.current ||
        !state?.item ||
        needsRefresh ||
        (!pending.current && !imageReady)
      )
        return;
      lock.current = true;
      setBusy(true);
      setError("");
      setNotice("");
      const operation = pending.current ?? {
        item: state.item.id,
        liked,
        id: crypto.randomUUID(),
      };
      pending.current = operation;
      try {
        await api.rate(operation.item, operation.liked, operation.id);
        setHistory((h) => [...h, operation.id]);
        pending.current = null;
        setRetryPending(false);
        setNotice("Rating saved.");
        setNeedsRefresh(true);
        await update();
      } catch (e) {
        setRetryPending(Boolean(pending.current));
        setError(
          pending.current
            ? `${(e as Error).message} Save not confirmed. Retry the same response to check and continue.`
            : `Rating saved, but the next bag could not load. ${(e as Error).message}`,
        );
      } finally {
        lock.current = false;
        setBusy(false);
      }
    },
    [state, imageReady, needsRefresh, update],
  );
  const undo = useCallback(async () => {
    if (lock.current || !history.length || pending.current) return;
    lock.current = true;
    setBusy(true);
    setError("");
    try {
      await api.undo(history[history.length - 1]);
      setHistory((h) => h.slice(0, -1));
      setNotice("Last rating undone.");
      setNeedsRefresh(true);
      await update();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      lock.current = false;
      setBusy(false);
    }
  }, [history, update]);
  useEffect(() => {
    const keydown = (e: KeyboardEvent) => {
      if (
        e.repeat ||
        e.ctrlKey ||
        e.metaKey ||
        e.altKey ||
        (e.target as HTMLElement).closest(
          'input, textarea, select, [contenteditable="true"]',
        )
      )
        return;
      const key = e.key.toLowerCase();
      if (["y", "n", "u", "arrowleft", "arrowright"].includes(key))
        e.preventDefault();
      if (!retryPending && (key === "y" || key === "arrowright"))
        void rate(true);
      if (!retryPending && (key === "n" || key === "arrowleft"))
        void rate(false);
      if (key === "u") void undo();
    };
    window.addEventListener("keydown", keydown);
    return () => window.removeEventListener("keydown", keydown);
  }, [rate, undo, retryPending]);
  const disabled = busy || !imageReady || retryPending || needsRefresh;
  return (
    <div className="shell">
      <header>
        <span className="header-note">
          Self identified 
          <br />
          crazy bag lady.
        </span>
        <a className="wordmark" href="/" aria-label="Taste home">
          Taste
          <span className="wordmark-star" aria-hidden="true">
            ✳
          </span>
        </a>
        <span className="edition">
          THE PERSONAL
          <br />
          PREFERENCE PROJECT
        </span>
      </header>
      <main>
        <div className="intro">
          <Flourish className="intro-flourish" />
          <span className="eyebrow">AN EXERCISE IN FIRST IMPRESSIONS</span>
          <h1>
            Take a lick!
          </h1>
          <p>Trust your instincts</p>
        </div>
        <section className="study" aria-label="Handbag rating" aria-busy={busy}>
          <div className="study-top">
            <span>VOL. 01 &nbsp; / &nbsp; HANDBAGS</span>
            <span>
              {state
                ? `${String(state.rated).padStart(2, "0")} / ${String(state.total).padStart(2, "0")} RATED`
                : "CONNECTING…"}
            </span>
          </div>
          <div
            className="progress"
            role="progressbar"
            aria-label="Rating progress"
            aria-valuenow={state?.rated ?? 0}
            aria-valuemin={0}
            aria-valuemax={state?.total || 1}
          >
            <div
              style={{
                width: `${state?.total ? (state.rated / state.total) * 100 : 0}%`,
              }}
            />
          </div>
          <div className="image-mount">
            <FrameCorners />
            <span className="plate-label">
              {state?.item
                ? `PIÈCE № ${state.item.id.replace(/^B0*/, "")}`
                : "THE COLLECTION"}
            </span>
            <div className="image-stage">
              {!state ? (
                <div className="empty">
                  <h2>
                    {error ? "Let’s reconnect." : "Opening your collection…"}
                  </h2>
                  <p>Start the backend to bring your collection here.</p>
                </div>
              ) : state.item ? (
                <>
                  <img
                    key={state.item.id}
                    src={state.item.image_url}
                    alt={`Handbag ${state.item.id}, awaiting your preference`}
                    onLoad={() => {
                      setLoadedImage(state.item!.id);
                      setFailedImage(null);
                    }}
                    onError={() => {
                      setFailedImage(state.item!.id);
                      setLoadedImage(null);
                    }}
                  />
                  {imageError && (
                    <div className="image-failure">
                      <h2>Image unavailable</h2>
                      <p>Restore the image file, then reload the collection.</p>
                      <button onClick={() => window.location.reload()}>
                        Reload collection
                      </button>
                    </div>
                  )}
                </>
              ) : (
                <div className="empty">
                  <span className="empty-symbol">
                    {state.total ? "✳" : "＋"}
                  </span>
                  <h2>
                    {state.total
                      ? "A little more you."
                      : "Your collection starts here."}
                  </h2>
                  <p>
                    {state.total
                      ? "You’ve rated every available bag. Your preferences are saved."
                      : "Import your catalog and images to begin your personal study."}
                  </p>
                  {!state.total && (
                    <code>
                      python -m backend.catalog data/taste_handbags_50_specs.csv
                    </code>
                  )}
                </div>
              )}
            </div>
          </div>
          {state?.item && (
            <>
              <p className="rating-question">Does it catch your eye?</p>
              <div className="actions">
                <button
                  className="choice no"
                  disabled={disabled}
                  onClick={() => void rate(false)}
                  aria-label="No, I do not like this bag (N or left arrow)"
                >
                  <span className="suit" aria-hidden="true">
                    ♤
                  </span>
                  <span className="choice-label">Not for me</span>
                  <kbd>N</kbd>
                </button>
                <button
                  className="choice yes"
                  disabled={disabled}
                  onClick={() => void rate(true)}
                  aria-label="Yes, I like this bag (Y or right arrow)"
                >
                  <span className="suit" aria-hidden="true">
                    ♡
                  </span>
                  <span className="choice-label">Quite in love</span>
                  <kbd>Y</kbd>
                </button>
              </div>
            </>
          )}
        </section>
        <div className="below">
          <button
            className="undo"
            disabled={busy || !history.length || retryPending}
            onClick={() => void undo()}
          >
            ↶ Undo last rating <kbd>U</kbd>
          </button>
          <span>{busy ? "SAVING / LOADING…" : "ALL IN GOOD TASTE"}</span>
        </div>
        <div className="feedback" aria-live="polite">
          {error ? (
            <div className="error" role="alert">
              <p>{error}</p>
              <button
                disabled={busy}
                onClick={() =>
                  retryPending
                    ? void rate(pending.current!.liked)
                    : void refresh()
                }
              >
                {retryPending ? "Retry saved response" : "Retry connection"}
              </button>
            </div>
          ) : (
            notice
          )}
          <div>
            {!!state?.unavailable &&
              `${state.unavailable} image(s) missing or unreadable; excluded from available progress. Restore the files and reload.`}
          </div>
        </div>
      </main>
      <footer>
        <Flourish className="footer-flourish" />
        <span>A DYNAMIC PORTRAIT OF YOU</span>
        <span className="footer-signature">With taste, always.</span>
      </footer>
    </div>
  );
}
createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
