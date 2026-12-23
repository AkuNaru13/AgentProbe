import type { PointerEvent } from "react";

const interactive = matchMedia(
  "(hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)",
);
const pending = new WeakMap<HTMLElement, number>();

function reset({ currentTarget: el }: PointerEvent<HTMLElement>) {
  cancelAnimationFrame(pending.get(el) ?? 0);
  pending.delete(el);
  el.style.removeProperty("--pitch");
  el.style.removeProperty("--yaw");
  el.style.removeProperty("--light-x");
  el.style.removeProperty("--light-y");
}

// Update only the surface under the pointer, without rendering React on every move.
export function depth(degrees: number) {
  return {
    onPointerMove({
      currentTarget: el,
      clientX,
      clientY,
      pointerType,
    }: PointerEvent<HTMLElement>) {
      if (pointerType === "touch" || !interactive.matches) return;
      cancelAnimationFrame(pending.get(el) ?? 0);
      pending.set(
        el,
        requestAnimationFrame(() => {
          const rect = el.getBoundingClientRect();
          const x = Math.max(
            0,
            Math.min(1, (clientX - rect.left) / rect.width),
          );
          const y = Math.max(
            0,
            Math.min(1, (clientY - rect.top) / rect.height),
          );
          el.style.setProperty("--pitch", (1 - 2 * y) * degrees + "deg");
          el.style.setProperty("--yaw", (2 * x - 1) * degrees + "deg");
          el.style.setProperty("--light-x", x * 100 + "%");
          el.style.setProperty("--light-y", y * 100 + "%");
        }),
      );
    },
    onPointerLeave: reset,
    onPointerCancel: reset,
  };
}
