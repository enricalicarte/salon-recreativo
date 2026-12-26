/* © 2026 Enric Alicarte · Alica Games Studio · Salón Recreativo. Todos los derechos reservados. Prohibida la copia, redistribución o publicación de este código en otros sitios sin permiso escrito. */
/* Avatares 3D (personajes.js) dentro de juegos que dibujan en un canvas 2D.
   Cada figura tiene su escena y su renderizador pequeño: se dibuja en un canvas aparte y se pega
   en el canvas del juego con drawImage, en el sitio y a la escala que diga el juego.
   personajes.js pesa 5 MB: se carga en segundo plano y, mientras tanto, el juego dibuja lo de siempre. */
import * as THREE from 'three';

let mod = null, carga = null;
/** carga personajes.js una sola vez; devuelve el módulo o null si falla */
export function cargar() {
  if (!carga) carga = import('./personajes.js').then(m => (mod = m)).catch(e => { console.warn('avatares no disponibles', e); return null; });
  return carga;
}
export const listo = () => !!mod;
export { THREE };

/**
 * Figura 3D.
 * opts: opciones de crearPersonaje (portero, chica, camiseta…)
 * caja: zona del mundo que cabe en su canvas, en metros, vista de frente desde +Z:
 *   { x0, x1, y0, y1, dist } (dist: distancia de la cámara; más lejos = menos perspectiva)
 */
export class Figura {
  constructor(opts, caja, luz = {}) {
    this.p = mod.crearPersonaje(opts);
    this.caja = Object.assign({ x0: -1.5, x1: 1.5, y0: -.1, y1: 2.2, dist: 14 }, caja);
    this.scene = new THREE.Scene();
    this.g = new THREE.Group(); this.g.add(this.p.root); this.scene.add(this.g);   // grupo: sirve para reflejar la figura (otra pierna)
    this.scene.add(new THREE.HemisphereLight(luz.cielo || 0xdfe8ff, luz.suelo || 0x302a50, luz.hemi ?? 1.5));
    const sol = new THREE.DirectionalLight(luz.sol || 0xffffff, luz.fuerza ?? 2.2); sol.position.set(2, 5, 6); this.scene.add(sol);
    const rim = new THREE.DirectionalLight(luz.borde || 0x9fd8ff, luz.bordeF ?? 1.1); rim.position.set(-4, 3, -5); this.scene.add(rim);
    const c = this.caja, cx = (c.x0 + c.x1) / 2, cy = (c.y0 + c.y1) / 2;
    this.cam = new THREE.PerspectiveCamera(2 * Math.atan((c.y1 - c.y0) / 2 / c.dist) * 180 / Math.PI, (c.x1 - c.x0) / (c.y1 - c.y0), .5, c.dist * 3);
    this.cam.position.set(cx, cy, c.dist); this.cam.lookAt(cx, cy, 0); this.cam.updateMatrixWorld();
    this.cv = document.createElement('canvas');
    this.ren = new THREE.WebGLRenderer({ canvas: this.cv, alpha: true, antialias: true, premultipliedAlpha: true });
    this.ren.setClearColor(0, 0); this.ren.outputColorSpace = THREE.SRGBColorSpace;
    this.ren.toneMapping = THREE.ACESFilmicToneMapping; this.ren.toneMappingExposure = luz.exp ?? 1.05;
    this.pxm = 0; this.alpha = 1; this.v = new THREE.Vector3();
  }
  /** refleja la figura de izquierda a derecha (chutar con la otra pierna, tirarse al otro lado) */
  espejo(b) { this.g.scale.x = b ? -1 : 1; }
  /** punto en coordenadas del personaje (p.balon, p.centro()) pasado a la escena */
  mundo(v, out = new THREE.Vector3()) { out.copy(v); out.x *= this.g.scale.x; return out; }
  /** píxeles del canvas por metro (se ajusta solo; se redondea para no recrear el canvas a cada fotograma) */
  _talla(pxm) {
    pxm = Math.max(20, Math.min(260, Math.round(pxm / 4) * 4));
    if (pxm === this.pxm) return; this.pxm = pxm;
    const c = this.caja; this.ren.setSize(Math.round((c.x1 - c.x0) * pxm), Math.round((c.y1 - c.y0) * pxm), false);
  }
  /** dónde cae un punto del mundo en el canvas de la figura (píxeles) */
  enCanvas(p) { this.v.copy(p).project(this.cam); return { u: (this.v.x + 1) / 2 * this.cv.width, v: (1 - this.v.y) / 2 * this.cv.height }; }
  /**
   * Dibuja la figura en ctx: el punto del mundo `ancla` cae en (sx, sy) y un metro mide `pxmPantalla` píxeles de pantalla.
   * dpr: densidad de píxeles del canvas del juego (para que no se vea borroso).
   */
  dibuja(ctx, ancla, sx, sy, pxmPantalla, dpr = 1, alpha = 1) {
    if (alpha <= .01) return;
    this._talla(pxmPantalla * Math.min(2, dpr));
    this.p.root.updateMatrixWorld(true);
    this.ren.render(this.scene, this.cam);
    const a = this.enCanvas(ancla), s = pxmPantalla / this.pxm;
    const ga = ctx.globalAlpha; ctx.globalAlpha = ga * alpha;
    ctx.drawImage(this.cv, sx - a.u * s, sy - a.v * s, this.cv.width * s, this.cv.height * s);
    ctx.globalAlpha = ga;
  }
  /** posición en pantalla de un punto del mundo, con el mismo encaje que la última llamada a dibuja */
  aPantalla(p, ancla, sx, sy, pxmPantalla) { const a = this.enCanvas(ancla), b = this.enCanvas(p), s = pxmPantalla / this.pxm; return { x: sx + (b.u - a.u) * s, y: sy + (b.v - a.v) * s }; }
}

/** instante en que el balón sale del pie en un movimiento con balón (primer movimiento del balón) */
export function contacto(p, id) {
  const M = mod.MOVIMIENTOS[id]; if (!M) return 0;
  p.haz(id, { mezcla: 0 }); p.ponEn(0); const b0 = p.balon ? p.balon.clone() : null; if (!b0) return 0;
  for (let t = .02; t < M.duracion; t += .02) { p.ponEn(t); if (p.balon && p.balon.distanceTo(b0) > .02) return t - .02; }
  return 0;
}
