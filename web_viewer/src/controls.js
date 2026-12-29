// Camera controls: OrbitControls (damped) + custom first-person walkthrough
// (pointer lock, WASD + mouse look, Shift run, 1.65 m eye height, ground/terrace
// clamp via groundHeightAt, smooth tweened transitions between modes, Esc exits FP).
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { createTween, FP_SPAWN, HERO_A_CELL } from './presets.js';
import { groundHeightAt } from './placeholders.js';
import { SITE_BOUNDS } from './scene.js';

const EYE_HEIGHT = 1.65;
const WALK_SPEED = 4.2;   // m/s
const RUN_MULT = 2.2;     // Shift
const LOOK_SENS = 0.0022; // rad per px
const _doorRot = new THREE.Matrix4();
const _doorM = new THREE.Matrix4();
const _doorV = new THREE.Vector3();

export class ControlsManager {
  /**
   * @param {THREE.PerspectiveCamera} camera
   * @param {HTMLElement} domElement canvas (pointer-lock target + orbit host)
   * @param {{onModeChange?:(mode:'orbit'|'fp')=>void, onToast?:(msg:string)=>void}} hooks
   */
  constructor(camera, domElement, hooks = {}) {
    this.camera = camera;
    this.dom = domElement;
    this.hooks = hooks;
    this.mode = 'orbit';
    this.optionKey = 'A';
    this._tween = null;
    this._savedOrbit = null;
    this._keys = new Set();
    this._yaw = 0;
    this._pitch = 0;
    this._locked = false;
    this._dragLook = false; // fallback when pointer lock is unavailable (headless browsers)
    this._dragging = false;
    this._eyeY = EYE_HEIGHT;
    // R18 hero interaction: per-option wall raycast colliders + animated doors/sectional
    this._inter = { A: null, B: null };
    this._rc = new THREE.Raycaster();
    this._floor = 0;

    this.orbit = new OrbitControls(camera, domElement);
    this.orbit.enableDamping = true;
    this.orbit.dampingFactor = 0.08;
    this.orbit.maxPolarAngle = 1.60; // ~91.7°: allows pedestrian presets (camera just above target) without dipping below ground
    this.orbit.minDistance = 1.5;
    this.orbit.maxDistance = 400;
    // Explicit touch gesture map (mobile): 1 finger rotate, 2 finger pinch-zoom + pan
    this.orbit.touches = { ONE: THREE.TOUCH.ROTATE, TWO: THREE.TOUCH.DOLLY_PAN };
    this.orbit.target.set(0, 0, -8);

    document.addEventListener('keydown', (e) => this._onKey(e, true));
    document.addEventListener('keyup', (e) => this._onKey(e, false));
    document.addEventListener('pointerlockchange', () => this._onLockChange());
    document.addEventListener('pointerlockerror', () => this._onLockError());
    domElement.addEventListener('mousemove', (e) => this._onMouseMove(e));
    domElement.addEventListener('mousedown', () => { if (this.mode === 'fp' && !this._locked) this._dragging = true; });
    window.addEventListener('mouseup', () => { this._dragging = false; });

    // ── On-screen touch controls (coarse pointers): left thumb = move stick,
    //    right thumb = look. Orbit mode stays with OrbitControls' own gestures.
    this._touch = { stick: null, look: null, mx: 0, my: 0 };
    this._coarse = matchMedia('(pointer: coarse)').matches;
    this._stickEl = document.createElement('div');
    this._stickEl.id = 'touch-stick';
    this._stickEl.innerHTML = '<div id="touch-knob"></div>';
    this._stickEl.hidden = true;
    if (this._coarse) this._stickEl.classList.add('docked'); // fixed bottom-left pad, not spawn-at-touch
    document.body.appendChild(this._stickEl);
    this._knobEl = this._stickEl.firstChild;
    domElement.addEventListener('pointerdown', (e) => this._onTouchDown(e));
    window.addEventListener('pointermove', (e) => this._onTouchMove(e));
    window.addEventListener('pointerup', (e) => this._onTouchUp(e));
    window.addEventListener('pointercancel', (e) => this._onTouchUp(e));
  }

  _onTouchDown(e) {
    if (e.pointerType !== 'touch' || this.mode !== 'fp') return;
    const t = this._touch;
    if (e.clientX < this.dom.clientWidth * 0.55 && !t.stick) {
      // docked pad: knob offsets are measured from the pad center, not the touch point
      let ox = e.clientX, oy = e.clientY;
      if (this._stickEl.classList.contains('docked')) {
        const r = this._stickEl.getBoundingClientRect();
        ox = r.left + r.width / 2;
        oy = r.top + r.height / 2;
      }
      t.stick = { id: e.pointerId, ox: ox, oy: oy };
      this._stickEl.hidden = false;
      if (!this._stickEl.classList.contains('docked')) {
        this._stickEl.style.left = (e.clientX - 56) + 'px';
        this._stickEl.style.top = (e.clientY - 56) + 'px';
      }
      this._knobEl.style.transform = 'translate(0px, 0px)';
    } else if (!t.look) {
      t.look = { id: e.pointerId, lx: e.clientX, ly: e.clientY };
    }
  }

  _onTouchMove(e) {
    if (e.pointerType !== 'touch') return;
    const t = this._touch;
    if (t.stick && e.pointerId === t.stick.id) {
      let dx = e.clientX - t.stick.ox;
      let dy = e.clientY - t.stick.oy;
      const len = Math.hypot(dx, dy);
      if (len > 48) { dx *= 48 / len; dy *= 48 / len; }
      t.mx = dx / 48;
      t.my = dy / 48;
      this._knobEl.style.transform = 'translate(' + dx + 'px, ' + dy + 'px)';
    } else if (t.look && e.pointerId === t.look.id) {
      this._yaw -= (e.clientX - t.look.lx) * 0.0045;
      this._pitch = THREE.MathUtils.clamp(this._pitch - (e.clientY - t.look.ly) * 0.0045, -1.5, 1.5);
      t.look.lx = e.clientX;
      t.look.ly = e.clientY;
    }
  }

  _onTouchUp(e) {
    const t = this._touch;
    if (t.stick && e.pointerId === t.stick.id) {
      t.stick = null;
      t.mx = 0;
      t.my = 0;
      if (!this._coarse) this._stickEl.hidden = true; // docked pad stays visible in FP
    }
    if (t.look && e.pointerId === t.look.id) t.look = null;
  }

  /** Show the docked touch pad only while walking on coarse pointers. */
  _syncStick() {
    this._stickEl.hidden = !(this.mode === 'fp' && this._coarse);
    this._knobEl.style.transform = 'translate(0px, 0px)';
    this._touch.mx = 0;
    this._touch.my = 0;
  }

  _onKey(e, down) {
    const tag = document.activeElement?.tagName;
    if (tag === 'INPUT' || tag === 'TEXTAREA') return;
    const code = e.code;
    if (down) this._keys.add(code); else this._keys.delete(code);
    // Esc exits FP whether or not pointer lock is held (headless browsers may keep
    // the lock while still delivering the keydown; exitFP() releases the lock itself).
    if (down && code === 'Escape' && this.mode === 'fp') this.exitFP();
  }

  _onLockChange() {
    this._locked = document.pointerLockElement === this.dom;
    if (!this._locked && this.mode === 'fp' && !this._tween) {
      // Esc (or any unlock) exits FP — but not while we're tweening back out.
      this.exitFP();
    }
  }

  _onLockError() {
    if (this.mode !== 'fp') return;
    this._dragLook = true;
    this.hooks.onToast?.('Pointer lock unavailable — drag to look around, Esc to exit walk mode.');
  }

  _onMouseMove(e) {
    if (this.mode !== 'fp') return;
    if (this._locked) {
      this._yaw -= e.movementX * LOOK_SENS;
      this._pitch -= e.movementY * LOOK_SENS;
    } else if (this._dragLook && this._dragging) {
      this._yaw -= (e.movementX ?? 0) * LOOK_SENS;
      this._pitch -= (e.movementY ?? 0) * LOOK_SENS;
    }
    this._pitch = THREE.MathUtils.clamp(this._pitch, -1.5, 1.5);
  }

  /** Point the sun rig aims around: orbit target, or 10 m ahead of the FP camera. */
  currentLookPoint() {
    if (this.mode === 'fp') {
      const fwd = new THREE.Vector3(0, 0, -1).applyQuaternion(this.camera.quaternion);
      fwd.y = 0;
      if (fwd.lengthSq() < 1e-6) fwd.set(0, 0, -1);
      return this.camera.position.clone().addScaledVector(fwd.normalize(), 10);
    }
    return this.orbit.target.clone();
  }

  setOption(optionKey) {
    this.optionKey = optionKey;
  }

  /** GLB-mode spawn override ({x,z} in model coords) or null for FP_SPAWN. */
  setSpawn(s) {
    this._spawnOverride = s;
  }

  /** Enter first-person mode: tween to the spawn point, then request pointer lock. */
  enterFP() {
    if (this.mode === 'fp') return;
    this._floor = 0; // R18: height-map floor state resets per FP entry
    this._savedOrbit = {
      position: this.camera.position.clone(),
      target: this.orbit.target.clone(),
    };
    this.mode = 'fp';
    this.orbit.enabled = false;
    this.hooks.onModeChange?.('fp');
    this._syncStick();
    if (this._coarse) this.hooks.onToast?.('Left pad = move · drag right side = look.');
    const spawn = this._spawnOverride ?? FP_SPAWN[this.optionKey] ?? FP_SPAWN.A;
    const yaw = spawn.yaw ?? 0;
    // R51: penthouse deck height when spawning inside the hero cell (ground map = 0 up there)
    const inHero = this.optionKey === 'A' && spawn.x >= HERO_A_CELL.x0 && spawn.x <= HERO_A_CELL.x1
      && spawn.z >= HERO_A_CELL.z0 && spawn.z <= HERO_A_CELL.z1;
    const groundY = inHero ? HERO_A_CELL.y : groundHeightAt(this.optionKey, spawn.x, spawn.z);
    const toPos = new THREE.Vector3(spawn.x, groundY + EYE_HEIGHT, spawn.z);
    this._yaw = yaw; // 0 faces north (-Z); per-spawn yaw frames the approach
    this._pitch = 0;
    const lookAt = new THREE.Vector3(
      spawn.x - Math.sin(yaw) * 10, groundY + EYE_HEIGHT, spawn.z - Math.cos(yaw) * 10,
    );
    this._flyTo(toPos, lookAt, 700, () => {
      this._eyeY = toPos.y;
      this.camera.rotation.set(this._pitch, this._yaw, 0);
      if (matchMedia('(pointer: coarse)').matches) {
        // Touch devices have no pointer lock: right-side drag looks (see _onTouchMove)
        this._dragLook = true;
      } else {
        this._requestLock();
      }
    });
  }

  _requestLock() {
    try {
      const p = this.dom.requestPointerLock();
      // Chrome ≥113 returns a promise; a rejection lands in pointerlockerror too.
      if (p?.catch) p.catch(() => {});
    } catch {
      this._onLockError();
    }
  }

  /** Exit FP: release lock, tween back to the saved orbit state. */
  exitFP() {
    if (this.mode !== 'fp') return;
    this.mode = 'orbit';
    this._keys.clear();
    this._dragLook = false;
    this._syncStick();
    if (document.pointerLockElement === this.dom) document.exitPointerLock();
    this.hooks.onModeChange?.('orbit');
    const saved = this._savedOrbit ?? { position: new THREE.Vector3(0, 98, 92), target: new THREE.Vector3(0, 0, -8) };
    this._flyTo(saved.position, saved.target, 700, () => {
      this.orbit.target.copy(saved.target);
      this.orbit.enabled = true;
      this.orbit.update();
    }, 'mode');
  }

  /** Leave FP immediately (no tween) — used when a preset flight overrides walk mode. */
  exitFPInstant() {
    if (this.mode !== 'fp') return;
    this.mode = 'orbit';
    this._keys.clear();
    this._dragLook = false;
    this._syncStick();
    if (document.pointerLockElement === this.dom) document.exitPointerLock();
    this.orbit.enabled = true;
    this.hooks.onModeChange?.('orbit');
  }

  toggleFP() {
    if (this.mode === 'fp') this.exitFP(); else this.enterFP();
  }

  /**
   * Smoothly fly the camera to a preset anchor (~1.2 s by default).
   * @param {THREE.Vector3} toPos camera position
   * @param {THREE.Vector3} toTarget look-at target
   * @param {number} [duration] ms
   * @param {()=>void} [onDone]
   */
  flyTo(toPos, toTarget, duration = 1200, onDone) {
    this._flyTo(toPos, toTarget, duration, onDone, 'preset', true);
  }

  _flyTo(toPos, toTarget, duration, onDone, kind = 'mode', lerpTarget = false) {
    this._tween?.cancel();
    this._tweenKind = kind;
    // Settle any leftover OrbitControls damping so it can't fight the flight.
    if (this.mode === 'orbit' && this.orbit.enabled) {
      const df = this.orbit.dampingFactor;
      this.orbit.dampingFactor = 1;
      this.orbit.update();
      this.orbit.dampingFactor = df;
    }
    const fromPos = this.camera.position.clone();
    const fromQuat = this.camera.quaternion.clone();
    const fromTarget = this.orbit.target.clone();
    const lookMatrix = new THREE.Matrix4().lookAt(toPos, toTarget, new THREE.Vector3(0, 1, 0));
    const toQuat = new THREE.Quaternion().setFromRotationMatrix(lookMatrix);
    const tmpPos = new THREE.Vector3();
    const tmpQuat = new THREE.Quaternion();
    this._tween = createTween({
      duration,
      onUpdate: (k) => {
        tmpPos.lerpVectors(fromPos, toPos, k);
        tmpQuat.slerpQuaternions(fromQuat, toQuat, k);
        this.camera.position.copy(tmpPos);
        this.camera.quaternion.copy(tmpQuat);
        if (lerpTarget) this.orbit.target.lerpVectors(fromTarget, toTarget, k);
      },
      onComplete: () => {
        this._tween = null;
        this._tweenKind = null;
        onDone?.();
      },
    });
  }

  /** R18: door-leaf proximity swing + garage sectional fold-up (both modes). */
  _updateHeroInteraction(dt) {
    const cam = this.camera.position;
    for (const key of ['A', 'B']) {
      const it = this._inter[key];
      if (!it) continue;
      const active = key === this.optionKey;
      for (const d of it.doors) {
        // Proximity is 3D: standing on the roof / upper floor above a door must not pop it.
        const near = active && Math.hypot(cam.x - d.cx, cam.z - d.cz) < 1.5
          && Math.abs(cam.y - d.cy) < 1.6;
        d.cur = THREE.MathUtils.damp(d.cur, near ? 1.45 : 0, 8, dt);
        if (Math.abs(d.cur - d._last) > 1e-5) {
          d._last = d.cur;
          this._applyDoorPivot(d, d.sign * d.cur);
        }
      }
      if (it.panels.length && it.gc) {
        const near = active && Math.hypot(cam.x - it.gc.x, cam.z - it.gc.z) < 3.5
          && cam.y > it.gc.y - 0.9 && cam.y < it.gc.y + 2.7;
        it.panelCur = THREE.MathUtils.damp(it.panelCur, near ? 1 : 0, 4, dt);
        // R19: pure vertical slide (user ruling): rise on Y (viewer world is Y-up).
        // 28-Dec: +0.12 local Z (street side) lift-off so the panel never intersects the
        // solid wall head while rising; fade out over the last 35% of the rise so the
        // parked panel never reads as a slab stuck on the facade. Hidden => no raycast.
        const fade = THREE.MathUtils.clamp((0.9 - it.panelCur) / 0.35, 0, 1);
        for (const p of it.panels) {
          const b = p.userData.basePos;
          p.position.set(b.x, b.y + it.panelCur * 2.45, b.z + it.panelCur * 0.12);
          p.material.opacity = fade;
          p.visible = fade > 0.02;
          p.userData.hidden = !p.visible;
        }
      }
    }
  }

  /**
   * Rotate a door leaf about the vertical axis through its hinge (world point stored
   * in d.A / d.B as parent-local pre/post transforms). Works whatever the leaf's
   * parent chain transform is — the old code rewrote o.position in world coords,
   * which teleported every GLB leaf (children of HERO_A / HERO_B) off its frame.
   */
  _applyDoorPivot(d, angle) {
    _doorRot.makeRotationY(angle);
    _doorM.multiplyMatrices(d.A, _doorRot).multiply(d.B).multiply(d.baseLocal);
    _doorM.decompose(d.obj.position, d.obj.quaternion, d.obj.scale);
  }

  /** Cancel an in-flight camera tween of the given kind (user grabbed the camera). */
  cancelFlight(kind) {
    if (!this._tween) return;
    if (kind && this._tweenKind !== kind) return;
    this._tween.cancel();
    this._tween = null;
    this._tweenKind = null;
    if (this.mode === 'orbit' && this.orbit.enabled) this.orbit.update();
  }

  /**
   * R18: register hero interaction sets after a GLB load. Walls/partitions become
   * raycast colliders (FP walk blocks on them, door openings pass through); door
   * leaves get a vertical hinge pivot and open on approach; the garage sectional
   * panels fold inward-up on approach (second front door).
   * @param {'A'|'B'} key @param {THREE.Object3D} root loaded option root
   */
  collectHeroInteraction(key, root) {
    root.updateWorldMatrix(true, true);
    const walls = [];
    const doors = [];
    const panels = [];
    let gc = null;
    // R18: handle meshes are separate objects; collect up-front so each leaf can
    // bind the ones near it (they were floating in space when the leaf swung).
    const hnd = [];
    root.traverse((o) => { if (o.type === 'Mesh' && /_HND/.test(o.name)) hnd.push(o); });
    root.traverse((o) => {
      if (o.type !== 'Mesh') return;
      const n = o.name;
      if (/^HUA_D1_/.test(n)) {
        // R53: entry leaf stays STATIC - beyond it is the exterior landing with no
        // height map; a swinging leaf let walkers leave D1 and fall (same class as
        // the stair-window clip). Closed leaf blocks the ray.
        walls.push(o);
      } else if (/_LEAF$/.test(n) && (/_DOOR_/.test(n) || n.startsWith('HUA_'))) {
        // R53: hero A leaves carry no _DOOR_ tag (HUA_D5_LNDCOR_LEAF etc) - swing them too.
        // R60: A leaf names carry <hinge><opens> (e.g. _lN_LEAF) baked by hu_a_build:
        // pivot on the authored jamb and swing toward the authored room side; without
        // the token (B leaves) keep the old min-edge pivot.
        const bb = new THREE.Box3().setFromObject(o);
        const cx = (bb.min.x + bb.max.x) / 2;
        const cz = (bb.min.z + bb.max.z) / 2;
        const cy = (bb.min.y + bb.max.y) / 2;
        const alongX = bb.max.x - bb.min.x >= bb.max.z - bb.min.z;
        // R60b: tokens are scene-space: for alongX leaves 'l' = hinge at max x,
        // 'r' = hinge at min x, N/S = open toward -z/+z; for alongZ leaves 'l' =
        // hinge at max z, 'r' = hinge at min z, E/W = open toward +x/-x.
        // 28-Dec fixes:
        //  - Hero A tokens were authored pre-mirror (export flips x), so on E/W
        //    walls (alongZ) the open char flips E<->W in scene space.
        //  - Hero B leaf names carry no token (handle stays on the leaf; hinge is
        //    the jamb opposite the handle) -> scene-space table below.
        //  - alongZ sign was inverted (every N-S-wall door swung the wrong way).
        const DOOR_TOKENS_B = {
          ENTRY_MAIN: 'lW', GARAGE_HOUSE: 'rS', BATH_G: 'lE', ENTRY: 'lE',
          LAUNDRY: 'lE', LAUNDRY_YARD: 'rN', MASTER: 'rN',
          MBATH2: 'lW', BED2: 'lE', WIC2: 'lE', BATH_F: 'lE', BED3: 'lW',
          OFFICE: 'rS',
        };
        let tok = /_([lr])([EWNS])_LEAF$/.exec(n);
        if (!tok) {
          const mb = /^HUB_DOOR_(.+)_LEAF$/.exec(n);
          const tb = mb && DOOR_TOKENS_B[mb[1]];
          if (tb) tok = [null, tb[0], tb[1]];
        }
        const ah = tok ? tok[1] : 'l';
        let ao = tok ? tok[2] : null;
        if (ao && n.startsWith('HUA_')) ao = ao === 'E' ? 'W' : ao === 'W' ? 'E' : ao;
        const hx = alongX ? (ah === 'l' ? bb.max.x : bb.min.x) : cx;
        const hz = alongX ? cz : (ah === 'l' ? bb.max.z : bb.min.z);
        let sign = alongX ? 1 : -1;
        if (ao && alongX) sign = (ah === 'l' ? -1 : 1) * (ao === 'N' ? 1 : -1);
        else if (ao) sign = (ah === 'l' ? -1 : 1) * (ao === 'E' ? 1 : -1);
        // The leaf mesh is NOT translated: its local matrix is kept as the closed
        // pose and the swing is a world-space rotation about the hinge converted
        // into the parent's local frame (see _applyDoorPivot).
        o.updateWorldMatrix(true, true);
        const parent = o.parent;
        parent.updateWorldMatrix(true, false);
        const parentInv = new THREE.Matrix4().copy(parent.matrixWorld).invert();
        const A = parentInv.clone().multiply(new THREE.Matrix4().makeTranslation(hx, cy, hz));
        const B = new THREE.Matrix4().makeTranslation(-hx, -cy, -hz).multiply(parent.matrixWorld);
        o.updateMatrix();
        const baseLocal = o.matrix.clone();
        doors.push({ obj: o, sign, cur: 0, _last: 0, cx, cz, cy, A, B, baseLocal });
        walls.push(o);                        // closed leaf blocks the ray
      } else if (/HUA_WALL|HUA_PARTITION|HUB_WALL|HUB_PARTITION|PARTY_WALL/.test(n)) {
        walls.push(o);
      } else if (/_GLASS$/.test(n)) {
        // R53: window/slider/void-guard glass is not walkable - the stair window sat
        // at eye level on the stair-foot approach and walkers clipped straight through
        // it into the yard (user: "clipping out when going upstairs"). Car cabins
        // (_CAB_) and railings (_GLS) keep their own rules.
        walls.push(o);
      } else if (/^HUB_GARAGE_DOOR_(PANEL|ACCENT)/.test(n)) {
        // R19: sectional SLIDES UP (user ruling): pure +local-Z translate, no pivot.
        // Panels rise behind the wall head (hidden from street) and stack under the
        // ceiling inside; slight +local-Y (inward) keeps the stack off the wall face.
        const bb = new THREE.Box3().setFromObject(o);   // closed pose = garage centre
        const centre = bb.getCenter(new THREE.Vector3());
        o.position.set(0, 0, 0);
        o.rotation.set(0, 0, 0);
        o.userData.basePos = o.position.clone();
        // 28-Dec glitch fix: panels rise through the solid wall head (no cavity in the
        // master shell) -> clip/z-fight. Clone the material so the rise can fade the
        // panel out as it retracts; hidden panels drop out of the walk raycasts.
        o.material = o.material.clone();
        o.material.transparent = true;
        o.userData.hidden = false;
        gc = gc ? { x: (gc.x + centre.x) / 2, y: gc.y, z: (gc.z + centre.z) / 2 }
                : { x: centre.x, y: centre.y, z: centre.z };
        panels.push(o);
        walls.push(o);
      }
    });
    // Bind handle meshes to their leaves now that the tree walk is finished
    // (o.attach mutates children arrays, so it must not run inside traverse()).
    // Exact door-name match first: HUB_DOOR_MASTER_HND_A -> HUB_DOOR_MASTER_LEAF,
    // HUA_D5_LNDCOR_HND -> HUA_D5_LNDCOR_<hinge>_LEAF. Proximity-only binding stole
    // neighbours' handles (D9's handle sat on D8's leaf; GARAGE_HOUSE's handles on
    // BATH_G's leaf) because several doors are within the 1.2 m radius of each other.
    // Nearest-leaf fallback keeps unnamed handles working; handles with no swinging
    // leaf (HUA_D1_ENTRY_HND, static by R53) stay where they are.
    const doorByName = new Map(doors.map((d) => [d.obj.name, d]));
    for (const h of hnd) {
      const stem = h.name.replace(/_HND(_[A-Z0-9]+)?$/, '');
      let d = doorByName.get(stem + '_LEAF');
      if (!d) {
        d = doors.find((cand) => cand.obj.name.replace(/_[lr][EWNS]_LEAF$/, '_LEAF') === stem + '_LEAF');
      }
      if (!d) {
        if (!h.geometry.boundingBox) h.geometry.computeBoundingBox();
        const hc = h.geometry.boundingBox.clone().applyMatrix4(h.matrixWorld).getCenter(_doorV);
        let bestDist = 1.2;
        for (const cand of doors) {
          const dist = Math.hypot(hc.x - cand.cx, hc.z - cand.cz);
          if (dist <= bestDist && Math.abs(hc.y - cand.cy) <= 1.6) { bestDist = dist; d = cand; }
        }
      }
      if (d) d.obj.attach(h); // preserves world pose, registers child link
    }
    // R52: terrace railing colliders. Rail geometry is 1.10 m and walk rays fire at
    // eye height (1.65), so the real meshes can't stop a walk - merge each run
    // (S cap + W/E returns, HUA_TERR_RAIL_*) into invisible full-height proxy boxes.
    const runs = { S: new THREE.Box3(), W: new THREE.Box3(), E: new THREE.Box3() };
    root.traverse((o) => {
      const m = /^HUA_TERR_RAIL_(S|W|E)_/.exec(o.name);
      if (!m) return;
      runs[m[1]].union(new THREE.Box3().setFromObject(o));
    });
    for (const tag of ['S', 'W', 'E']) {
      const bb = runs[tag];
      if (bb.isEmpty()) continue;
      const sy = 2.2; // deck -> above eye height
      const p = new THREE.Mesh(
        new THREE.BoxGeometry(Math.max(bb.max.x - bb.min.x, 0.1), sy, Math.max(bb.max.z - bb.min.z, 0.1)),
        new THREE.MeshBasicMaterial());
      p.position.set((bb.min.x + bb.max.x) / 2, bb.min.y + sy / 2, (bb.min.z + bb.max.z) / 2);
      p.visible = false;
      p.updateMatrixWorld(true);
      walls.push(p);
    }
    this._inter[key] = { walls, doors, panels, panelCur: 0, gc };
  }

  /** Per-frame update. */
  update(dt) {
    // Doors / garage panel animate on proximity even while a camera flight is running.
    this._updateHeroInteraction(dt);
    if (this._tween) return; // camera flights own the camera while tweening
    if (this.mode === 'orbit') {
      if (this.orbit.enabled) this.orbit.update();
      return;
    }
    // ── First-person locomotion ──
    this.camera.rotation.set(this._pitch, this._yaw, 0);
    const fwd = new THREE.Vector3(-Math.sin(this._yaw), 0, -Math.cos(this._yaw));
    const right = new THREE.Vector3(Math.cos(this._yaw), 0, -Math.sin(this._yaw));
    const move = new THREE.Vector3();
    if (this._keys.has('KeyW') || this._keys.has('ArrowUp')) move.add(fwd);
    if (this._keys.has('KeyS') || this._keys.has('ArrowDown')) move.sub(fwd);
    if (this._keys.has('KeyD') || this._keys.has('ArrowRight')) move.add(right);
    if (this._keys.has('KeyA') || this._keys.has('ArrowLeft')) move.sub(right);
    if (this._touch.mx !== 0 || this._touch.my !== 0) {
      move.addScaledVector(fwd, -this._touch.my);
      move.addScaledVector(right, this._touch.mx);
    }
    if (move.lengthSq() > 0) {
      const speed = WALK_SPEED * (this._keys.has('ShiftLeft') || this._keys.has('ShiftRight') ? RUN_MULT : 1);
      move.normalize().multiplyScalar(speed * dt);
      // R18: axis-separated wall raycast cancel -> slide along walls, pass door openings
      const it = this._inter[this.optionKey];
      const p = this.camera.position;
      // 28-Dec: retracted garage panels (userData.hidden) must not block the walk rays
      const wl = it && it.walls.filter((o) => !o.userData.hidden);
      if (wl && wl.length) {
        if (move.x !== 0) {
          this._rc.set(new THREE.Vector3(p.x, p.y, p.z), new THREE.Vector3(Math.sign(move.x), 0, 0));
          this._rc.far = Math.abs(move.x) + 0.22;
          if (this._rc.intersectObjects(wl, false).length) move.x = 0;
        }
        if (move.z !== 0) {
          this._rc.set(new THREE.Vector3(p.x, p.y, p.z), new THREE.Vector3(0, 0, Math.sign(move.z)));
          this._rc.far = Math.abs(move.z) + 0.22;
          if (this._rc.intersectObjects(wl, false).length) move.z = 0;
        }
      }
      this.camera.position.add(move);
    }
    // Bounds + ground/terrace clamp (waypoint-snap style, smoothed vertically).
    this.camera.position.x = THREE.MathUtils.clamp(this.camera.position.x, SITE_BOUNDS.minX, SITE_BOUNDS.maxX);
    this.camera.position.z = THREE.MathUtils.clamp(this.camera.position.z, SITE_BOUNDS.minZ, SITE_BOUNDS.maxZ);
    // R18: floor state for the 2D height map (B has two overlapping floors);
    // hysteresis inside the stair band flips it, elsewhere it persists.
    if (this.optionKey === 'B') {
      const pp = this.camera.position;
      // R53: latch band = stair band local x[0.20,1.20] -> scene 117.775..118.775
      // (plus 0.2 margins). Was 101.575..102.575 from the pre-28-Dec hero position,
      // so _floor never flipped on the stairs: head of ramp (2.80) stepped into the
      // interior band with stale floor 0 dropped the camera to GF = clipping out.
      if (pp.x >= 117.575 && pp.x <= 118.975) {
        // latch UF past the ramp head / GF before the ramp foot; hysteresis mid-band
        if (pp.z >= -29.40) this._floor = 1;
        else if (pp.z <= -32.90) this._floor = 0;
        else this._floor = pp.z > -31.15 ? 1 : 0;
      }
    }
    // R51: penthouse deck - walk height inside the hero A cell while the camera is up there
    let gy = groundHeightAt(this.optionKey, this.camera.position.x, this.camera.position.z, this._floor);
    if (this.optionKey === 'A' && this.camera.position.y > 6
        && this.camera.position.x >= HERO_A_CELL.x0 && this.camera.position.x <= HERO_A_CELL.x1
        && this.camera.position.z >= HERO_A_CELL.z0 && this.camera.position.z <= HERO_A_CELL.z1) gy = HERO_A_CELL.y;
    const targetY = gy + EYE_HEIGHT;
    this._eyeY = THREE.MathUtils.damp(this._eyeY, targetY, 10, dt);
    this.camera.position.y = this._eyeY;
  }
}
