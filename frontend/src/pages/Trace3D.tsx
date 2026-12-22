import { useEffect, useMemo, useRef, useState } from "react";
import {
  ArrowLeft,
  ChevronLeft,
  ChevronRight,
  Minus,
  Plus,
  RotateCcw,
  X,
} from "lucide-react";
import { api } from "../session";
import type { Trace } from "./TraceViewer";
import type { createScene } from "./trajectory";

const colors = { pass: "#22d398", fail: "#fa536b", unknown: "#ffaa38" };
export type Point = { id: string; z: number; verdict: keyof typeof colors };
const pageSize = 10;

function useMedia(query: string) {
  const [matches, setMatches] = useState(() => matchMedia(query).matches);
  useEffect(() => {
    const media = matchMedia(query);
    const change = () => setMatches(media.matches);
    change();
    media.addEventListener("change", change);
    return () => media.removeEventListener("change", change);
  }, [query]);
  return matches;
}

function Preview({ points }: { points: Point[] }) {
  const cols = Math.min(points.length, 5);
  return (
    <svg
      role="img"
      aria-label="Step verdict preview"
      viewBox={"0 0 320 " + (points.length > 5 ? 170 : 100)}
      className="block w-full max-h-64 bg-[#0b1629] rounded-xl"
    >
      {points.map((p, i) => {
        const x = 160 + ((i % 5) - (cols - 1) / 2) * 60,
          y = 36 + Math.floor(i / 5) * 74;
        return (
          <g key={p.id}>
            {i % 5 !== 0 && <path d={`M${x - 42} ${y}h24`} stroke="#94b9da" />}
            <circle cx={x} cy={y} r="17" fill={colors[p.verdict]} />
            <text
              x={x}
              y={y + 5}
              fontWeight="700"
              textAnchor="middle"
              fill="#0b1629"
              fontSize="13"
            >
              {p.z + 1}
            </text>
            <text
              x={x}
              y={y + 37}
              textAnchor="middle"
              fill="#e2e8f0"
              fontSize="12"
            >
              {p.verdict}
            </text>
          </g>
        );
      })}
    </svg>
  );
}

function Trajectory({
  points,
  index,
  move,
}: {
  points: Point[];
  index: number;
  move: (delta: number) => void;
}) {
  const touch = useRef(0);
  const box = useRef<HTMLDivElement>(null);
  const small = useMedia("(max-width: 768px)");
  const reduced = useMedia("(prefers-reduced-motion: reduce)");
  const [unavailable, setUnavailable] = useState(false);
  const [scene, setScene] = useState<ReturnType<typeof createScene>>();
  const [paused, setPaused] = useState(false);
  const flat = small || unavailable;
  const rotating = !reduced && !paused;
  useEffect(() => {
    if (flat) return;
    let active = true;
    let viewer: ReturnType<typeof createScene> | undefined;
    const lost = () => {
      if (active) setUnavailable(true);
    };
    import("./trajectory")
      .then(({ createScene }) => {
        if (!active || !box.current) return;
        viewer = createScene(box.current, points, () => setPaused(true), lost);
        setScene(viewer);
      })
      .catch(lost);
    return () => {
      active = false;
      viewer?.dispose();
      setScene(undefined);
    };
  }, [flat, points]);
  useEffect(() => {
    scene?.rotate(rotating);
    return () => scene?.rotate(false);
  }, [scene, rotating]);
  useEffect(() => scene?.highlight(index), [scene, index]);
  return (
    <>
      <div className="relative overflow-hidden rounded-xl bg-slate-950">
        <div
          ref={box}
          aria-hidden="true"
          className={
            flat
              ? "hidden"
              : "w-full max-w-full h-[300px] md:h-[400px] lg:h-[500px]"
          }
        />
        {flat ? (
          <div
            className="touch-pan-y"
            onTouchStart={(e) => (touch.current = e.touches[0].clientX)}
            onTouchEnd={(e) => {
              const dx = e.changedTouches[0].clientX - touch.current;
              if (Math.abs(dx) > 40) move(dx < 0 ? 1 : -1);
            }}
          >
            <Preview points={[points[index]]} />
          </div>
        ) : !scene ? (
          <p className="absolute inset-0 grid place-items-center text-white">
            Preparing 3-D view…
          </p>
        ) : null}
      </div>
      {flat ? (
        <p className="text-sm text-slate-600">
          Swipe between steps ·{" "}
          {small
            ? "Open on a wider screen for orbit controls."
            : "WebGL is unavailable."}
        </p>
      ) : (
        <div className="flex flex-wrap gap-3 justify-between items-center">
          <p className="text-sm text-slate-600">
            Drag to orbit · Right-drag to pan · Scroll to zoom
          </p>
          <fieldset className="flex flex-wrap gap-2">
            <legend className="sr-only">Camera controls</legend>
            <button
              className="btn btn-sm"
              disabled={!scene}
              onClick={() => {
                if (scene) {
                  const a = document.createElement("a");
                  a.download = "trajectory.png";
                  a.href = scene.png();
                  a.click();
                }
              }}
            >
              Export PNG
            </button>
            {!reduced && (
              <button
                className="btn btn-sm"
                disabled={!scene}
                aria-label={rotating ? "Pause rotation" : "Resume rotation"}
                onClick={() => setPaused(rotating)}
              >
                {rotating ? "Pause rotation" : "Resume rotation"}
              </button>
            )}
            {(
              [
                ["left", "Rotate left", ChevronLeft],
                ["right", "Rotate right", ChevronRight],
                ["out", "Zoom out", Minus],
                ["in", "Zoom in", Plus],
                ["reset", "Reset camera", RotateCcw],
              ] as const
            ).map(([action, label, Icon]) => (
              <button
                key={action}
                type="button"
                disabled={!scene}
                className="btn btn-sm btn-square"
                title={label}
                aria-label={label}
                onClick={() => {
                  setPaused(true);
                  scene?.move(action);
                }}
              >
                <Icon size={16} aria-hidden="true" />
              </button>
            ))}
          </fieldset>
        </div>
      )}
    </>
  );
}

export default function Trace3D({
  id,
  back,
}: {
  id: string;
  back: () => void;
}) {
  const [data, setData] = useState<{ trace: Trace; positions: Point[] }>();
  const [error, fail] = useState(false);
  const [active, seek] = useState(0);
  const start = Math.floor(active / pageSize) * pageSize;
  const title = useRef<HTMLHeadingElement>(null);
  useEffect(() => {
    title.current?.focus({ preventScroll: true });
    let active = true;
    const path = "/traces/" + encodeURIComponent(id);
    Promise.all([
      api(id === "my" ? "/traces/by-id/my" : path),
      api(path + "/visualize"),
    ])
      .then(([trace, scene]) => {
        if (active) setData({ trace, positions: scene.positions });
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
  const all = data?.positions ?? [];
  const points = useMemo(
    () => data?.positions.slice(start, start + pageSize) ?? [],
    [data, start],
  );
  return (
    <section className="panel p-4 rounded-lg shadow-lg mb-6 space-y-4">
      <div className="flex items-center justify-between gap-3">
        <button
          className="btn btn-ghost btn-sm"
          aria-label="Back to dashboard"
          onClick={back}
        >
          <ArrowLeft size={16} />
          Back to dashboard
        </button>
        <button
          className="btn btn-square btn-sm"
          aria-label="Close 3-D viewer"
          title="Close (Esc)"
          onClick={back}
        >
          <X size={18} />
        </button>
      </div>
      <div className="flex flex-wrap gap-4 items-end justify-between">
        <div className="min-w-0">
          <p className="text-xs font-semibold uppercase tracking-widest text-slate-600 mb-1">
            Trace trajectory
          </p>
          <h1
            tabIndex={-1}
            ref={title}
            className="focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--focus)]"
          >
            {data?.trace.name || id}
          </h1>
        </div>
        {data && all.length > 0 && (
          <span className="text-sm text-slate-600" aria-live="polite">
            Steps {start + 1}–{start + points.length} of {all.length}
          </span>
        )}
      </div>
      {error ? (
        <p role="alert">
          Trace unavailable. Check the trace ID and your workspace.
        </p>
      ) : !data ? (
        <p>Loading trace…</p>
      ) : !all.length ? (
        <p>No steps recorded.</p>
      ) : (
        <>
          <Trajectory
            points={points}
            index={active - start}
            move={(delta) =>
              seek(Math.min(all.length - 1, Math.max(0, active + delta)))
            }
          />
          <label>
            Step {active + 1} of {all.length} · {all[active].id}
            <input
              type="range"
              className="w-full accent-[var(--focus)]"
              aria-label="Step timeline"
              min={1}
              max={all.length}
              value={active + 1}
              onChange={(e) => seek(Number(e.target.value) - 1)}
            />
          </label>
          <StepGroup points={points} trace={data.trace} active={active} />
        </>
      )}
      {all.length > pageSize && (
        <div className="flex justify-between">
          <button
            className="btn btn-sm"
            aria-label="Previous steps"
            disabled={!start}
            onClick={() => seek(start - pageSize)}
          >
            Previous steps
          </button>
          <button
            className="btn btn-sm"
            aria-label="Next steps"
            disabled={start + pageSize >= all.length}
            onClick={() => seek(start + pageSize)}
          >
            Next steps
          </button>
        </div>
      )}
    </section>
  );
}

function StepGroup({
  points,
  trace,
  active,
}: {
  points: Point[];
  trace: Trace;
  active: number;
}) {
  return (
    <>
      <ol
        className="grid gap-3 md:grid-cols-2 lg:grid-cols-3"
        aria-label="Step verdicts"
      >
        {points.map((p) => (
          <li
            key={p.id}
            aria-current={p.z === active ? "step" : undefined}
            className="aria-[current=step]:ring-2 ring-[var(--focus)] flex items-center gap-3 p-3 rounded-xl bg-slate-50 min-w-0"
          >
            <span className="font-mono text-slate-600">
              {String(p.z + 1).padStart(2, "0")}
            </span>
            <div className="min-w-0 wrap-anywhere">
              <strong>{p.id}</strong>
              <p className="text-slate-600 text-sm">
                {trace.steps[p.z]?.agent_name}
              </p>
            </div>
            <span className={"badge ml-auto shrink-0 " + p.verdict}>
              {p.verdict}
            </span>
          </li>
        ))}
      </ol>
    </>
  );
}
