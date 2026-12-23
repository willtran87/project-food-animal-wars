// Renderer, camera and bloom, shared by the mech viewer and the 3D battle.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { turn } from './gate.js';

export function createView(fov = 34) {
  const renderer = new THREE.WebGLRenderer({ antialias: false, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.18;
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(fov, 1, .3, 140);
  const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, samples: 4 }));
  const bloom = new UnrealBloomPass(new THREE.Vector2(256, 256), .38, .55, 1.15), output = new OutputPass();
  composer.addPass(new RenderPass(scene, camera)); composer.addPass(bloom); composer.addPass(output);
  /** Shaders for bloom and tone mapping, built in the background along with the first set. The stand-in shape has no normals, like the real full-screen pass: otherwise three.js would build them all again. */
  function warmPost() {
    Object.assign(output, { _outputColorSpace: renderer.outputColorSpace, _toneMapping: renderer.toneMapping }); // what the pass would set on its first frame
    output.material.defines = { SRGB_TRANSFER: '', ACES_FILMIC_TONE_MAPPING: '' };
    const quads = mats => { const s = new THREE.Scene(), g = new THREE.PlaneGeometry().deleteAttribute('normal'); for (const m of mats) s.add(new THREE.Mesh(g, m)); return s; };
    renderer.setRenderTarget(composer.renderTarget1);
    const glow = renderer.compileAsync(quads([bloom.materialHighPassFilter, ...bloom.separableBlurMaterials, bloom.compositeMaterial, bloom.blendMaterial]), camera);
    renderer.setRenderTarget(null);
    return Promise.all([glow, renderer.compileAsync(quads([output.material]), camera)]);
  }
  /** Makes the reflections of a place. three.js builds the shaders for that at their first use and waits, a third of a second in which the whole page stands still. So they
      are built in the background first. That needs parts of three.js which are not meant for others: if a new version has changed them, only the wait is back. */
  async function reflections() {
    const maps = new THREE.PMREMGenerator(renderer);
    try {
      const cube = maps._cubeMapGenerator, used = new Set();
      maps._setSize(256); maps._getSourceTarget(true);
      const target = maps._allocateTarget();
      cube.render = (to, lod, material) => used.add(material); // only asks which ones it would use
      maps._applyPMREM(target);
      delete cube.render;
      renderer.setRenderTarget(target);
      const built = [...used].map(m => { cube._boxMesh.material = m; return renderer.compileAsync(cube._boxMesh, camera); });
      renderer.setRenderTarget(null);
      await Promise.all(built);
      target.dispose();
    } catch (e) { console.warn('The reflections are built the slow way.', e); renderer.setRenderTarget(null); return new THREE.PMREMGenerator(renderer); }
    return maps;
  }
  let post; const settled = new WeakSet();
  return {
    renderer, scene, camera, composer, reflections,
    resize(w = innerWidth, h = innerHeight) {
      renderer.setSize(w, h); composer.setPixelRatio(renderer.getPixelRatio()); composer.setSize(w, h);
      camera.aspect = w / h; camera.updateProjectionMatrix();
    },
    /** Build shaders in the background, for the kind of target the scene is really drawn to, so nothing freezes later. */
    async warm() {
      await turn();
      renderer.setRenderTarget(composer.renderTarget1);
      const done = renderer.compileAsync(scene, camera);
      renderer.setRenderTarget(null);
      await Promise.all([done, post ??= warmPost()]);
    },
    /** The same for the shader that draws the shadow of a skinned model. Its settings are those that three.js gives its own shadow material: no fog, the model's picture, the other side. */
    async warmShadow(model) {
      await turn();
      const kinds = new Map(), fog = scene.fog, all = new THREE.Group();
      model.traverse(o => { if (o.isSkinnedMesh) kinds.set(o.material.side + !!o.material.map, o); });
      for (const o of kinds.values()) { const { side, map } = o.material, m = new THREE.SkinnedMesh(o.geometry, new THREE.MeshDepthMaterial({ map, side: side === THREE.FrontSide ? THREE.BackSide : side === THREE.BackSide ? THREE.FrontSide : side })); m.bind(o.skeleton, o.bindMatrix); all.add(m); }
      scene.fog = null; renderer.setRenderTarget(composer.renderTarget1);
      const done = renderer.compileAsync(all, camera, scene);
      renderer.setRenderTarget(null); scene.fog = fog;
      await done;
    },
    /** The graphics card finishes a shader when it is first used, which can take a tenth of a second. Do that one per frame, before a battle needs them all at once. */
    async settle() {
      for (const p of [...renderer.info.programs]) if (!settled.has(p) && p.isReady()) { await turn(); settled.add(p); const s = performance.now(); p.getUniforms(); if (performance.now() - s > 4) await new Promise(requestAnimationFrame); }
    },
    /** Draw the scene where nobody sees it. The graphics card only really finishes a shader when something is drawn with it. */
    rehearse() { renderer.setRenderTarget(composer.renderTarget1); renderer.render(scene, camera); renderer.setRenderTarget(null); },
    /** Explain a slow first visit in the element that `el()` returns, if it is there yet: the computer has to build each shader once, and then remembers it. Returns a function that stops. */
    progress(el) {
      const start = performance.now(), id = setInterval(() => {
        const all = renderer.info.programs;
        if (performance.now() - start > 2500 && all.length && el()) el().textContent = `Preparing the graphics, ${all.filter(p => p.isReady()).length} of ${all.length}. The next visit will be quicker.`;
      }, 200);
      return () => clearInterval(id);
    },
    /** Send textures to the graphics card one per frame, which keeps the page responsive. */
    async upload(root) {
      const pictures = new Set();
      root.traverse(o => { if (o.isMesh) for (const k of ['map', 'normalMap', 'roughnessMap']) if (o.material[k]) pictures.add(o.material[k]); });
      for (const t of pictures) { await turn(); renderer.initTexture(t); await new Promise(requestAnimationFrame); }
    },
  };
}
