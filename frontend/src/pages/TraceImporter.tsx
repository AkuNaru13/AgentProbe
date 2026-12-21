import { useState } from "react";
import type { Trace } from "./TraceViewer";
import { display, imported, type Api, type Draft } from "../scenarios";
export default function TraceImporter({
  api,
  create,
}: {
  api: Api;
  create: Draft;
}) {
  const [file, pick] = useState<File>();
  const [trace, show] = useState<Trace>();
  const [error, fail] = useState("");
  const [busy, wait] = useState(false);
  async function validate() {
    if (!file) return;
    wait(true);
    fail("");
    try {
      if (file.size > 1048576) throw Error("File exceeds 1 MiB.");
      const data = JSON.parse(await file.text());
      const { id } = await api("/traces", "POST", data);
      show(await api("/traces/" + id));
    } catch (e) {
      fail(
        e instanceof SyntaxError
          ? "Invalid JSON. Check file syntax."
          : String(e),
      );
    } finally {
      wait(false);
    }
  }
  return (
    <>
      <h1>Import a trace</h1>
      <section className="panel pad space-y-5">
        <p>
          Validate saves the masked recording in local history. Review free text
          for secrets before uploading.
        </p>
        <label>
          Trace JSON
          <input
            type="file"
            accept=".json"
            className="file-input w-full"
            disabled={busy}
            onChange={(e) => {
              pick(e.target.files?.[0]);
              show(undefined);
              fail("");
            }}
          />
        </label>
        <button
          className="btn btn-primary"
          disabled={!file || busy || !!trace}
          onClick={validate}
        >
          Validate
        </button>
        {error && (
          <p role="alert" className="fail p-3">
            {error}
          </p>
        )}
      </section>
      {trace && (
        <section className="panel pad space-y-4">
          <h2>Validated · {trace.id}</h2>
          <p>
            {trace.steps.length} steps · Final response:{" "}
            {display(trace.final_response)}
          </p>
          <p>
            Masked fields:{" "}
            {JSON.stringify(trace).split("[REDACTED]").length - 1}
          </p>
          <pre className="max-h-80 overflow-auto bg-slate-50 p-4">
            {JSON.stringify(trace, null, 2)}
          </pre>
          <button
            className="btn btn-primary"
            onClick={() => create(imported(trace))}
          >
            Create Scenario from Trace
          </button>
        </section>
      )}
    </>
  );
}
