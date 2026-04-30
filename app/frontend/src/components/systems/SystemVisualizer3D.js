/**
 * SystemVisualizer3D — Vanilla Three.js (no R3F dependency).
 * Premium dark scene with reflective floor, volumetric light cones,
 * lux-based lighting, and orbit controls.
 */
import React, { useRef, useEffect, useCallback } from 'react';
import * as THREE from 'three';

function fixtureType(f) {
  const n = (f.name || '').toUpperCase();
  if (/LINEAR|L\d+XW/i.test(n)) return 'linear';
  if (/WALL|WASHER/i.test(n)) return 'wall-washer';
  return 'spotlight';
}

function parseLumens(f) {
  const raw = f.lumen_output || f.specs?.lumen_output || '';
  const m = String(raw).match(/([\d.]+)/);
  return m ? parseFloat(m[1]) : 0;
}

function parseBeamAngle(f) {
  const raw = f.beam_angle || f.specs?.beam_angle || '';
  const m = String(raw).match(/([\d.]+)/);
  if (m) return parseFloat(m[1]);
  const ft = fixtureType(f);
  if (ft === 'linear') return 120;
  if (ft === 'wall-washer') return 90;
  return 36;
}

/** Create a volumetric cone mesh for visible light beam */
function createVolumeCone(height, topRadius, bottomRadius, color, opacity) {
  const geo = new THREE.CylinderGeometry(topRadius, bottomRadius, height, 24, 1, true);
  const mat = new THREE.MeshBasicMaterial({
    color, transparent: true, opacity, side: THREE.DoubleSide,
    depthWrite: false, blending: THREE.AdditiveBlending,
  });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.y = -height / 2;
  return mesh;
}

/* ── Build the premium 3D scene ── */
function buildScene(config, fixtureStates, globalDim, selectedFixture) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#0D0D0F');
  scene.fog = new THREE.FogExp2(0x0D0D0F, 0.12);

  // 3-point lighting
  const ambient = new THREE.AmbientLight(0x222233, 0.3);
  scene.add(ambient);
  // Key light
  const key = new THREE.DirectionalLight(0xffffff, 0.5);
  key.position.set(3, 5, 2);
  key.castShadow = true;
  key.shadow.mapSize.width = 2048;
  key.shadow.mapSize.height = 2048;
  key.shadow.camera.near = 0.1;
  key.shadow.camera.far = 20;
  key.shadow.camera.left = -5;
  key.shadow.camera.right = 5;
  key.shadow.camera.top = 5;
  key.shadow.camera.bottom = -5;
  scene.add(key);
  // Fill light
  const fill = new THREE.DirectionalLight(0x8888AA, 0.2);
  fill.position.set(-3, 3, -2);
  scene.add(fill);
  // Rim light (gold accent)
  const rim = new THREE.DirectionalLight(0xC4A265, 0.15);
  rim.position.set(0, 1, -4);
  scene.add(rim);
  // Hemisphere
  const hemi = new THREE.HemisphereLight(0x222244, 0x111111, 0.2);
  scene.add(hemi);

  // Materials
  const trackMat = new THREE.MeshStandardMaterial({ color: 0x1A1A1A, roughness: 0.15, metalness: 0.92 });
  const goldMat = new THREE.MeshStandardMaterial({ color: 0xC4A265, roughness: 0.25, metalness: 0.8 });
  const darkMat = new THREE.MeshStandardMaterial({ color: 0x0A0A0A, roughness: 0.85 });
  const bodyMat = new THREE.MeshStandardMaterial({ color: 0x111111, roughness: 0.18, metalness: 0.82 });
  const selMat = new THREE.MeshStandardMaterial({ color: 0xC4A265, roughness: 0.22, metalness: 0.8, emissive: 0xC4A265, emissiveIntensity: 0.15 });
  const lensMat = (on, dim, lumens) => {
    const lmFactor = Math.min(lumens / 400, 2.5);
    return new THREE.MeshStandardMaterial({
      color: on ? 0xFFC940 : 0x111111,
      emissive: on ? 0xFFC940 : 0x000000,
      emissiveIntensity: on ? (dim / 80) * lmFactor : 0,
      roughness: 0.05, transparent: true, opacity: 0.95,
    });
  };

  // Floor — dark with subtle reflection
  const floorMat = new THREE.MeshStandardMaterial({
    color: 0x0F0F0F, roughness: 0.65, metalness: 0.2,
  });
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), floorMat);
  floor.rotation.x = -Math.PI / 2;
  floor.position.y = -1.8;
  floor.receiveShadow = true;
  scene.add(floor);

  // Subtle grid on floor (premium look)
  const gridHelper = new THREE.GridHelper(12, 30, 0x1A1A1A, 0x141414);
  gridHelper.position.y = -1.79;
  scene.add(gridHelper);

  // Environment ground plane glow
  const glowFloorMat = new THREE.MeshBasicMaterial({
    color: 0xC4A265, transparent: true, opacity: 0.01, side: THREE.DoubleSide,
  });
  const glowFloor = new THREE.Mesh(new THREE.PlaneGeometry(8, 8), glowFloorMat);
  glowFloor.rotation.x = -Math.PI / 2;
  glowFloor.position.y = -1.78;
  scene.add(glowFloor);

  // Track points
  const scale = 0.55;
  const dims = config.dimensions || {};
  let pts;
  const isCurvedLayout = ['full-circle', 'half-circle', 'quarter-circle', 'custom-arc'].includes(config.layout);

  if (isCurvedLayout) {
    // Generate arc points for curved track
    const diameterMM = dims.diameter || 800;
    const r = (diameterMM / 1000) * scale * 0.5; // radius in scene units
    let startAngle, endAngle;
    if (config.layout === 'full-circle') { startAngle = 0; endAngle = Math.PI * 2; }
    else if (config.layout === 'half-circle') { startAngle = 0; endAngle = Math.PI; }
    else if (config.layout === 'quarter-circle') { startAngle = 0; endAngle = Math.PI / 2; }
    else { const a = (dims.arc_angle || 180) * (Math.PI / 180); startAngle = 0; endAngle = a; }

    const numPts = Math.max(16, Math.round((endAngle - startAngle) / (Math.PI / 16)));
    pts = [];
    for (let i = 0; i <= numPts; i++) {
      const a = startAngle + (endAngle - startAngle) * (i / numPts);
      pts.push([r * Math.cos(a), 0, r * Math.sin(a)]);
    }
  } else if (config.layout === 'l-shape') {
    const a1 = (dims.arm1 || 3) * scale, a2 = (dims.arm2 || 2) * scale;
    pts = [[0, 0, 0], [a1, 0, 0], [a1, 0, a2]];
  } else if (config.layout === 'u-shape') {
    const a1 = (dims.arm1 || 3) * scale, a2 = (dims.arm2 || 2) * scale, a3 = (dims.arm3 || 3) * scale;
    pts = [[0, 0, a1], [0, 0, 0], [a2, 0, 0], [a2, 0, a3]];
  } else if (config.layout === 'rectangle') {
    const w = (dims.length || 3) * scale, h = (dims.width || 2) * scale;
    pts = [[0, 0, 0], [w, 0, 0], [w, 0, h], [0, 0, h], [0, 0, 0]];
  } else {
    const len = (dims.length || 3) * scale;
    pts = [[-len / 2, 0, 0], [len / 2, 0, 0]];
  }

  const xs = pts.map(p => p[0]), zs = pts.map(p => p[2]);
  const cx = (Math.min(...xs) + Math.max(...xs)) / 2, cz = (Math.min(...zs) + Math.max(...zs)) / 2;

  // Track segments
  const segs = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const s = pts[i], e = pts[i + 1];
    const dx = e[0] - s[0], dz = e[2] - s[2];
    const len = Math.sqrt(dx * dx + dz * dz);
    const angle = Math.atan2(dz, dx);
    const mx = (s[0] + e[0]) / 2 - cx, mz = (s[2] + e[2]) / 2 - cz;

    const group = new THREE.Group();
    group.position.set(mx, 0, mz);
    group.rotation.y = -angle;

    // Main rail body
    const rail = new THREE.Mesh(new THREE.BoxGeometry(len, 0.055, 0.085), trackMat);
    rail.castShadow = true;
    group.add(rail);
    // Gold magnetic strip
    const strip = new THREE.Mesh(new THREE.BoxGeometry(len - 0.01, 0.01, 0.022), goldMat);
    strip.position.y = -0.01;
    group.add(strip);
    // Inner slot
    const slot = new THREE.Mesh(new THREE.BoxGeometry(len - 0.02, 0.025, 0.04), darkMat);
    slot.position.y = -0.025;
    group.add(slot);
    // Top bevel highlight
    const bevelMat = new THREE.MeshStandardMaterial({ color: 0x333333, roughness: 0.2, metalness: 0.9 });
    const bevel = new THREE.Mesh(new THREE.BoxGeometry(len, 0.004, 0.088), bevelMat);
    bevel.position.y = 0.029;
    group.add(bevel);

    scene.add(group);
    segs.push({ start: s, end: e });
  }

  // Corner joints — only for straight tracks with corners
  if (!isCurvedLayout && pts.length > 2) {
    for (let i = 1; i < pts.length - 1; i++) {
      const p = pts[i];
      const cj = new THREE.Group();
      cj.position.set(p[0] - cx, 0, p[2] - cz);
      const outer = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.055, 0.065, 32), trackMat);
      cj.add(outer);
      const inner = new THREE.Mesh(new THREE.CylinderGeometry(0.028, 0.028, 0.03, 20), goldMat);
      inner.position.y = 0.01;
      cj.add(inner);
      scene.add(cj);
    }
  }

  // End caps — for non-closed layouts
  const isClosedLayout = config.layout === 'rectangle' || config.layout === 'full-circle';
  if (!isClosedLayout && pts.length >= 2) {
    [pts[0], pts[pts.length - 1]].forEach(p => {
      const ec = new THREE.Mesh(
        new THREE.BoxGeometry(0.03, 0.055, 0.085),
        new THREE.MeshStandardMaterial({ color: 0x222222, roughness: 0.3, metalness: 0.8 })
      );
      ec.position.set(p[0] - cx, 0, p[2] - cz);
      ec.castShadow = true;
      scene.add(ec);
    });
  }

  // Place fixtures with lux-based lighting + volumetric cones
  const fixtures = config.fixtures || [];
  const totalLen = segs.reduce((s, seg) => s + Math.hypot(seg.end[0] - seg.start[0], seg.end[2] - seg.start[2]), 0);
  const spacing = totalLen / (fixtures.length + 1);

  fixtures.forEach((f, i) => {
    const target = spacing * (i + 1);
    let acc = 0, pos = [0, 0, 0];
    for (const seg of segs) {
      const dx = seg.end[0] - seg.start[0], dz = seg.end[2] - seg.start[2];
      const segL = Math.hypot(dx, dz);
      if (acc + segL >= target) {
        const t = (target - acc) / segL;
        pos = [seg.start[0] + dx * t - cx, 0, seg.start[2] + dz * t - cz];
        break;
      }
      acc += segL;
    }

    const state = fixtureStates[f.config_id] || { on: true, dim: globalDim };
    const isSel = selectedFixture === f.config_id;
    const ft = fixtureType(f);
    const lumens = parseLumens(f);
    const beamAngle = parseBeamAngle(f);
    const lmFactor = lumens > 0 ? Math.min(lumens / 400, 2.5) : 1;
    const fg = new THREE.Group();
    fg.position.set(pos[0], pos[1], pos[2]);

    // Magnetic connector
    const conn = new THREE.Mesh(new THREE.BoxGeometry(0.022, 0.018, 0.018), goldMat);
    conn.position.y = -0.032;
    fg.add(conn);

    if (ft === 'linear') {
      const body = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.028, 0.045), isSel ? selMat : bodyMat);
      body.position.y = -0.052;
      body.castShadow = true;
      fg.add(body);
      const diff = new THREE.Mesh(new THREE.BoxGeometry(0.21, 0.01, 0.025), lensMat(state.on, state.dim, lumens));
      diff.position.y = -0.068;
      fg.add(diff);
      [-0.09, 0.09].forEach(x => {
        const clip = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.014, 0.018), goldMat);
        clip.position.set(x, -0.038, 0);
        fg.add(clip);
      });
      if (state.on && lumens > 0) {
        const intensity = (state.dim / 100) * lmFactor * 4;
        const pl = new THREE.PointLight(0xFFC940, intensity, 3.5 * lmFactor, 2);
        pl.position.y = -0.08;
        pl.castShadow = true;
        fg.add(pl);
        // Volumetric glow
        const vCone = createVolumeCone(1.6 * lmFactor, 0.01, 0.25 * lmFactor, 0xFFC940, 0.03 * (state.dim / 100));
        vCone.position.y -= 0.08;
        fg.add(vCone);
      }
    } else if (ft === 'wall-washer') {
      const body = new THREE.Mesh(new THREE.CylinderGeometry(0.038, 0.03, 0.038, 20), isSel ? selMat : bodyMat);
      body.position.y = -0.052;
      body.castShadow = true;
      fg.add(body);
      const lens = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.022, 0.008, 20), lensMat(state.on, state.dim, lumens));
      lens.position.y = -0.073;
      fg.add(lens);
      if (state.on && lumens > 0) {
        const intensity = (state.dim / 100) * lmFactor * 3;
        const pl = new THREE.PointLight(0xFFC940, intensity, 3 * lmFactor, 2);
        pl.position.y = -0.08;
        pl.castShadow = true;
        fg.add(pl);
        const vCone = createVolumeCone(1.4 * lmFactor, 0.01, 0.2 * lmFactor, 0xFFC940, 0.025 * (state.dim / 100));
        vCone.position.y -= 0.08;
        fg.add(vCone);
      }
    } else {
      // Spotlight
      const body = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.028, 0.055, 24), isSel ? selMat : bodyMat);
      body.position.y = -0.058;
      body.castShadow = true;
      fg.add(body);
      // Reflector ring
      const ring = new THREE.Mesh(
        new THREE.TorusGeometry(0.033, 0.005, 10, 24),
        new THREE.MeshStandardMaterial({ color: 0x1A1A1A, roughness: 0.3, metalness: 0.7 })
      );
      ring.position.y = -0.034;
      ring.rotation.x = Math.PI / 2;
      fg.add(ring);
      // Heatsink fins
      for (let a = 0; a < 360; a += 30) {
        const fin = new THREE.Mesh(
          new THREE.BoxGeometry(0.002, 0.035, 0.006),
          new THREE.MeshStandardMaterial({ color: 0x1A1A1A, roughness: 0.4, metalness: 0.6 })
        );
        const rad = (a * Math.PI) / 180;
        fin.position.set(Math.cos(rad) * 0.031, -0.058, Math.sin(rad) * 0.031);
        fin.rotation.y = rad;
        fg.add(fin);
      }
      // Lens
      const lens = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.008, 20), lensMat(state.on, state.dim, lumens));
      lens.position.y = -0.088;
      fg.add(lens);
      if (state.on && lumens > 0) {
        const beamRad = (beamAngle * Math.PI / 180) / 2;
        const intensity = (state.dim / 100) * lmFactor * 6;
        const coneBottom = 1.7 * Math.tan(beamRad) * lmFactor;
        const sl = new THREE.SpotLight(0xFFC940, intensity, 5 * lmFactor, beamRad, 0.45, 1.5);
        sl.position.y = -0.095;
        sl.castShadow = true;
        sl.shadow.mapSize.width = 512;
        sl.shadow.mapSize.height = 512;
        const target = new THREE.Object3D();
        target.position.set(0, -2.5, 0);
        fg.add(target);
        sl.target = target;
        fg.add(sl);
        // Volumetric spotlight cone
        const vCone = createVolumeCone(1.7 * lmFactor, 0.008, coneBottom * 0.6, 0xFFC940, 0.04 * (state.dim / 100));
        vCone.position.y -= 0.095;
        fg.add(vCone);
      }
    }

    // Selection ring (animated glow)
    if (isSel) {
      const selRing = new THREE.Mesh(
        new THREE.TorusGeometry(0.05, 0.004, 10, 28),
        new THREE.MeshStandardMaterial({ color: 0xC4A265, emissive: 0xC4A265, emissiveIntensity: 3 })
      );
      selRing.rotation.x = Math.PI / 2;
      selRing.position.y = -0.04;
      fg.add(selRing);
    }

    scene.add(fg);
  });

  // Driver unit
  if (config.drivers && config.drivers.length > 0) {
    const dg = new THREE.Group();
    const maxX = Math.max(...xs) - cx;
    dg.position.set(maxX + 0.45, -0.65, 0.55);
    const db = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.055, 0.09), bodyMat);
    db.castShadow = true;
    dg.add(db);
    const led = new THREE.Mesh(
      new THREE.SphereGeometry(0.007, 12, 12),
      new THREE.MeshStandardMaterial({ color: 0x4CAF50, emissive: 0x4CAF50, emissiveIntensity: 5 })
    );
    led.position.set(-0.055, 0.028, 0);
    dg.add(led);
    // LED glow
    const ledGlow = new THREE.PointLight(0x4CAF50, 0.3, 0.3, 2);
    ledGlow.position.copy(led.position);
    dg.add(ledGlow);
    scene.add(dg);
  }

  return scene;
}

export default function SystemVisualizer3D({ config, fixtureStates, globalDim, selectedFixture }) {
  const mountRef = useRef(null);
  const rendererRef = useRef(null);
  const cameraRef = useRef(null);
  const sceneRef = useRef(null);
  const animRef = useRef(null);
  const orbit = useRef({ isDown: false, x: 0, y: 0, theta: 0.7, phi: 0.75, dist: 2.8 });

  const rebuildScene = useCallback(() => {
    if (sceneRef.current) {
      sceneRef.current.traverse(obj => {
        if (obj.geometry) obj.geometry.dispose();
        if (obj.material) {
          if (Array.isArray(obj.material)) obj.material.forEach(m => m.dispose());
          else obj.material.dispose();
        }
      });
    }
    sceneRef.current = buildScene(config, fixtureStates, globalDim, selectedFixture);
  }, [config, fixtureStates, globalDim, selectedFixture]);

  useEffect(() => {
    const el = mountRef.current;
    if (!el) return;

    const w = el.clientWidth, h = el.clientHeight || 480;
    const camera = new THREE.PerspectiveCamera(42, w / h, 0.01, 60);
    cameraRef.current = camera;

    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false, powerPreference: 'high-performance' });
    renderer.setSize(w, h);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.6;
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    rendererRef.current = renderer;
    el.appendChild(renderer.domElement);

    rebuildScene();

    // Orbit controls
    const o = orbit.current;
    const onDown = e => { o.isDown = true; o.x = e.clientX; o.y = e.clientY; el.style.cursor = 'grabbing'; };
    const onUp = () => { o.isDown = false; el.style.cursor = 'grab'; };
    const onMove = e => {
      if (!o.isDown) return;
      o.theta -= (e.clientX - o.x) * 0.005;
      o.phi = Math.max(0.15, Math.min(1.5, o.phi - (e.clientY - o.y) * 0.005));
      o.x = e.clientX; o.y = e.clientY;
    };
    const onWheel = e => { o.dist = Math.max(0.5, Math.min(6, o.dist + e.deltaY * 0.002)); e.preventDefault(); };
    renderer.domElement.addEventListener('pointerdown', onDown);
    renderer.domElement.addEventListener('pointerup', onUp);
    renderer.domElement.addEventListener('pointermove', onMove);
    renderer.domElement.addEventListener('wheel', onWheel, { passive: false });

    // Animation loop
    const animate = () => {
      animRef.current = requestAnimationFrame(animate);
      const ox = o.dist * Math.sin(o.phi) * Math.cos(o.theta);
      const oy = o.dist * Math.cos(o.phi);
      const oz = o.dist * Math.sin(o.phi) * Math.sin(o.theta);
      camera.position.set(ox, oy, oz);
      camera.lookAt(0, -0.5, 0);
      if (sceneRef.current) renderer.render(sceneRef.current, camera);
    };
    animate();

    const onResize = () => {
      const w2 = el.clientWidth, h2 = el.clientHeight || 480;
      camera.aspect = w2 / h2;
      camera.updateProjectionMatrix();
      renderer.setSize(w2, h2);
    };
    window.addEventListener('resize', onResize);

    return () => {
      cancelAnimationFrame(animRef.current);
      window.removeEventListener('resize', onResize);
      renderer.domElement.removeEventListener('pointerdown', onDown);
      renderer.domElement.removeEventListener('pointerup', onUp);
      renderer.domElement.removeEventListener('pointermove', onMove);
      renderer.domElement.removeEventListener('wheel', onWheel);
      renderer.dispose();
      if (el.contains(renderer.domElement)) el.removeChild(renderer.domElement);
    };
  }, []);

  useEffect(() => {
    rebuildScene();
  }, [rebuildScene]);

  return (
    <div ref={mountRef} className="w-full rounded-2xl overflow-hidden" data-testid="viz-3d-canvas"
      style={{ height: 480, background: '#0D0D0F', cursor: 'grab' }} />
  );
}
