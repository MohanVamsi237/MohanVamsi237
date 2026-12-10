import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const USER = 'MohanVamsi237';
const API = `https://github-contributions-api.jogruber.de/v4/${USER}?y=last`;
const stage = document.getElementById('stage');
const loading = document.getElementById('loading');
const errorPanel = document.getElementById('fetch-error');
const errorText = document.getElementById('fetch-error-text');
const retryButton = document.getElementById('retry');
const summary = document.getElementById('summary');
const updated = document.getElementById('updated');

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0x080e1d, 0.035);
const camera = new THREE.PerspectiveCamera(42, 1, 0.1, 180);
camera.position.set(15, 16, 23);
const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.setClearColor(0x000000, 0);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.35;
stage.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.055;
controls.enableRotate = true;
controls.enableZoom = true;
controls.enablePan = true;
controls.minDistance = 9;
controls.maxDistance = 58;
controls.maxPolarAngle = Math.PI * 0.49;
controls.target.set(0, 0.8, 0);

scene.add(new THREE.HemisphereLight(0x9bcaff, 0x11162d, 2.0));
const keyLight = new THREE.DirectionalLight(0x9bdcff, 3.2);
keyLight.position.set(-10, 20, 12);
scene.add(keyLight);
const violetLight = new THREE.PointLight(0x805cff, 65, 55);
 violetLight.position.set(12, 9, -8);
scene.add(violetLight);
const cyanLight = new THREE.PointLight(0x16bfff, 55, 50);
cyanLight.position.set(-12, 7, 10);
scene.add(cyanLight);

const city = new THREE.Group();
scene.add(city);
const floor = new THREE.Mesh(
  new THREE.PlaneGeometry(60, 30),
  new THREE.MeshStandardMaterial({ color: 0x0b1730, metalness: 0.35, roughness: 0.72 })
);
floor.rotation.x = -Math.PI / 2;
floor.position.y = -0.08;
city.add(floor);
const grid = new THREE.GridHelper(58, 58, 0x1c4770, 0x132849);
grid.position.y = -0.055;
city.add(grid);

const palette = [0x17243d, 0x164e78, 0x087eae, 0x28b6dc, 0xa78bfa];
const materials = palette.map((color, i) => new THREE.MeshStandardMaterial({
  color,
  emissive: color,
  emissiveIntensity: i === 0 ? 0.04 : 0.22 + i * 0.07,
  metalness: 0.32,
  roughness: 0.38
}));
const buildingGeometry = new THREE.BoxGeometry(0.72, 1, 0.72);
const buildingCount = 371;
const buckets = palette.map((_, i) => new THREE.InstancedMesh(buildingGeometry, materials[i], buildingCount));
buckets.forEach(mesh => { mesh.count = 0; city.add(mesh); });
const dummy = new THREE.Object3D();

function levelFor(count) {
  if (!count) return 0;
  if (count <= 2) return 1;
  if (count <= 5) return 2;
  if (count <= 9) return 3;
  return 4;
}

function normalizeContributions(payload) {
  if (Array.isArray(payload?.contributions)) return payload.contributions;
  if (payload?.contributions && typeof payload.contributions === 'object') {
    return Object.entries(payload.contributions).map(([date, count]) => ({ date, count: Number(count) || 0 }));
  }
  throw new Error('The contribution service returned an unexpected data format.');
}

function dateKey(date) {
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`;
}

function renderCity(entries) {
  const byDate = new Map(entries.map(item => [String(item.date).slice(0, 10), Math.max(0, Number(item.count) || 0)]));
  const end = new Date();
  end.setHours(0, 0, 0, 0);
  const start = new Date(end);
  start.setDate(start.getDate() - 363);
  start.setDate(start.getDate() - start.getDay());

  const days = [];
  for (const d = new Date(start); d <= end; d.setDate(d.getDate() + 1)) {
    days.push({ date: dateKey(d), count: byDate.get(dateKey(d)) || 0 });
  }
  if (!days.length || days.length > buildingCount) throw new Error('Contribution calendar size was outside the expected range.');

  let total = 0;
  buckets.forEach(mesh => { mesh.count = 0; });
  days.forEach((day, index) => {
    const week = Math.floor(index / 7);
    const weekday = index % 7;
    const level = levelFor(day.count);
    const height = day.count === 0 ? 0.12 : 0.24 + Math.min(day.count, 18) * 0.16;
    const mesh = buckets[level];
    const slot = mesh.count++;
    dummy.position.set((week - 26) * 0.88, height / 2, (weekday - 3) * 0.88);
    dummy.scale.set(1, height, 1);
    dummy.updateMatrix();
    mesh.setMatrixAt(slot, dummy.matrix);
    total += day.count;
  });
  buckets.forEach(mesh => { mesh.instanceMatrix.needsUpdate = true; });
  summary.textContent = `${total.toLocaleString()} contributions · ${days.length} days visualized`;
  updated.textContent = `Fetched ${new Date().toLocaleString()}`;
  loading.hidden = true;
  errorPanel.hidden = true;
}

async function loadContributions() {
  loading.hidden = false;
  loading.textContent = 'Loading contribution data…';
  errorPanel.hidden = true;
  retryButton.disabled = true;
  retryButton.textContent = 'Loading…';
  try {
    const response = await fetch(API, {
      cache: 'default',
      headers: { Accept: 'application/json' }
    });
    if (!response.ok) throw new Error(`Contribution API returned HTTP ${response.status}.`);
    const payload = await response.json();
    const entries = normalizeContributions(payload);
    if (!entries.length) throw new Error('The contribution API returned no daily entries.');
    renderCity(entries);
  } catch (error) {
    loading.hidden = true;
    errorText.textContent = `${error.message} Check the connection and retry.`;
    errorPanel.hidden = false;
    summary.textContent = 'Live contribution data is temporarily unavailable.';
    updated.textContent = 'Fetch failed';
  } finally {
    retryButton.disabled = false;
    retryButton.textContent = 'Retry';
  }
}

function resize() {
  const width = stage.clientWidth;
  const height = stage.clientHeight;
  if (!width || !height) return;
  camera.aspect = width / height;
  camera.updateProjectionMatrix();
  renderer.setSize(width, height, false);
}
window.addEventListener('resize', resize);
resize();

 document.getElementById('reset').addEventListener('click', () => {
  camera.position.set(15, 16, 23);
  controls.target.set(0, 0.8, 0);
  controls.update();
});
let autoRotate = false;
const rotateButton = document.getElementById('rotate');
rotateButton.addEventListener('click', () => {
  autoRotate = !autoRotate;
  controls.autoRotate = autoRotate;
  controls.autoRotateSpeed = 0.65;
  rotateButton.textContent = `Auto rotate: ${autoRotate ? 'on' : 'off'}`;
  rotateButton.setAttribute('aria-pressed', String(autoRotate));
});
retryButton.addEventListener('click', loadContributions);

function animate() {
  requestAnimationFrame(animate);
  controls.update();
  renderer.render(scene, camera);
}
animate();
loadContributions();
