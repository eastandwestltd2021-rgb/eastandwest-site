// East & West: Three.js background. Drifting dashed flight paths and a field of soft particles.
// Sits behind all content, pauses when the tab is hidden, shows one still frame for reduced motion,
// and removes itself if WebGL is unavailable (the page keeps its plain cream background).
import * as THREE from 'https://unpkg.com/three@0.160.0/build/three.module.js';

(function () {
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  var canvas = document.createElement('canvas');
  canvas.className = 'bg-three';
  canvas.setAttribute('aria-hidden', 'true');
  canvas.style.cssText = 'position:fixed;inset:0;width:100%;height:100%;z-index:-1;pointer-events:none;';
  document.body.appendChild(canvas);

  var renderer;
  try {
    renderer = new THREE.WebGLRenderer({ canvas: canvas, alpha: true, antialias: true });
  } catch (e) {
    canvas.remove();
    return;
  }
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setClearColor(0x000000, 0);

  var scene = new THREE.Scene();
  var camera = new THREE.PerspectiveCamera(45, 1, 0.1, 100);
  camera.position.z = 17;

  var sky = new THREE.Color('#1D9DBC');
  var orange = new THREE.Color('#F08863');
  function rnd(a, b) { return a + Math.random() * (b - a); }

  var group = new THREE.Group();
  scene.add(group);

  // Flight paths: soft dashed curves crossing the scene.
  for (var i = 0; i < 9; i++) {
    var pts = [];
    var y0 = rnd(-7, 7);
    for (var j = 0; j <= 6; j++) {
      pts.push(new THREE.Vector3(-30 + j * 10, y0 + Math.sin(j * 0.9 + i) * rnd(1, 3), rnd(-4, 2)));
    }
    var curve = new THREE.CatmullRomCurve3(pts);
    var geo = new THREE.BufferGeometry().setFromPoints(curve.getPoints(120));
    var mat = new THREE.LineDashedMaterial({
      color: i % 3 === 0 ? orange : sky,
      dashSize: 0.35,
      gapSize: 0.25,
      transparent: true,
      opacity: 0.32
    });
    var line = new THREE.Line(geo, mat);
    line.computeLineDistances();
    group.add(line);
  }

  // Particles: a light field of dots in the brand sky colour.
  var N = 160;
  var pos = new Float32Array(N * 3);
  for (var k = 0; k < N; k++) {
    pos[k * 3] = rnd(-28, 28);
    pos[k * 3 + 1] = rnd(-12, 12);
    pos[k * 3 + 2] = rnd(-6, 4);
  }
  var pg = new THREE.BufferGeometry();
  pg.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  var pm = new THREE.PointsMaterial({ color: sky, size: 0.09, transparent: true, opacity: 0.5 });
  var points = new THREE.Points(pg, pm);
  scene.add(points);

  function resize() {
    var w = window.innerWidth, h = window.innerHeight;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
  }
  window.addEventListener('resize', resize);
  resize();

  var running = !reduce;
  var t0 = performance.now();

  function frame(now) {
    var t = (now - t0) / 1000;
    group.rotation.y = Math.sin(t * 0.05) * 0.08;
    group.position.x = Math.sin(t * 0.07) * 0.6;
    points.rotation.y = t * 0.02;
    renderer.render(scene, camera);
    if (running) requestAnimationFrame(frame);
  }

  document.addEventListener('visibilitychange', function () {
    if (document.hidden) {
      running = false;
    } else if (!reduce && !running) {
      running = true;
      requestAnimationFrame(frame);
    }
  });

  requestAnimationFrame(frame);
})();
