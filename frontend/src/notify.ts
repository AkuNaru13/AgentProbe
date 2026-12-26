export function notify(message: string) {
  window.dispatchEvent(
    new CustomEvent("tracevouch:toast", { detail: message }),
  );
}
