import * as T from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import type { Point } from "./Trace3D";

const hues = { pass: 0x22d398, fail: 0xfa536b, unknown: 0xffaa38 };

function marker(value: number) {
  const label = document.createElement("canvas");
  label.width = 128;
  label.height = 64;
  const pen = label.getContext("2d")!;
  pen.font = "bold 38px system-ui";
  pen.textAlign = "center";
  pen.fillStyle = "#e2e8f0";
  pen.fillText(String(value).padStart(2, "0"), 64, 46);
  const map = new T.CanvasTexture(label);
  const sprite = new T.Sprite(new T.SpriteMaterial({ map, transparent: true }));
  sprite.scale.set(1.3, 0.65, 1);
  return sprite;
}

export function createScene(
  box: HTMLDivElement,
  points: Point[],
  pause: () => void,
  lost: () => void,
) {
  const renderer = new T.WebGLRenderer({ antialias: true });
  const canvas = renderer.domElement;
  canvas.className =
    "block w-full max-w-full h-[300px] md:h-[400px] lg:h-[500px]";
  box.appendChild(canvas);
  const scene = new T.Scene();
  scene.background = new T.Color(0x0b1629);
  const camera = new T.PerspectiveCamera(38, 1, 0.1, 100);
  const controls = new OrbitControls(camera, canvas);
  const span = (points.length - 1) * 1.8;
  const range = Math.max(6.4, (span + 2) * 1.1);
  camera.position.set(-range * 0.88, range * 0.44, range * 0.42);
  controls.minDistance = 2;
  controls.maxDistance = range * 2.5;
  controls.maxPolarAngle = Math.PI * 0.49;
  controls.update();
  controls.saveState();
  const sun = new T.DirectionalLight(0xfffaff, 1.05);
  sun.position.set(-3, 6, -4);
  scene.add(sun, new T.HemisphereLight(0xf0fcff, 0x334155, 1.1));
  const floor = new T.Mesh(
    new T.PlaneGeometry(4.6, span + 3),
    new T.MeshStandardMaterial({ color: 0x192d46 }),
  );
  floor.rotation.x = -Math.PI / 2;
  floor.position.y = -0.65;
  const grid = new T.GridHelper(4.6, 12, 0x3b546f, 0x263e59);
  grid.scale.z = (span + 3) / 4.6;
  grid.position.y = -0.64;
  scene.add(floor, grid);
  const axis = new T.Line(
    new T.BufferGeometry().setFromPoints([
      new T.Vector3(0, 0, -span / 2),
      new T.Vector3(0, 0, span / 2),
    ]),
    new T.LineBasicMaterial({ color: 0x94b9da }),
  );
  scene.add(axis);
  // Two triangles per cell except at the poles. Reserve two per label plus the floor.
  const segments = points.length <= 4 ? 12 : 8;
  const rings = Math.min(
    10,
    1 + Math.floor((998 / points.length - 2) / (2 * segments)),
  );
  const sphere = new T.SphereGeometry(0.47, segments, rings);
  const materials = new Map<Point["verdict"], T.MeshStandardMaterial>();
  const beads: T.Mesh[] = [];
  const markers = points.map((point, i) => {
    if (!materials.has(point.verdict))
      materials.set(
        point.verdict,
        new T.MeshStandardMaterial({
          color: hues[point.verdict],
          roughness: 0.32,
          metalness: 0.1,
        }),
      );
    const bead = new T.Mesh(sphere, materials.get(point.verdict));
    bead.position.z = i * 1.8 - span / 2;
    const tag = marker(point.z + 1);
    tag.position.set(0, 0.86, bead.position.z);
    beads.push(bead);
    scene.add(bead, tag);
    return tag;
  });
  function render() {
    renderer.render(scene, camera);
    if (!canvas.dataset.triangles)
      canvas.dataset.triangles = String(renderer.info.render.triangles);
  }
  const observer = new ResizeObserver(() => {
    const w = canvas.clientWidth,
      h = canvas.clientHeight;
    if (!w || !h) return;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h, false);
    render();
  });
  observer.observe(canvas);
  controls.addEventListener("change", render);
  controls.addEventListener("start", pause);
  canvas.addEventListener("webglcontextlost", lost);
  let frame = 0,
    last = 0;
  function orbit(now: number) {
    if (last && now - last >= 32) {
      controls.autoRotateSpeed = Math.min(now - last, 64) * 0.038;
      controls.update();
      last = now;
    } else if (!last) last = now;
    frame = requestAnimationFrame(orbit);
  }
  function rotate(on: boolean) {
    cancelAnimationFrame(frame);
    controls.autoRotate = on;
    last = 0;
    if (on) frame = requestAnimationFrame(orbit);
  }
  function move(action: string) {
    rotate(false);
    if (action === "reset") controls.reset();
    else {
      const offset = camera.position.clone().sub(controls.target);
      if (action === "left" || action === "right")
        offset.applyAxisAngle(camera.up, action === "left" ? -0.25 : 0.25);
      else offset.multiplyScalar(action === "in" ? 0.8 : 1.25);
      camera.position.copy(controls.target).add(offset);
      controls.update();
    }
  }
  return {
    highlight(index: number) {
      beads.forEach((bead, i) => bead.scale.setScalar(i === index ? 1.38 : 1));
      render();
    },
    png() {
      render();
      return canvas.toDataURL("image/png");
    },
    rotate,
    move,
    dispose() {
      rotate(false);
      observer.disconnect();
      canvas.removeEventListener("webglcontextlost", lost);
      controls.removeEventListener("start", pause);
      controls.removeEventListener("change", render);
      controls.dispose();
      for (const obj of [floor, axis, grid]) {
        obj.geometry.dispose();
        for (const mat of [obj.material].flat()) mat.dispose();
      }
      for (const tag of markers) {
        tag.material.map?.dispose();
        tag.material.dispose();
      }
      sphere.dispose();
      materials.forEach((m) => m.dispose());
      renderer.dispose();
      canvas.remove();
    },
  };
}
