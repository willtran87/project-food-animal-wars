import test from 'node:test';
import assert from 'node:assert/strict';
import { register } from 'node:module';

// the game names three.js through the import map of index.html
register(`data:text/javascript,export const resolve = (s, c, next) => s === 'three' ? { url: ${JSON.stringify(new URL('../vendor/three/build/three.module.js', import.meta.url).href)}, shortCircuit: true } : next(s, c);`);
const THREE = await import('three');
const { shadowProxy, dropProxies } = await import('../src/mech/shadows.js');

const piece = (x, material = new THREE.MeshStandardMaterial()) => {
  const m = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), material);
  m.position.x = x; m.castShadow = true;
  return m;
};
const mech = () => {
  const root = new THREE.Group(), arm = new THREE.Group(), pod = new THREE.Group();
  const meshes = [piece(0), piece(2), piece(4)];
  arm.add(meshes[1]); pod.add(meshes[2]); root.add(meshes[0], arm, pod);
  return { root, arm, pod, meshes };
};
/** Where the graphics card is told to put the first point of the n-th piece. */
const point = (proxy, n) => {
  proxy.skeleton.update();
  const k = n * proxy.skeleton.bones[0].geometry.attributes.position.count, v = new THREE.Vector3();
  return v.fromBufferAttribute(proxy.geometry.attributes.position, k).applyMatrix4(new THREE.Matrix4().fromArray(proxy.skeleton.boneMatrices, n * 16));
};

test('one stand-in casts for all the pieces and follows them', () => {
  const { root, arm, meshes } = mech(), [proxy, ...more] = shadowProxy(root);
  assert.equal(more.length, 0);
  assert.deepEqual(meshes.map(m => m.castShadow), [false, false, false]);
  assert.equal(proxy.material.colorWrite, false);
  arm.position.y = 5; root.updateMatrixWorld(true);
  const want = new THREE.Vector3().fromBufferAttribute(meshes[1].geometry.attributes.position, 0).applyMatrix4(meshes[1].matrixWorld);
  assert.ok(point(proxy, 1).distanceTo(want) < 1e-5);
});

test('what is hidden or taken off casts no shadow', () => {
  const { root, arm, pod } = mech(), [proxy] = shadowProxy(root);
  pod.visible = false; arm.removeFromParent(); root.updateMatrixWorld(true);
  const written = n => proxy.skeleton.boneMatrices.slice(n * 16, n * 16 + 16).some(x => x);
  proxy.skeleton.update();
  assert.deepEqual([0, 1, 2].map(written), [true, false, false]);
});

test('see-through pieces cast for themselves, and dropping the stand-in gives the shadows back', () => {
  const { root, meshes } = mech(), glass = piece(6, new THREE.MeshBasicMaterial({ transparent: true }));
  root.add(glass);
  const proxies = shadowProxy(root);
  assert.equal(glass.castShadow, true);
  dropProxies(proxies);
  assert.deepEqual(meshes.map(m => m.castShadow), [true, true, true]);
  assert.equal(proxies[0].parent, null);
});

test('a mirrored piece is turned right side out', () => {
  const { root, meshes } = mech();
  meshes[1].scale.x = -1;
  const [proxy] = shadowProxy(root), plain = meshes[1].geometry.index.array, n = meshes[0].geometry.attributes.position.count, at = meshes[0].geometry.index.count;
  assert.deepEqual([...proxy.geometry.index.array.slice(at, at + 3)], [plain[0] + n, plain[2] + n, plain[1] + n]);
});
