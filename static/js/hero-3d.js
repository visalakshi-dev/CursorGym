(() => {
  const canvas = document.getElementById("hero-canvas");
  if (!canvas || !window.THREE) return;
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(42, 1, 0.1, 100);
  camera.position.set(0, 0.15, 6.2);

  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;

  const group = new THREE.Group();
  scene.add(group);

  scene.add(new THREE.AmbientLight(0xc8ff00, 0.18));
  const key = new THREE.PointLight(0xc8ff00, 18, 20);
  key.position.set(3, 2.4, 4);
  scene.add(key);
  const fill = new THREE.PointLight(0xff3b1f, 10, 18);
  fill.position.set(-4, -1, 2);
  scene.add(fill);
  const rim = new THREE.DirectionalLight(0xffffff, 0.55);
  rim.position.set(-2, 4, -3);
  scene.add(rim);

  const steel = new THREE.MeshStandardMaterial({
    color: 0x9aa0a6,
    metalness: 0.96,
    roughness: 0.22,
  });
  const volt = new THREE.MeshStandardMaterial({
    color: 0xc8ff00,
    metalness: 0.4,
    roughness: 0.3,
    emissive: 0x3d4d00,
  });
  const ember = new THREE.MeshStandardMaterial({
    color: 0xff3b1f,
    metalness: 0.5,
    roughness: 0.35,
    emissive: 0x3a0c06,
  });

  const torus = new THREE.Mesh(new THREE.TorusGeometry(1.55, 0.18, 24, 80), steel);
  torus.rotation.x = Math.PI / 2.4;
  group.add(torus);

  const knot = new THREE.Mesh(new THREE.TorusKnotGeometry(0.72, 0.18, 140, 16), volt);
  group.add(knot);

  const core = new THREE.Mesh(new THREE.IcosahedronGeometry(0.42, 1), ember);
  group.add(core);

  const plates = [];
  for (let i = 0; i < 6; i += 1) {
    const plate = new THREE.Mesh(new THREE.TorusGeometry(0.55, 0.09, 12, 40), i % 2 ? volt : steel);
    plate.rotation.x = Math.PI / 2;
    plates.push(plate);
    group.add(plate);
  }

  const bars = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 3.4, 16), steel);
  bars.rotation.z = Math.PI / 2;
  group.add(bars);

  const pointer = { x: 0, y: 0 };
  window.addEventListener("pointermove", (event) => {
    pointer.x = (event.clientX / window.innerWidth) * 2 - 1;
    pointer.y = (event.clientY / window.innerHeight) * 2 - 1;
  });

  const resize = () => {
    const { clientWidth, clientHeight } = canvas.parentElement;
    camera.aspect = clientWidth / Math.max(clientHeight, 1);
    camera.updateProjectionMatrix();
    renderer.setSize(clientWidth, clientHeight, false);
  };
  window.addEventListener("resize", resize);
  resize();

  const clock = new THREE.Clock();
  const tick = () => {
    const t = clock.getElapsedTime();
    group.rotation.y = t * 0.28 + pointer.x * 0.4;
    group.rotation.x = 0.18 + pointer.y * 0.2;
    knot.rotation.x = t * 0.6;
    knot.rotation.y = t * 0.4;
    core.rotation.y = -t * 0.8;
    plates.forEach((plate, i) => {
      const a = t * 0.7 + (i / plates.length) * Math.PI * 2;
      plate.position.set(Math.cos(a) * 2.15, Math.sin(a * 1.4) * 0.55, Math.sin(a) * 2.15);
      plate.lookAt(0, 0, 0);
    });
    renderer.render(scene, camera);
    requestAnimationFrame(tick);
  };
  tick();
})();
