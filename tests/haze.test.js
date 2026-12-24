import test from 'node:test';
import assert from 'node:assert/strict';
import { register } from 'node:module';

// the game names three.js through the import map of index.html
register(`data:text/javascript,export const resolve = (s, c, next) => s === 'three' ? { url: ${JSON.stringify(new URL('../vendor/three/build/three.module.js', import.meta.url).href)}, shortCircuit: true } : next(s, c);`);
const THREE = await import('three');
const { Haze } = await import('../src/mech/haze.js');

const map = new THREE.Texture();
const puff = (z, extra) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map, ...extra })); s.position.z = z; return s; };
const camera = new THREE.PerspectiveCamera();
camera.position.set(0, 0, 10);
const zOf = (haze, i) => { const m = new THREE.Matrix4(); haze.mesh.getMatrixAt(i, m); return m.elements[14]; };

test('the sprites are drawn together, the far ones first, and no longer by themselves', () => {
  const haze = new Haze(map), sprites = [puff(2), puff(-6), puff(0)];
  haze.update(sprites, camera);
  assert.equal(haze.mesh.count, 3);
  assert.deepEqual([0, 1, 2].map(i => zOf(haze, i)), [-6, 0, 2]);
  assert.ok(sprites.every(s => !s.layers.test(camera.layers)));
  haze.dispose();
});

test('what is hidden or faded out is left out', () => {
  const haze = new Haze(map), away = new THREE.Group(), inside = puff(1);
  away.add(inside); away.visible = false;
  haze.update([inside, puff(2, { opacity: 0 }), puff(3)], camera);
  assert.equal(haze.mesh.count, 1);
  assert.equal(zOf(haze, 0), 3);
});

test('only normally blended sprites with the shared picture are taken, and the ones over the limit draw themselves', () => {
  const haze = new Haze(map, 2);
  assert.ok(haze.takes(puff(0)));
  assert.ok(!haze.takes(puff(0, { blending: THREE.AdditiveBlending })));
  assert.ok(!haze.takes(puff(0, { fog: false })));
  assert.ok(!haze.takes(puff(0, { map: new THREE.Texture() })));
  const sprites = [puff(0), puff(1), puff(2)];
  haze.update(sprites, camera);
  assert.equal(haze.mesh.count, 2);
  assert.equal(sprites.filter(s => s.layers.test(camera.layers)).length, 1);
});
