// Tank tracks: one link and one road wheel from the model, repeated all the way round and moved along as the hull drives.
import * as THREE from 'three';
import { belt } from './belt.js';

export class Tracks {
  /** hull: the node they belong to. link, wheel: nodes with one of each, which are replaced. spec: see `track` in frames.js. */
  constructor(hull, link, wheel, spec) {
    Object.assign(this, spec, { belt: belt(spec.loop), roll: [0, 0] });
    const repeat = (node, count) => {
      const meshes = [];
      node.updateWorldMatrix(true, true);
      node.traverse(o => { if (o.isMesh) meshes.push(o); });
      node.removeFromParent();
      return meshes.map(m => { const i = new THREE.InstancedMesh(m.geometry, m.material, count); i.frustumCulled = false; hull.add(i); return i; });
    };
    this.shoes = repeat(link, this.links * 2);
    this.wheels = repeat(wheel, this.axles.length * 2);
    this.drive(0, 0);
  }
  /** Metres that the left and the right track have moved on. */
  drive(left, right) {
    const o = new THREE.Object3D();
    [left, right].forEach((d, s) => {
      this.roll[s] += d;
      const x = s ? -this.x : this.x;
      for (let i = 0; i < this.links; i++) {
        const [y, z, a] = this.belt.at(i / this.links + this.roll[s] / this.belt.length);
        o.position.set(x, z, -y); o.rotation.set(a, 0, 0); o.scale.set(1, 1, 1); o.updateMatrix();
        for (const m of this.shoes) m.setMatrixAt(s * this.links + i, o.matrix);
      }
      this.axles.forEach((y, i) => {
        o.position.set(x, this.axle, -y); o.rotation.set((s ? -1 : 1) * this.roll[s] / this.radius, s ? Math.PI : 0, 0, 'YXZ'); o.updateMatrix(); // the right ones are turned round, hub outwards
        for (const m of this.wheels) m.setMatrixAt(s * this.axles.length + i, o.matrix);
      });
    });
    for (const m of [...this.shoes, ...this.wheels]) m.instanceMatrix.needsUpdate = true;
  }
}
