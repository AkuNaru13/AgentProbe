import { useEffect, useRef, useState } from "react";
import { api } from "../session";

const colors = { pass: 0x16a976, fail: 0xef4561, unknown: 0xf59e0b };
type Point = { id: string; z: number; verdict: keyof typeof colors };
export default function Trace3D({
  id,
  back,
}: {
  id: string;
  back: () => void;
}) {
  const host = useRef<HTMLDivElement>(null);
  const [points, set] = useState<Point[]>([]),
    [error, fail] = useState(""),
    [flat, fallback] = useState(false);
  useEffect(() => {
    let active = true;
    api("/traces/" + encodeURIComponent(id) + "/visualize", "POST")
      .then((data) => {
        if (active) set(data.positions);
      })
      .catch(() => {
        if (active) fail("Trace unavailable");
      });
    return () => {
      active = false;
    };
  }, [id]);
  useEffect(() => {
    const box = host.current!;
    if (!points.length) return;
    let dispose = () => {},
      active = true;
    const media = matchMedia("(max-width: 639px)");
    let revision = 0;
    async function draw() {
      const n = ++revision;
      dispose();
      dispose = () => {};
      fallback(media.matches);
      if (media.matches) return;
      const [T, { OrbitControls }] = await Promise.all([
        import("three"),
        import("three/examples/jsm/controls/OrbitControls.js"),
      ]);
      if (!active || n !== revision) return;
      const canvas = document.createElement("canvas");
      if (!canvas.getContext("webgl2")) {
        fallback(true);
        return;
      }
      const renderer = new T.WebGLRenderer({ canvas });
      canvas.className = "block w-full h-[300px] md:h-[400px] lg:h-[500px]";
      box.appendChild(canvas);
      const scene = new T.Scene(),
        camera = new T.PerspectiveCamera(48, 1, 0.1, 500);
      scene.background = new T.Color(0x0f172a);
      const controls = new OrbitControls(camera, canvas);
      const count = Math.min(80, points.length),
        length = Math.max(5, count * 1.6);
      camera.position.set(length * 0.62, length * 0.5, length * 0.8);
      controls.update();
      scene.add(new T.HemisphereLight(0xffffff, 0x7589a3, 1.4));
      const ground = new T.PlaneGeometry(5, length + 2),
        surface = new T.MeshStandardMaterial({ color: 0x24334a });
      const plane = new T.Mesh(ground, surface);
      plane.rotation.x = -Math.PI / 2;
      plane.position.y = -0.65;
      scene.add(plane);
      const cube = new T.BoxGeometry(0.84, 0.84, 0.84);
      const materials = {
        pass: new T.MeshStandardMaterial({ color: colors.pass }),
        fail: new T.MeshStandardMaterial({ color: colors.fail }),
        unknown: new T.MeshStandardMaterial({ color: colors.unknown }),
      };
      points.slice(0, count).forEach((p) => {
        const mesh = new T.Mesh(cube, materials[p.verdict]);
        mesh.position.z = (p.z - (count - 1) / 2) * 1.6;
        scene.add(mesh);
      });
      function render() {
        renderer.render(scene, camera);
      }
      const observer = new ResizeObserver(() => {
        const w = canvas.clientWidth;
        const h = canvas.clientHeight;
        if (!w || !h) return;
        camera.aspect = w / h;
        camera.updateProjectionMatrix();
        renderer.setSize(w, h, false);
        render();
      });
      observer.observe(box);
      controls.addEventListener("change", render);
      dispose = () => {
        observer.disconnect();
        controls.dispose();
        renderer.dispose();
        cube.dispose();
        ground.dispose();
        surface.dispose();
        Object.values(materials).forEach((m) => m.dispose());
        canvas.remove();
      };
    }
    const start = () => {
      draw().catch(() => {
        if (active) fallback(true);
      });
    };
    start();
    media.addEventListener("change", start);
    return () => {
      active = false;
      media.removeEventListener("change", start);
      dispose();
    };
  }, [points]);
  return (
    <section className="panel p-4 rounded-lg shadow-lg space-y-4">
      <button className="btn" aria-label="Back to dashboard" onClick={back}>
        Back to dashboard
      </button>
      <h1>Trace trajectory</h1>
      {error && <p role="alert">{error}</p>}
      <p>
        {flat ? "Static preview" : "Drag to orbit · Scroll to zoom"}
        {points.length > 80 ? " · First 80 steps shown" : ""}
      </p>
      <div
        ref={host}
        className="overflow-hidden rounded-lg max-w-full"
        aria-hidden="true"
      />
      {flat && (
        <svg
          role="img"
          aria-label="Step verdict preview"
          viewBox="0 0 320 130"
          className="w-full bg-slate-900 rounded-lg"
        >
          {points.slice(0, 80).map((p, i) => (
            <rect
              key={p.id}
              x={12 + (i % 16) * 19}
              y={10 + Math.floor(i / 16) * 23}
              width={14}
              height={14}
              fill={"#" + colors[p.verdict].toString(16)}
            />
          ))}
        </svg>
      )}
      <ol className="flex flex-wrap gap-3">
        {points.map((p) => (
          <li
            key={p.id}
            className={"rounded-lg p-2 wrap-anywhere " + p.verdict}
          >
            {p.z + 1}. {p.id} · {p.verdict}
          </li>
        ))}
      </ol>
    </section>
  );
}
