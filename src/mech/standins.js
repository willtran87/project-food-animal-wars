// A mech is some seventy pieces, drawn one by one: by the camera, again in the floor's reflection, and by each of its two shadow lights. Stand-ins
// draw them together: one for each material that several pieces share, and one, invisible, that casts the shadows of all of them. Every piece is a
// bone of its stand-ins: whatever moves or hides a piece does the same to what is drawn of it. The pieces stay, and everything goes on moving them.
import * as THREE from 'three';

const HIDDEN = 1; // a layer that no camera looks at
const GONE = new THREE.Matrix4().set(0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0); // every point in one place: nothing to see

/** A piece is drawn only while it and everything between it and `root` is shown. One that was taken off is not drawn at all. */
const shown = (o, root) => { for (; o !== root; o = o.parent) if (!o || !o.visible) return false; return true; };

class Pieces extends THREE.Skeleton {
  constructor(root, pieces) { super(pieces, pieces.map(() => new THREE.Matrix4())); this.root = root; } // the points stay in the measures of their piece
  update() {
    this.bones.forEach((o, i) => (shown(o, this.root) ? o.matrixWorld : GONE).toArray(this.boneMatrices, i * 16));
    if (this.boneTexture !== null) this.boneTexture.needsUpdate = true;
  }
}

/** One shape made of many, each point tied to its piece's bone. The points and their other measures stay as they are, so that a shader which paints by them paints the same. */
function join(pieces, names, bones) {
  let points = 0, corners = 0;
  for (const { geometry: g } of pieces) { points += g.attributes.position.count; corners += g.index?.count ?? g.attributes.position.count; }
  const geometry = new THREE.BufferGeometry(), bone = new Uint16Array(points * 4), weight = new Float32Array(points * 4), index = new Uint32Array(corners);
  const sizes = names.map(k => pieces[0].geometry.attributes[k].itemSize), data = sizes.map(size => new Float32Array(points * size));
  let p = 0, c = 0;
  for (const o of pieces) {
    const g = o.geometry, n = g.attributes.position.count, first = c, at = bones.get(o), mirrored = o.matrixWorld.determinant() < 0;
    names.forEach((name, j) => {
      const from = g.attributes[name], size = sizes[j], to = data[j];
      if (from.array instanceof Float32Array && !from.isInterleavedBufferAttribute) to.set(from.array.subarray(0, n * size), p * size); // tens of thousands of points: copy them whole where possible
      else for (let k = 0, i = p * size; k < n; k++) for (let d = 0; d < size; d++) to[i++] = from.getComponent(k, d);
      if (name === 'tangent' && mirrored) for (let k = p * 4 + 3; k < (p + n) * 4; k += 4) to[k] = -to[k];
    });
    for (let k = p * 4, end = (p + n) * 4; k < end; k += 4) { bone[k] = at; weight[k] = 1; }
    const own = g.index && !g.index.normalized ? g.index.array : null;
    for (let k = 0, all = g.index?.count ?? n; k < all; k++) index[c++] = p + (own ? own[k] : g.index ? g.index.getX(k) : k);
    if (mirrored) for (let a = first; a < c; a += 3) [index[a + 1], index[a + 2]] = [index[a + 2], index[a + 1]]; // a mirrored piece is inside out
    p += n;
  }
  names.forEach((name, j) => geometry.setAttribute(name, new THREE.BufferAttribute(data[j], sizes[j])));
  geometry.setAttribute('skinIndex', new THREE.BufferAttribute(bone, 4));
  geometry.setAttribute('skinWeight', new THREE.BufferAttribute(weight, 4));
  geometry.setIndex(new THREE.BufferAttribute(index, 1));
  return geometry;
}

/** Stands in for the meshes under `root`, and returns the stand-ins. Make them anew when pieces are added. */
export function standIn(root) {
  root.updateWorldMatrix(true, true);
  const shade = new Map(), looks = new Map(), group = (map, key, o) => (map.get(key) ?? map.set(key, []).get(key)).push(o);
  root.traverse(o => {
    const m = o.material; // what is see-through, or draws in a way of its own, goes on drawing itself
    if (!o.isMesh || o.isSkinnedMesh || o.isInstancedMesh || Array.isArray(m) || m.transparent || m.alphaTest) return;
    if (o.castShadow) group(shade, m.side, o);
    group(looks, [m.uuid, o.receiveShadow, ...Object.keys(o.geometry.attributes).sort()].join(' '), o);
  });
  const drawn = [...looks.values()].filter(pieces => pieces.length > 1); // one alone has nothing to gain
  const all = [...new Set([...shade.values(), ...drawn].flat())];
  if (!all.length) return [];
  const skeleton = new Pieces(root, all), bones = new Map(all.map((o, i) => [o, i])); // one for all, so it is worked out once a picture
  const make = (pieces, names, material) => {
    const stand = new THREE.SkinnedMesh(join(pieces, names, bones), material);
    stand.bind(skeleton, new THREE.Matrix4());
    stand.isStandIn = true; stand.frustumCulled = false; stand.boundingSphere = new THREE.Sphere(); // never asked for, and slow to work out
    root.add(stand);
    return stand;
  };
  return [
    ...[...shade].map(([side, pieces]) => {
      const stand = make(pieces, ['position'], new THREE.MeshBasicMaterial({ side, colorWrite: false, depthWrite: false })); // the camera sees nothing of it
      stand.castShadow = true; stand.userData.ownMaterial = true;
      for (const o of pieces) o.castShadow = false;
      stand.casts = pieces;
      return stand;
    }),
    ...drawn.map(pieces => {
      const stand = make(pieces, Object.keys(pieces[0].geometry.attributes), pieces[0].material);
      stand.receiveShadow = pieces[0].receiveShadow;
      for (const o of pieces) o.layers.set(HIDDEN);
      stand.draws = pieces;
      return stand;
    }),
  ];
}

/** Gives the graphics card's memory back. The pieces draw themselves again. */
export function dropStandIns(stands) {
  for (const s of stands) {
    for (const o of s.casts ?? []) o.castShadow = true;
    for (const o of s.draws ?? []) o.layers.set(0);
    s.removeFromParent(); s.geometry.dispose(); s.skeleton.dispose();
    if (s.userData.ownMaterial) s.material.dispose(); // the others belong to the mech
  }
}
