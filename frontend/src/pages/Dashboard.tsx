import type { Trace } from "./TraceViewer";
export default function Dashboard({ rows }: { rows: Trace[] }) {
  return (
    <section className="panel grid grid-cols-2 md:grid-cols-4 divide-x divide-slate-100 overflow-hidden">
      {["Total traces", "pass", "fail", "unknown"].map((key, i) => {
        const n = i
          ? rows.filter((t) => t.result?.verdict === key).length
          : rows.length;
        return (
          <div className="pad" key={key}>
            <div className="capitalize text-slate-600">{key}</div>
            <strong className="text-3xl block my-2 tabular-nums">{n}</strong>
            <div className="h-1 bg-slate-100 rounded-full">
              <div
                className="h-full rounded-full"
                style={{
                  width: (rows.length ? (n * 100) / rows.length : 0) + "%",
                  background: i ? "var(--" + key + ")" : "var(--accent)",
                }}
              />
            </div>
          </div>
        );
      })}
    </section>
  );
}
