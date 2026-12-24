// Haze, smoke and dust are some hundred sprites with one picture, and three.js draws each by itself. Here they are drawn in one call, the far ones
// first. The sprites stay where they were and go on being moved as before; the camera just no longer sees them.
import * as THREE from 'three';

const HIDDEN = 1; // a layer that no camera looks at
const after = (src, chunk, code) => src.replace(`#include <${chunk}>`, `#include <${chunk}>\n${code}`);
const shown = o => { for (; o; o = o.parent) if (!o.visible) return false; return true; };

/** Draws like a SpriteMaterial that blends normally: always facing the camera, turned by `rotation`, faded by `opacity`. */
function facing(map) {
  const mat = new THREE.MeshBasicMaterial({ map, transparent: true, depthWrite: false });
  mat.onBeforeCompile = s => {
    s.vertexShader = after(s.vertexShader, 'common', 'attribute vec2 turn; varying float vFade;').replace('#include <project_vertex>', `
      vec4 mvPosition = modelViewMatrix * vec4(instanceMatrix[3].xyz, 1.0);
      vec2 corner = position.xy * vec2(length(instanceMatrix[0].xyz), length(instanceMatrix[1].xyz));
      float st = sin(turn.x), ct = cos(turn.x);
      mvPosition.xy += vec2(ct * corner.x - st * corner.y, st * corner.x + ct * corner.y);
      gl_Position = projectionMatrix * mvPosition;
      vFade = turn.y;`);
    s.fragmentShader = after(after(s.fragmentShader, 'common', 'varying float vFade;'), 'color_fragment', 'diffuseColor.a *= vFade;');
  };
  return mat;
}

export class Haze {
  constructor(map, room = 512) {
    this.map = map; this.room = room;
    const geometry = new THREE.PlaneGeometry(1, 1);
    this.turn = new THREE.InstancedBufferAttribute(new Float32Array(room * 2), 2).setUsage(THREE.DynamicDrawUsage);
    geometry.setAttribute('turn', this.turn);
    const mesh = this.mesh = new THREE.InstancedMesh(geometry, facing(map), room);
    mesh.setColorAt(0, new THREE.Color()); // made now, so that the first shader is the one that stays
    mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage); mesh.instanceColor.setUsage(THREE.DynamicDrawUsage);
    mesh.frustumCulled = false; mesh.count = 0;
  }

  /** Whether a sprite can be drawn here. */
  takes(o) { const m = o.material; return o.isSprite && m.map === this.map && m.blending === THREE.NormalBlending && m.fog; }

  /** Gather up `sprites` for the next picture. mirrored: for the reflection in the floor, seen from below. */
  update(sprites, camera, mirrored = false) {
    camera.updateMatrixWorld();
    const e = camera.matrixWorldInverse.elements, list = [];
    for (const s of sprites) {
      if (!shown(s) || !s.material.opacity) continue;
      s.updateWorldMatrix(true, false);
      const m = s.matrixWorld.elements;
      list.push({ s, depth: e[2] * m[12] + e[6] * (mirrored ? -m[13] : m[13]) + e[10] * m[14] + e[14] }); // the further away, the lower
    }
    list.sort((a, b) => a.depth - b.depth);
    const { mesh, turn, room } = this, n = Math.min(list.length, room);
    list.forEach(({ s }, i) => {
      s.layers.set(i < n ? HIDDEN : 0); // more than there is room for: the rest draw themselves
      if (i >= n) return;
      mesh.setMatrixAt(i, s.matrixWorld);
      mesh.setColorAt(i, s.material.color);
      turn.setXY(i, s.material.rotation, s.material.opacity);
    });
    mesh.count = n;
    mesh.instanceMatrix.needsUpdate = mesh.instanceColor.needsUpdate = turn.needsUpdate = true;
  }

  dispose() { this.mesh.removeFromParent(); this.mesh.geometry.dispose(); this.mesh.material.dispose(); this.mesh.dispose(); }
}
