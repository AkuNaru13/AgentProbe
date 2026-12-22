import { useEffect, useState } from "react";
export default function Toast() {
  const [message, set] = useState("");
  useEffect(() => {
    let timer: number;
    function show(e: Event) {
      set((e as CustomEvent<string>).detail);
      clearTimeout(timer);
      timer = window.setTimeout(() => set(""), 2000);
    }
    window.addEventListener("agentprobe:toast", show);
    return () => {
      clearTimeout(timer);
      window.removeEventListener("agentprobe:toast", show);
    };
  }, []);
  return (
    <div
      aria-atomic="true"
      aria-live="polite"
      className="fixed bottom-6 inset-x-4 z-50 pointer-events-none flex justify-center"
    >
      {message && (
        <span className="animate-slide-up rounded-xl bg-slate-950 text-white px-5 py-3 shadow-lg">
          {message}
        </span>
      )}
    </div>
  );
}
