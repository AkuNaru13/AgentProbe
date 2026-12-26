import { depth } from "../depth";
import { actionLabel, ruleLabel } from "../scenarios";
import { useEffect, useRef, useState } from "react";
import ArrowLeft from "lucide-react/icons/arrow-left";
import ArrowRight from "lucide-react/icons/arrow-right";
import Download from "lucide-react/icons/download";
import { api } from "../session";
import { display } from "../scenarios";
import type { Trace } from "./TraceViewer";
type TimelineStep = {
  id: string;
  index: number;
  verdict: "pass" | "fail" | "unknown";
};
const pageSize = 10;

function snapshot(trace: Trace, points: TimelineStep[], active: number) {
  const canvas = document.createElement("canvas");
  canvas.width = 1200;
  canvas.height = 180 + points.length * 78;
  const pen = canvas.getContext("2d")!;
  pen.fillStyle = "#101c30";
  pen.fillRect(0, 0, canvas.width, canvas.height);
  pen.font = "bold 35px Inter, sans-serif";
  pen.fillStyle = "white";
  pen.fillText(trace.name || trace.id, 50, 70, 1090);
  pen.font = "24px Inter, sans-serif";
  pen.fillText("TraceVouch   /   Step timeline", 50, 118);
  points.forEach(({ index, verdict }, i) => {
    const y = 200 + i * 78;
    if (index === active) {
      pen.fillStyle = "#254358";
      pen.fillRect(24, y - 46, 1152, 68);
    }
    pen.fillStyle = "white";
    pen.fillText(
      index + 1 + ".   " + actionLabel(trace.steps[index].action),
      50,
      y,
      880,
    );
    pen.fillStyle = { pass: "#78efd1", fail: "#ffa5b4", unknown: "#ffdb91" }[
      verdict
    ];
    pen.fillText(verdict, 1000, y);
  });
  const link = document.createElement("a");
  link.href = canvas.toDataURL();
  link.download = "timeline.png";
  link.click();
}

export default function TraceTimeline({
  id,
  back,
}: {
  id: string;
  back: () => void;
}) {
  const [data, setData] = useState<{ trace: Trace; steps: TimelineStep[] }>();
  const [error, fail] = useState(false);
  const [active, seek] = useState(0);
  const start = Math.floor(active / pageSize) * pageSize;
  const touch = useRef(0);
  useEffect(() => {
    let active = true;
    const path = "/traces/" + encodeURIComponent(id);
    Promise.all([
      api(id === "my" ? "/traces/by-id/my" : path),
      api(path + "/visualize"),
    ])
      .then(([trace, timeline]) => {
        if (active) {
          const steps: TimelineStep[] = timeline.positions.map(
            ({ id, verdict }: TimelineStep, index: number) => ({
              id,
              verdict,
              index,
            }),
          );
          seek(
            Math.max(
              0,
              steps.findIndex((p) => p.verdict === "fail"),
            ),
          );
          setData({ trace, steps });
        }
      })
      .catch(() => {
        if (active) fail(true);
      });
    return () => {
      active = false;
    };
  }, [id]);
  useEffect(() => {
    const close = (e: KeyboardEvent) => {
      if (e.key === "Escape") back();
    };
    window.addEventListener("keydown", close);
    return () => window.removeEventListener("keydown", close);
  }, [back]);
  const all = data?.steps ?? [];

  const points = all.slice(start, start + pageSize);
  const point = all[active],
    step = data?.trace.steps[active];
  const rules = data?.trace.result?.results.filter((r) => {
    const [root, key] = String(r.evidence.path)
      .replaceAll("[", ".")
      .replaceAll("]", "")
      .split(".");
    return root === "steps" && (key === step?.id || key === String(active));
  });
  return (
    <section className="space-y-5">
      <div className="flex items-center justify-between gap-2">
        <button className="btn btn-ghost btn-sm" onClick={back}>
          <ArrowLeft size={16} />
          Back to dashboard
        </button>
        {data && point && (
          <button
            className="btn btn-sm"
            onClick={() => snapshot(data.trace, points, active)}
          >
            <Download size={15} />
            Export PNG
          </button>
        )}
      </div>
      <h1>{data?.trace.name || id}</h1>
      {error ? (
        <p role="alert">Check the trace ID and your workspace.</p>
      ) : !data ? (
        <p>Loading steps…</p>
      ) : !step ? (
        <p>No steps recorded.</p>
      ) : (
        <>
          <div className="timeline-layout">
            <section
              className="panel pad step-detail"
              data-depth
              {...depth(1.6)}
              aria-label="Selected step"
              onTouchStart={(e) => (touch.current = e.touches[0].clientX)}
              onTouchEnd={(e) => {
                const dx = e.changedTouches[0].clientX - touch.current;
                if (Math.abs(dx) > 45)
                  seek(
                    Math.max(
                      0,
                      Math.min(all.length - 1, active + (dx < 0 ? 1 : -1)),
                    ),
                  );
              }}
            >
              <div className="flex items-center justify-between gap-3">
                <button
                  className="btn btn-sm"
                  aria-label="Previous step"
                  disabled={!active}
                  onClick={() => seek(active - 1)}
                >
                  <ArrowLeft size={16} />
                </button>
                <strong>
                  Step {active + 1} of {all.length}
                </strong>
                <button
                  className="btn btn-sm"
                  aria-label="Next step"
                  disabled={active === all.length - 1}
                  onClick={() => seek(active + 1)}
                >
                  <ArrowRight size={16} />
                </button>
              </div>
              <input
                type="range"
                aria-label="Step timeline"
                min={1}
                max={all.length}
                value={active + 1}
                onChange={(e) => seek(+e.target.value - 1)}
                className="w-full my-4 accent-[var(--focus)]"
              />
              <div aria-live="polite">
                <div key={active} className="step-face">
                  <div className="flex gap-3 items-center">
                    <strong>{step.agent_name}</strong>
                    <span className={"badge " + point.verdict}>
                      {point.verdict}
                    </span>
                  </div>
                  <h2 className="text-2xl my-4">{actionLabel(step.action)}</h2>
                  {rules?.map((r, i) => (
                    <div className="rule-pair" key={i}>
                      <div>
                        Expected
                        <pre>{ruleLabel(r.evidence.path, r.expected)}</pre>
                      </div>
                      <div>
                        Actual
                        <pre>
                          {r.evidence.present
                            ? ruleLabel(r.evidence.path, r.actual)
                            : "Missing"}
                        </pre>
                      </div>
                    </div>
                  ))}
                  <h3 className="mt-5 font-semibold">Observation</h3>
                  <pre className="mt-2">{display(step.observation)}</pre>
                  {step.error && <p className="fail">{step.error}</p>}
                </div>
              </div>
            </section>
            <div className="panel pad step-list">
              <h2>Execution timeline</h2>
              <ol aria-label="Step verdicts">
                {points.map((p) => (
                  <li key={p.id}>
                    <button
                      aria-current={active === p.index ? "step" : undefined}
                      onClick={() => seek(p.index)}
                    >
                      <span className="step-number">{p.index + 1}</span>
                      <span className="min-w-0">
                        <strong className="block truncate">
                          {actionLabel(data.trace.steps[p.index].action)}
                        </strong>
                        <span className="text-sm text-slate-600">
                          {data.trace.steps[p.index].agent_name}
                        </span>
                      </span>
                      <span className={"badge " + p.verdict}>{p.verdict}</span>
                    </button>
                  </li>
                ))}
              </ol>
            </div>
          </div>
          {all.length > pageSize && (
            <div className="flex justify-between">
              <button
                className="btn"
                disabled={!start}
                onClick={() => seek(start - pageSize)}
              >
                Previous steps
              </button>
              <button
                className="btn"
                disabled={start + pageSize >= all.length}
                onClick={() => seek(start + pageSize)}
              >
                Next steps
              </button>
            </div>
          )}
        </>
      )}
    </section>
  );
}
