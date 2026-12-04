// East & West: the logo as a real 3D object in the hero.
// The emblem is a coin with a navy rim and soft studio lighting. It settles in once on load with a light sweep,
// then only tilts gently toward the pointer. It does not spin or float. Without WebGL or with reduced motion,
// the flat logo image stays in place.
import * as THREE from 'https://unpkg.com/three@0.160.0/build/three.module.js';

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
  renderer.setClearColor(0x000000, 0);

  var SIZE = function () { return Math.min(host.clientWidth || 300, 320); };
  renderer.setSize(SIZE(), SIZE());
  host.appendChild(renderer.domElement);

  var fallback = host.querySelector('img');
  if (fallback) fallback.style.display = 'none';

  var scene = new THREE.Scene();
  var camera = new THREE.PerspectiveCamera(30, 1, 0.1, 50);
  camera.position.z = 7.2;

  var key = new THREE.DirectionalLight(0xffffff, 2.4);
  key.position.set(3, 4, 5);
  scene.add(key);
  var rim = new THREE.DirectionalLight(0x7fd6ec, 1.4);
  rim.position.set(-4, -2, -3);
  scene.add(rim);
  scene.add(new THREE.AmbientLight(0xffffff, 0.7));

  var tex = new THREE.TextureLoader().load('logo.webp', function () { render(); });
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;

  // Front and back are flat discs, so the logo reads the right way round on both sides.
  // (Textures on a cylinder's caps came out mirrored.) The navy band is an open cylinder.
  var faceMat = new THREE.MeshStandardMaterial({ map: tex, transparent: true, alphaTest: 0.05, metalness: 0.15, roughness: 0.42 });
  // Load the back texture from the file as well, instead of cloning a texture that may not have its image yet.
  var backTex = new THREE.TextureLoader().load('logo.webp', function () { render(); });
  backTex.colorSpace = THREE.SRGBColorSpace;
  backTex.anisotropy = 4;
  backTex.repeat.x = -1;
  backTex.offset.x = 1;
  var backMat = new THREE.MeshStandardMaterial({ map: backTex, transparent: true, alphaTest: 0.05, metalness: 0.15, roughness: 0.42 });
  var bandMat = new THREE.MeshStandardMaterial({ color: 0x0B2545, metalness: 0.65, roughness: 0.28, side: THREE.DoubleSide });

  var face = new THREE.Mesh(new THREE.CircleGeometry(1.6, 96), faceMat);
  face.position.z = 0.081;
  var back = new THREE.Mesh(new THREE.CircleGeometry(1.6, 96), backMat);
  back.position.z = -0.081;
  back.rotation.y = Math.PI;
  var band = new THREE.Mesh(new THREE.CylinderGeometry(1.6, 1.6, 0.16, 96, 1, true), bandMat);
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
  var INTRO_MS = 1300;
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
