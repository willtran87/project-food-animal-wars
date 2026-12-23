// Drones have many joints and many materials. Drawn piece by piece, six of them would cost more than both mechs together.
// So each becomes one skinned mesh for each material, whose bones are the joints: they still move, in a handful of draws.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const holder = o => o.isMesh || o.isGroup && /mesh$/.test(o.name); // what only holds the shape of a joint: "wingL.mesh" in the file

/** Weld a freshly loaded model, in place. Its joints and markers stay as they are. */
export function weld(root) {
  root.updateWorldMatrix(true, true);
  const home = root.matrixWorld.clone().invert(), bones = [], rest = [], kinds = new Map(), pieces = [];
  root.traverse(o => { if (o.isMesh) pieces.push(o); });
  for (const o of pieces) {
    let joint = o.parent; while (joint !== root && holder(joint)) joint = joint.parent;
    let i = bones.indexOf(joint);
    if (i < 0) { i = bones.push(joint) - 1; rest.push(home.clone().multiply(joint.matrixWorld).invert()); }
    const g = o.geometry.index ? o.geometry.clone() : null, to = home.clone().multiply(o.matrixWorld);
    if (!g) throw Error(`${root.name}: ${o.name} has no index`);
    g.applyMatrix4(to);
    if (to.determinant() < 0) { const a = g.index.array; for (let k = 0; k < a.length; k += 3) [a[k], a[k + 1]] = [a[k + 1], a[k]]; } // a mirrored half is inside out
    const n = g.attributes.position.count, index = new Uint8Array(n * 4), weight = new Uint8Array(n * 4);
    for (let k = 0; k < n; k++) { index[k * 4] = i; weight[k * 4] = 255; }
    g.setAttribute('skinIndex', new THREE.BufferAttribute(index, 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(weight, 4, true));
    if (!kinds.has(o.material)) kinds.set(o.material, []);
    kinds.get(o.material).push(g);
  }
  for (const o of pieces) { let p = o; while (p !== root && holder(p) && !p.children.length) { const up = p.parent; p.removeFromParent(); p = up; } }
  const skeleton = new THREE.Skeleton(bones, rest);
  for (const [material, list] of kinds) {
    const m = new THREE.SkinnedMesh(mergeGeometries(list), material);
    m.geometry.computeBoundingSphere(); m.boundingSphere = m.geometry.boundingSphere.clone(); m.boundingSphere.radius *= 1.35; // room for wings and legs
    m.bind(skeleton, new THREE.Matrix4()); root.add(m);
  }
  return root;
}
/** A copy with joints of its own. The shapes are shared. */
export function twin(root) {
  const copy = root.clone(true), from = [], to = [];
  root.traverse(o => from.push(o)); copy.traverse(o => to.push(o));
  let skeleton;
  for (const o of to) if (o.isSkinnedMesh) { skeleton ??= new THREE.Skeleton(o.skeleton.bones.map(b => to[from.indexOf(b)]), o.skeleton.boneInverses); o.bind(skeleton, o.bindMatrix); }
  copy.userData.skeleton = skeleton;
  return copy;
}
