import test from 'node:test';
import assert from 'node:assert/strict';
import { register } from 'node:module';

// the game names three.js through the import map of index.html
register(`data:text/javascript,export const resolve = (s, c, next) => s === 'three' ? { url: ${JSON.stringify(new URL('../vendor/three/build/three.module.js', import.meta.url).href)}, shortCircuit: true } : next(s, c);`);
const THREE = await import('three');
const { standIn, dropStandIns } = await import('../src/mech/standins.js');

const piece = (x, material) => {
  const m = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), material);
  m.position.x = x; m.castShadow = m.receiveShadow = true;
  return m;
};
const mech = () => {
  const root = new THREE.Group(), arm = new THREE.Group(), pod = new THREE.Group(), steel = new THREE.MeshStandardMaterial();
  const meshes = [piece(0, steel), piece(2, steel), piece(4, steel)];
  arm.add(meshes[1]); pod.add(meshes[2]); root.add(meshes[0], arm, pod);
  return { root, arm, pod, meshes, steel };
};
const camera = new THREE.PerspectiveCamera();
const parts = stands => [stands.find(s => s.casts), stands.find(s => s.draws)];
const written = (stand, n) => stand.skeleton.boneMatrices.slice(n * 16, n * 16 + 16);

test('one stand-in casts and one draws all the pieces that share a material', () => {
  const { root, arm, meshes, steel } = mech(), stands = standIn(root), [shade, look] = parts(stands);
  assert.equal(stands.length, 2);
  assert.deepEqual(meshes.map(m => m.castShadow), [false, false, false]);
  assert.ok(meshes.every(m => !m.layers.test(camera.layers)));
  assert.equal(shade.material.colorWrite, false);
  assert.equal(look.material, steel);
  assert.equal(look.receiveShadow, true);
  assert.equal(look.castShadow, false);
  assert.equal(shade.skeleton, look.skeleton);
  arm.position.y = 5; root.updateMatrixWorld(true); look.skeleton.update();
  assert.deepEqual([...written(look, 1)], [...meshes[1].matrixWorld.elements]);
});

test('points and their other measures are kept as each piece has them', () => {
  const { root, meshes } = mech(), [, look] = parts(standIn(root)), n = meshes[0].geometry.attributes.position.count;
  for (const name of ['position', 'normal', 'uv']) {
    const size = meshes[1].geometry.attributes[name].itemSize;
    assert.deepEqual([...look.geometry.attributes[name].array.slice(n * size, 2 * n * size)], [...meshes[1].geometry.attributes[name].array]);
  }
});

test('what is hidden or taken off is not drawn', () => {
  const { root, arm, pod } = mech(), [, look] = parts(standIn(root));
  pod.visible = false; arm.removeFromParent(); root.updateMatrixWorld(true); look.skeleton.update();
  assert.deepEqual([0, 1, 2].map(n => written(look, n).some(x => x)), [true, false, false]);
});

test('see-through pieces and ones alone draw themselves, and dropping the stand-ins puts all back', () => {
  const { root, meshes } = mech(), glass = piece(6, new THREE.MeshBasicMaterial({ transparent: true })), lamp = piece(8, new THREE.MeshStandardMaterial());
  root.add(glass, lamp);
  const stands = standIn(root);
  assert.equal(glass.castShadow, true);
  assert.ok(glass.layers.test(camera.layers) && lamp.layers.test(camera.layers));
  assert.equal(lamp.castShadow, false); // its shadow is still cast with the others
  dropStandIns(stands);
  assert.ok([...meshes, lamp].every(m => m.castShadow && m.layers.test(camera.layers)));
  assert.ok(stands.every(s => s.parent === null));
});

test('a mirrored piece is turned right side out', () => {
  const { root, meshes } = mech();
  meshes[1].scale.x = -1;
  const [, look] = parts(standIn(root)), plain = meshes[1].geometry.index.array, n = meshes[0].geometry.attributes.position.count, at = meshes[0].geometry.index.count;
  assert.deepEqual([...look.geometry.index.array.slice(at, at + 3)], [plain[0] + n, plain[2] + n, plain[1] + n]);
});
