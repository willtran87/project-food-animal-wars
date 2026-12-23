// A mech is some seventy pieces, and each of its two shadow lights drew every one of them again. A shadow has no colours, so one invisible
// stand-in, made of the same pieces, casts it for all of them. Each piece is a bone of it: whatever moves a piece moves its shadow.
import * as THREE from 'three';

const GONE = new THREE.Matrix4().set(0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0); // every point in one place: no shadow

/** A piece casts only while it and everything between it and `root` is shown. One that was taken off casts nothing. */
const shown = (o, root) => { for (; o !== root; o = o.parent) if (!o || !o.visible) return false; return true; };

class Pieces extends THREE.Skeleton {
  constructor(root, pieces) { super(pieces, pieces.map(() => new THREE.Matrix4())); this.root = root; } // the points stay in the measures of their piece
  update() {
    this.bones.forEach((o, i) => (shown(o, this.root) ? o.matrixWorld : GONE).toArray(this.boneMatrices, i * 16));
    if (this.boneTexture !== null) this.boneTexture.needsUpdate = true;
  }
}

function join(pieces) {
  let points = 0, corners = 0;
  for (const { geometry: g } of pieces) { points += g.attributes.position.count; corners += g.index?.count ?? g.attributes.position.count; }
  const position = new Float32Array(points * 3), bone = new Uint16Array(points * 4), weight = new Float32Array(points * 4), index = new Uint32Array(corners);
  let p = 0, c = 0;
  pieces.forEach((o, i) => {
    const g = o.geometry, from = g.attributes.position, n = from.count, first = c;
    if (from.array instanceof Float32Array && from.itemSize === 3 && !from.isInterleavedBufferAttribute) position.set(from.array.subarray(0, n * 3), p * 3); // tens of thousands of points: copy them whole where possible
    else for (let k = 0, at = p * 3; k < n; k++) { position[at++] = from.getX(k); position[at++] = from.getY(k); position[at++] = from.getZ(k); }
    for (let k = p * 4, end = (p + n) * 4; k < end; k += 4) { bone[k] = i; weight[k] = 1; }
    const own = g.index && !g.index.normalized ? g.index.array : null;
    for (let k = 0, all = g.index?.count ?? n; k < all; k++) index[c++] = p + (own ? own[k] : g.index ? g.index.getX(k) : k);
    if (o.matrixWorld.determinant() < 0) for (let a = first; a < c; a += 3) [index[a + 1], index[a + 2]] = [index[a + 2], index[a + 1]]; // a mirrored piece is inside out
    p += n;
  });
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.BufferAttribute(position, 3));
  geometry.setAttribute('skinIndex', new THREE.BufferAttribute(bone, 4));
  geometry.setAttribute('skinWeight', new THREE.BufferAttribute(weight, 4));
  geometry.setIndex(new THREE.BufferAttribute(index, 1));
  return geometry;
}

/** Stands in for the shadows of the meshes under `root`, and returns the stand-ins: one for each way the pieces face. Make them anew when pieces are added. */
export function shadowProxy(root) {
  root.updateWorldMatrix(true, true);
  const sides = new Map();
  root.traverse(o => {
    const m = o.material; // what is see-through, or casts in a way of its own, goes on casting for itself
    if (!o.isMesh || o.isSkinnedMesh || o.isInstancedMesh || !o.castShadow || Array.isArray(m) || m.transparent || m.alphaTest) return;
    if (!sides.has(m.side)) sides.set(m.side, []);
    sides.get(m.side).push(o);
  });
  return [...sides].filter(([, pieces]) => pieces.length > 1).map(([side, pieces]) => {
    const proxy = new THREE.SkinnedMesh(join(pieces), new THREE.MeshBasicMaterial({ side, colorWrite: false, depthWrite: false })); // the camera sees nothing of it
    proxy.bind(new Pieces(root, pieces), new THREE.Matrix4());
    proxy.isShadowProxy = true; proxy.castShadow = true; proxy.frustumCulled = false; proxy.boundingSphere = new THREE.Sphere(); // never asked for, and slow to work out
    for (const o of pieces) o.castShadow = false;
    root.add(proxy);
    return proxy;
  });
}

/** Gives the graphics card's memory back. The pieces cast for themselves again. */
export function dropProxies(proxies) {
  for (const q of proxies) { for (const o of q.skeleton.bones) o.castShadow = true; q.removeFromParent(); q.geometry.dispose(); q.material.dispose(); q.skeleton.dispose(); }
}
