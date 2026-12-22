export function notify(message: string) {
  window.dispatchEvent(
    new CustomEvent("agentprobe:toast", { detail: message }),
  );
}
