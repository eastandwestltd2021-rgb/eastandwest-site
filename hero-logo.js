// East & West: the logo as a 3D coin in the hero (dark cinematic version).
// Studio reflections come from RoomEnvironment through PMREM, so the metal rim and the face catch real highlights.
// The coin settles in once with a light sweep, then tilts gently toward the pointer. No spinning or floating.
// Without WebGL or with reduced motion, the flat logo image stays in place.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

(function () {
  var host = document.getElementById('logo-hero');
  if (!host) return;

  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var renderer;
  try {
    renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
  } catch (e) {
    return;
  }
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.setClearColor(0x000000, 0);

  var SIZE = function () { return Math.min(host.clientWidth || 320, 360); };
  renderer.setSize(SIZE(), SIZE());
  host.appendChild(renderer.domElement);

  var fallback = host.querySelector('img');
  if (fallback) fallback.style.display = 'none';

  var scene = new THREE.Scene();
  var pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

  var camera = new THREE.PerspectiveCamera(30, 1, 0.1, 50);
  camera.position.z = 7.2;

  var key = new THREE.DirectionalLight(0xffffff, 1.6);
  key.position.set(3, 4, 5);
  scene.add(key);
  var sky = new THREE.PointLight(0xffffff, 1.2, 12, 1.6);
  sky.position.set(-3, -1.5, 3.5);
  scene.add(sky);

  var tex = new THREE.TextureLoader().load('logo.webp', function () { render(); });
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;

  // Front and back are flat discs so the logo reads correctly from both sides.
  // The rim is a polished metal band with a navy tint.
  var faceMat = new THREE.MeshStandardMaterial({ map: tex, transparent: true, alphaTest: 0.05, metalness: 0.35, roughness: 0.32 });
  var backTex = tex.clone();
  backTex.repeat.x = -1;
  backTex.offset.x = 1;
  backTex.needsUpdate = true;
  var backMat = new THREE.MeshStandardMaterial({ map: backTex, transparent: true, alphaTest: 0.05, metalness: 0.35, roughness: 0.32 });
  var bandMat = new THREE.MeshStandardMaterial({ color: 0x9FB6C8, metalness: 1.0, roughness: 0.18, side: THREE.DoubleSide });

  var face = new THREE.Mesh(new THREE.CircleGeometry(1.6, 128), faceMat);
  face.position.z = 0.081;
  var back = new THREE.Mesh(new THREE.CircleGeometry(1.6, 128), backMat);
  back.position.z = -0.081;
  back.rotation.y = Math.PI;
  var band = new THREE.Mesh(new THREE.CylinderGeometry(1.6, 1.6, 0.16, 128, 1, true), bandMat);
  band.rotation.x = Math.PI / 2;

  var coin = new THREE.Group();
  coin.add(face, back, band);

  var group = new THREE.Group();
  group.add(coin);
  scene.add(group);

  var pointer = { x: 0, y: 0 };
  var tilt = { x: 0, y: 0 };
  var intro = reduce ? 1 : 0;
  var introStart = performance.now();
  var INTRO_MS = 1500;
  var needsFrame = true;

  function render() { renderer.render(scene, camera); }

  function easeOut(t) { return 1 - Math.pow(1 - t, 3); }

  function frame(now) {
    var animating = false;
    if (intro < 1) {
      intro = Math.min(1, (now - introStart) / INTRO_MS);
      var e = easeOut(intro);
      group.scale.setScalar(0.85 + 0.15 * e);
      key.position.x = 3 - 6 * e;
      animating = true;
    }
    var ty = pointer.x * 0.32;
    var tx = pointer.y * 0.22;
    var dy = (ty - tilt.y) * 0.08;
    var dx = (tx - tilt.x) * 0.08;
    if (Math.abs(dy) > 0.0005 || Math.abs(dx) > 0.0005) animating = true;
    tilt.y += dy;
    tilt.x += dx;
    group.rotation.y = tilt.y;
    group.rotation.x = tilt.x;

    render();
    if (animating) requestAnimationFrame(frame);
    else needsFrame = false;
  }

  function kick() {
    if (!needsFrame) {
      needsFrame = true;
      requestAnimationFrame(frame);
    }
  }

  window.addEventListener('pointermove', function (e) {
    var r = host.getBoundingClientRect();
    pointer.x = ((e.clientX - r.left) / r.width - 0.5) * 2;
    pointer.y = ((e.clientY - r.top) / r.height - 0.5) * 2;
    kick();
  });

  window.addEventListener('resize', function () {
    renderer.setSize(SIZE(), SIZE());
    kick();
  });

  if (reduce) {
    render();
  } else {
    needsFrame = true;
    requestAnimationFrame(frame);
  }
})();
