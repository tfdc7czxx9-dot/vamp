// Rendering kit for the 2D-3D diorama look (ADR-0002): instanced pixel sprites that take scene light, cast skewed
// silhouette shadows and glow; ground decals; lightning ribbons; low-poly rocks; tilt-shift, bloom and grading.
import * as THREE from '../vendor/three.module.min.js';

export const MAX_LIGHTS = 12;
export const PITCH = 50 * Math.PI / 180;
const FOV = 26;

const LIGHTING = `
  uniform vec4 uLights[${MAX_LIGHTS}]; uniform vec3 uLightCol[${MAX_LIGHTS}];
  uniform vec3 uAmbient, uSun, uFog; uniform vec2 uFogRange;
  vec3 pointLight(vec3 p){ vec3 c=vec3(0.); for(int i=0;i<${MAX_LIGHTS};i++){ float r=uLights[i].w; if(r<=0.) continue; vec3 d=uLights[i].xyz-p; float k=max(0.,1.-dot(d,d)/(r*r)); c+=uLightCol[i]*k*k; } return c; }
  vec3 fogged(vec3 c,float z){ return mix(c,uFog,smoothstep(uFogRange.x,uFogRange.y,z)); }`;

const quad = () => {
  const g = new THREE.InstancedBufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-.5, 0, 0, .5, 0, 0, -.5, 1, 0, .5, 1, 0]), 3));
  g.setIndex([0, 1, 2, 2, 1, 3]);
  return g;
};

/** A growable set of instances written every frame. `layout` maps attribute names to component counts. */
class Batch {
  constructor(scene, material, layout, max, order = 0) {
    this.layout = Object.entries(layout); this.max = max; this.n = 0; this.arr = {};
    this.geo = quad();
    for (const [k, c] of this.layout) {
      const a = new THREE.InstancedBufferAttribute(this.arr[k] = new Float32Array(max * c), c);
      a.setUsage(THREE.DynamicDrawUsage); this.geo.setAttribute(k, a);
    }
    this.mesh = new THREE.Mesh(this.geo, material); this.mesh.frustumCulled = false; this.mesh.renderOrder = order; scene.add(this.mesh);
  }
  begin() { this.n = 0; }
  end() {
    this.geo.instanceCount = this.n; this.mesh.visible = this.n > 0;
    for (const [k, c] of this.layout) { const a = this.geo.attributes[k]; a.clearUpdateRanges(); a.addUpdateRange(0, this.n * c); a.needsUpdate = true; }
  }
}

/** Sprites from one atlas: colour + glow sheet, camera-facing, lit at the base point. */
export class Sprites extends Batch {
  constructor(gfx, tex, glow, cell, max, xray) {
    const u = { ...gfx.uniforms, uTex: { value: tex }, uGlow: { value: glow }, uCell: { value: new THREE.Vector2(cell / tex.image.width, cell / tex.image.height) } };
    const head = `attribute vec3 iPos; attribute vec4 iSize; attribute vec2 iCell; attribute vec4 iTint; uniform vec2 uCell; varying vec2 vUv;
      vec2 cellUv(vec2 p){ vec2 q=vec2(p.x+.5,p.y); return vec2((iCell.x+q.x)*uCell.x, 1.-(iCell.y+1.-q.y)*uCell.y); }`;
    super(gfx.scene, new THREE.ShaderMaterial({
      uniforms: u, side: THREE.DoubleSide,
      vertexShader: `${LIGHTING}${head} uniform vec3 uRight,uUp; varying vec4 vTint; varying vec3 vLit; varying float vZ; varying float vV;
        void main(){ vUv=cellUv(position.xy); vV=position.y; vTint=iTint;
          vec3 c=iPos+uUp*.02; float a=iSize.z; vec2 q=vec2(position.x*iSize.x,(position.y-iSize.w)*iSize.y);
          q=vec2(q.x*cos(a)-q.y*sin(a), q.x*sin(a)+q.y*cos(a)); q.y+=iSize.w*iSize.y;
          vLit=uAmbient+uSun+pointLight(iPos+vec3(0.,.8,.5)); vLit=vLit/(1.+max(vec3(0.),vLit-1.)*.45); vec4 m=viewMatrix*vec4(c+uRight*q.x+uUp*q.y,1.); vZ=-m.z; gl_Position=projectionMatrix*m; }`,
      fragmentShader: `${LIGHTING} uniform sampler2D uTex,uGlow; varying vec2 vUv; varying vec4 vTint; varying vec3 vLit; varying float vZ; varying float vV;
        void main(){ vec4 t=texture2D(uTex,vUv); if(t.a<.5) discard; vec4 g=texture2D(uGlow,vUv);
          vec3 c=t.rgb*t.rgb*vTint.rgb*vLit*mix(.8,1.12,vV); c+=g.rgb*g.rgb*g.a*1.7; c=mix(c,vec3(1.5,1.35,1.2),vTint.a); gl_FragColor=vec4(fogged(c,vZ),1.); }`,
    }), { iPos: 3, iSize: 4, iCell: 2, iTint: 4 }, max, 5);
    // The same instances, projected onto the ground along the sun: silhouette shadows without a shadow map.
    const sm = new THREE.ShaderMaterial({
      uniforms: u, side: THREE.DoubleSide, transparent: true, depthWrite: true, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1,
      vertexShader: `${head} uniform vec3 uSunDir; void main(){ vUv=cellUv(position.xy); vec3 p=iPos; float h=position.y*iSize.y*.95+max(0.,iPos.y)*.8; p.x+=position.x*iSize.x; p.y=.012;
        p.xz+=uSunDir.xz*h; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`,
      fragmentShader: `uniform sampler2D uTex; uniform vec3 uShadow; varying vec2 vUv; void main(){ if(texture2D(uTex,vUv).a<.5) discard; gl_FragColor=vec4(uShadow,.42); }`,
    });
    this.shadow = new THREE.Mesh(this.geo, sm); this.shadow.frustumCulled = false; this.shadow.renderOrder = 2; gfx.scene.add(this.shadow);
    if (xray) { // Silhouette where something covers the sprite, so the leader never gets lost in the swarm.
      const x = new THREE.ShaderMaterial({ uniforms: u, side: THREE.DoubleSide, transparent: true, depthWrite: false, depthFunc: THREE.GreaterDepth, vertexShader: this.mesh.material.vertexShader, fragmentShader: `uniform sampler2D uTex; varying vec2 vUv; void main(){ if(texture2D(uTex,vUv).a<.5) discard; gl_FragColor=vec4(1.,.86,.5,.62); }` });
      this.xray = new THREE.Mesh(this.geo, x); this.xray.frustumCulled = false; this.xray.renderOrder = 6; gfx.scene.add(this.xray);
    }
  }
  end() { super.end(); this.shadow.visible = this.mesh.visible; }
  /** pivot: 0 rotates around the feet, .5 around the centre. */
  add(x, y, z, w, h, col, row, { flip = false, rot = 0, pivot = 0, r = 1, g = 1, b = 1, flash = 0 } = {}) {
    if (this.n >= this.max) return;
    const i = this.n++, a = this.arr;
    a.iPos.set([x, y, z], i * 3); a.iSize.set([flip ? -w : w, h, rot, pivot], i * 4); a.iCell.set([col, row], i * 2); a.iTint.set([r, g, b, flash], i * 4);
  }
}

export const DECAL = { SHADOW: 0, RING: 1, DASH: 2, PROGRESS: 3, DISC: 4, CONE: 5, GEAR: 6 };
/** Flat ground marks: rings, progress, telegraphs, soft light pools. */
export class Decals extends Batch {
  constructor(gfx, max, additive, order) {
    super(gfx.scene, new THREE.ShaderMaterial({
      uniforms: gfx.uniforms, transparent: true, depthWrite: false, blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending, side: THREE.DoubleSide,
      vertexShader: `attribute vec4 iPos; attribute vec4 iCol; attribute vec3 iKind; varying vec2 vP; varying vec4 vC; varying vec3 vK; varying float vZ;
        void main(){ vP=vec2(position.x,position.y-.5)*2.; vC=iCol; vK=iKind; vec4 m=viewMatrix*vec4(iPos.x+vP.x*iPos.w,iPos.y,iPos.z-vP.y*iPos.w,1.); vZ=-m.z; gl_Position=projectionMatrix*m; }`,
      fragmentShader: `varying vec2 vP; varying vec4 vC; varying vec3 vK; varying float vZ; uniform vec2 uFogRange; uniform float uTime;
        void main(){ float px=vK.z; vec2 p=(floor(vP*px)+.5)/px; float r=length(p), a=atan(p.y,p.x), o=0.; int k=int(vK.x+.5); float w=2.2/px;
          if(k==0) o=1.-smoothstep(.55,1.,r); else if(k==1) o=step(r,1.)*step(1.-w*1.5,r)+.16*step(r,1.);
          else if(k==2){ float s=step(.0,sin((a+vK.y)*9.)); o=step(r,1.)*step(1.-w*1.5,r)*s+step(r,1.)*.09+step(r,.9)*step(.9-w,r)*.5; }
          else if(k==3){ float f=fract(.75-a/6.28318); o=step(r,1.)*step(.80,r)*(f<=vK.y?1.:.14)+step(r,.8)*.12; }
          else if(k==4) o=pow(max(0.,1.-r),1.6);
          else if(k==5){ float d=abs(atan(sin(a-vK.y),cos(a-vK.y))); o=step(r,1.)*step(d,.52)*(.35+.65*r)*(1.-smoothstep(.75,1.,r)*.5); }
          else { float t=step(.2,sin((a+vK.y)*10.)); float R=mix(.82,1.,t); o=step(r,R)*step(.68,r); }
          o*=vC.a*(1.-smoothstep(uFogRange.x,uFogRange.y,vZ)); if(o<.004) discard; gl_FragColor=vec4(vC.rgb,o); }`,
    }), { iPos: 4, iCol: 4, iKind: 3 }, max, order);
  }
  add(kind, x, z, radius, color, alpha = 1, param = 0, y = .03) {
    if (this.n >= this.max) return;
    const i = this.n++, a = this.arr;
    a.iPos.set([x, y, z, radius], i * 4); a.iCol.set([color[0], color[1], color[2], alpha], i * 4); a.iKind.set([kind, param, Math.max(8, radius * 25)], i * 3);
  }
}

/** Camera-facing ribbons between two points (lightning, tethers). */
export class Ribbons extends Batch {
  constructor(gfx, max) {
    super(gfx.scene, new THREE.ShaderMaterial({
      uniforms: gfx.uniforms, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
      vertexShader: `attribute vec3 iA; attribute vec4 iB; attribute vec4 iCol; varying vec4 vC; varying float vS;
        void main(){ vec4 a=viewMatrix*vec4(iA,1.), b=viewMatrix*vec4(iB.xyz,1.); vec2 d=normalize(b.xy-a.xy+vec2(1e-5)); vec4 p=mix(a,b,position.y); p.xy+=vec2(-d.y,d.x)*position.x*iB.w; vC=iCol; vS=position.x*2.; gl_Position=projectionMatrix*p; }`,
      fragmentShader: `varying vec4 vC; varying float vS; void main(){ float k=1.-abs(vS); gl_FragColor=vec4(mix(vC.rgb,vec3(1.4),step(.62,k)),vC.a*step(.18,k)*(.4+k)); }`,
    }), { iA: 3, iB: 4, iCol: 4 }, max, 9);
  }
  add(ax, ay, az, bx, by, bz, w, c, alpha) {
    if (this.n >= this.max) return;
    const i = this.n++, a = this.arr; a.iA.set([ax, ay, az], i * 3); a.iB.set([bx, by, bz, w], i * 4); a.iCol.set([c[0], c[1], c[2], alpha], i * 4);
  }
}

/** Square pixel particles. */
export class Pixels extends Batch {
  constructor(gfx, max) {
    super(gfx.scene, new THREE.ShaderMaterial({
      uniforms: gfx.uniforms, transparent: true, depthWrite: false, blending: THREE.NormalBlending,
      vertexShader: `attribute vec4 iPos; attribute vec4 iCol; varying vec4 vC; uniform vec3 uRight,uUp; void main(){ vC=iCol; vec3 p=iPos.xyz+(uRight*position.x+uUp*(position.y-.5))*iPos.w; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`,
      fragmentShader: `varying vec4 vC; void main(){ gl_FragColor=vC; }`,
    }), { iPos: 4, iCol: 4 }, max, 8);
  }
  add(x, y, z, s, c, a) { if (this.n >= this.max) return; const i = this.n++; this.arr.iPos.set([x, y, z, s], i * 4); this.arr.iCol.set([c[0], c[1], c[2], a], i * 4); }
}

/** Lit, textured low-poly scenery with a projected shadow. */
export class Rocks {
  constructor(gfx, geometry, tex, max) {
    const u = { ...gfx.uniforms, uTex: { value: tex }, uTint: { value: new THREE.Color(1, 1, 1) } }; this.uniforms = u;
    const mat = new THREE.ShaderMaterial({
      uniforms: u,
      vertexShader: `varying vec3 vP,vN,vO; varying float vZ; void main(){ vec4 w=modelMatrix*instanceMatrix*vec4(position,1.); vP=w.xyz; vO=position; vN=normalize(mat3(modelMatrix)*mat3(instanceMatrix)*normal); vec4 m=viewMatrix*w; vZ=-m.z; gl_Position=projectionMatrix*m; }`,
      fragmentShader: `${LIGHTING} uniform sampler2D uTex; uniform vec3 uTint,uSunDir; varying vec3 vP,vN,vO; varying float vZ;
        void main(){ vec3 n=normalize(vN), a=abs(n); vec2 uv=a.y>a.x&&a.y>a.z?vP.xz:(a.x>a.z?vP.zy:vP.xy); vec3 t=texture2D(uTex,uv/5.12).rgb; t*=t;
          float s=max(0.,dot(n,normalize(vec3(-uSunDir.x,1.1,-uSunDir.z)))); vec3 l=uAmbient*(.55+.45*n.y)+uSun*s*1.5+pointLight(vP+n*.5)*.9; float ao=smoothstep(-.1,1.1,vP.y); gl_FragColor=vec4(fogged(t*uTint*l*mix(.45,1.,ao),vZ),1.); }`,
    });
    this.mesh = new THREE.InstancedMesh(geometry, mat, max); this.mesh.frustumCulled = false; this.mesh.renderOrder = 4; gfx.scene.add(this.mesh);
    const sm = new THREE.ShaderMaterial({
      uniforms: u, transparent: true, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1,
      vertexShader: `uniform vec3 uSunDir; void main(){ vec4 w=instanceMatrix*vec4(position,1.); w.xz+=uSunDir.xz*max(0.,w.y); w.y=.012; gl_Position=projectionMatrix*viewMatrix*w; }`,
      fragmentShader: `uniform vec3 uShadow; void main(){ gl_FragColor=vec4(uShadow,.42); }`,
    });
    this.shadow = new THREE.InstancedMesh(geometry, sm, max); this.shadow.instanceMatrix = this.mesh.instanceMatrix; this.shadow.frustumCulled = false; this.shadow.renderOrder = 2; gfx.scene.add(this.shadow);
  }
  set(list) {
    const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
    list.forEach((o, i) => this.mesh.setMatrixAt(i, m.compose(new THREE.Vector3(o.x, o.y, o.z), q.setFromEuler(e.set(o.rx || 0, o.ry, o.rz || 0)), new THREE.Vector3(o.sx, o.sy, o.sz))));
    this.mesh.count = this.shadow.count = list.length; this.mesh.instanceMatrix.needsUpdate = true;
  }
}

export function rockGeometry(seed, detail = 1) {
  let g = new THREE.IcosahedronGeometry(1, detail); const p = g.attributes.position, h = new Map(); let s = seed * 97 + 13;
  const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < p.count; i++) {
    const k = [p.getX(i), p.getY(i), p.getZ(i)].map(v => v.toFixed(2)).join(); if (!h.has(k)) h.set(k, .72 + rnd() * .5);
    const f = h.get(k); p.setXYZ(i, p.getX(i) * f, Math.max(-.25, p.getY(i) * f), p.getZ(i) * f);
  }
  g.computeVertexNormals(); return g;
}
export function blockGeometry() { const g = new THREE.BoxGeometry(1, 1, 1); g.translate(0, .5, 0); return g.toNonIndexed(); }
export function pillarGeometry(n = 8, top = .8) { const g = new THREE.CylinderGeometry(top, 1, 1, n).toNonIndexed(); g.translate(0, .5, 0); g.computeVertexNormals(); return g; }

export class Gfx {
  constructor(canvas) {
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' });
    this.renderer.outputColorSpace = THREE.LinearSRGBColorSpace; this.renderer.autoClear = true; this.renderer.info.autoReset = false;
    this.scene = new THREE.Scene(); this.camera = new THREE.PerspectiveCamera(FOV, 1, 1, 160); this.focus = new THREE.Vector3(); this.shake = 0; this.half = 8.6;
    this.uniforms = {
      uLights: { value: Array.from({ length: MAX_LIGHTS }, () => new THREE.Vector4()) }, uLightCol: { value: Array.from({ length: MAX_LIGHTS }, () => new THREE.Vector3()) },
      uAmbient: { value: new THREE.Vector3(.3, .3, .3) }, uSun: { value: new THREE.Vector3(.5, .5, .5) }, uFog: { value: new THREE.Vector3() }, uFogRange: { value: new THREE.Vector2(40, 60) },
      uSunDir: { value: new THREE.Vector3(.62, 0, -.42) }, uShadow: { value: new THREE.Vector3(0, 0, .02) }, uRight: { value: new THREE.Vector3(1, 0, 0) }, uUp: { value: new THREE.Vector3(0, 1, 0) }, uTime: { value: 0 },
    };
    this.ground = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({
      uniforms: { ...this.uniforms, uTex: { value: null }, uAccent: { value: new THREE.Vector3() } },
      vertexShader: `varying vec3 vP; varying float vZ; void main(){ vec4 w=modelMatrix*vec4(position,1.); vP=w.xyz; vec4 m=viewMatrix*w; vZ=-m.z; gl_Position=projectionMatrix*m; }`,
      fragmentShader: `${LIGHTING} uniform sampler2D uTex; uniform vec3 uAccent; varying vec3 vP; varying float vZ;
        float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
        float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
        void main(){ vec3 t=texture2D(uTex,vP.xz/5.12).rgb; t*=t; vec2 q=floor(vP.xz*25.)/25.; float a=n(q*.16)*.6+n(q*.45)*.4; t*=mix(.55,1.35,a); t=mix(t,t*uAccent*2.4,smoothstep(.62,.80,n(q*.11+40.))*.55);
          gl_FragColor=vec4(fogged(t*(uAmbient+uSun*.9+pointLight(vP)),vZ),1.); }`,
    }));
    this.ground.scale.set(200, 1, 200); this.ground.renderOrder = 1; this.scene.add(this.ground);
    this.#post(); this.lights = [];
  }

  #post() {
    const rt = () => new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, depthBuffer: false });
    this.rt = { scene: new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, magFilter: THREE.LinearFilter }), half: rt(), halfB: rt(), b1: rt(), b1b: rt(), b2: rt(), b2b: rt() };
    const vs = `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`; const mk = (fs, u) => new THREE.ShaderMaterial({ vertexShader: vs, fragmentShader: `varying vec2 vUv; ${fs}`, uniforms: u, depthTest: false, depthWrite: false });
    this.mBlur = mk(`uniform sampler2D t; uniform vec2 d; uniform float th; void main(){ vec3 c=vec3(0.); float w[5]; w[0]=.227; w[1]=.1945; w[2]=.1216; w[3]=.054; w[4]=.0162; for(int i=-4;i<=4;i++){ vec3 s=min(texture2D(t,vUv+d*float(i)).rgb,vec3(6.)); c+=max(s-th,0.)*w[i<0?-i:i]; } gl_FragColor=vec4(c,1.); }`, { t: { value: null }, d: { value: new THREE.Vector2() }, th: { value: 0 } });
    this.mFinal = mk(`uniform sampler2D tS,tH,tB1,tB2; uniform float uTilt,uBloom,uTime,uHurt,uDesat; uniform vec3 uGrade; uniform vec2 uFocus;
      void main(){ float k=smoothstep(uFocus.y,uFocus.y+.34,abs(vUv.y-uFocus.x))*uTilt; vec3 c=mix(texture2D(tS,vUv).rgb,texture2D(tH,vUv).rgb,k); c+=(texture2D(tB1,vUv).rgb*.75+texture2D(tB2,vUv).rgb*.9)*uBloom;
        c*=uGrade; c=c/(1.+c*.32)*1.18; float l=dot(c,vec3(.3,.59,.11)); c=mix(vec3(l),c,1.14-uDesat); c=pow(max(c,0.),vec3(1./2.05)); c=mix(c,c*c*(3.-2.*c),.32);
        vec2 q=vUv-.5; float v=dot(q,q); c*=1.-v*.85; c=mix(c,vec3(.75,.05,.06),uHurt*smoothstep(.08,.5,v)); c+=(fract(sin(dot(vUv*vec2(931.,517.)+uTime,vec2(12.98,78.23)))*43758.5)-.5)*.018; gl_FragColor=vec4(c,1.); }`,
      { tS: { value: null }, tH: { value: null }, tB1: { value: null }, tB2: { value: null }, uTilt: { value: 1 }, uBloom: { value: 1 }, uTime: this.uniforms.uTime, uHurt: { value: 0 }, uDesat: { value: 0 }, uGrade: { value: new THREE.Vector3(1, 1, 1) }, uFocus: { value: new THREE.Vector2(.47, .17) } });
    this.fs = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.mFinal); this.fs.frustumCulled = false; this.fsScene = new THREE.Scene(); this.fsScene.add(this.fs); this.fsCam = new THREE.Camera();
  }

  /** tier: 0 Low .. 3 Ultra */
  configure(tier, tilt) { this.tier = tier; this.tilt = tilt; this.resize(); }
  resize() {
    const w = innerWidth, h = innerHeight, cap = [1, 1.5, 2, 2.5][this.tier ?? 2], dpr = Math.min(devicePixelRatio || 1, cap) * (this.tier === 0 ? .8 : 1);
    this.renderer.setPixelRatio(dpr); this.renderer.setSize(w, h, false); const W = Math.round(w * dpr), H = Math.round(h * dpr);
    this.rt.scene.setSize(W, H); this.rt.half.setSize(W >> 1, H >> 1); this.rt.halfB.setSize(W >> 1, H >> 1); for (const k of ['b1', 'b1b']) this.rt[k].setSize(W >> 2, H >> 2); for (const k of ['b2', 'b2b']) this.rt[k].setSize(W >> 4, H >> 4);
    this.aspect = w / h; this.camera.aspect = this.aspect; this.camera.updateProjectionMatrix();
  }

  world(look, tex) {
    const v = (u, c) => { const k = new THREE.Color(c); this.uniforms[u].value.set(k.r, k.g, k.b); };
    v('uAmbient', look.ambient); v('uSun', look.sun); v('uFog', look.fog); v('uShadow', look.shadow); const a = new THREE.Color(look.accent); this.ground.material.uniforms.uAccent.value.set(a.r, a.g, a.b);
    this.ground.material.uniforms.uTex.value = tex; this.mFinal.uniforms.uGrade.value.set(...look.grade); this.renderer.setClearColor(new THREE.Color(look.fog), 1);
  }

  follow(x, z, dt, snap) {
    const k = snap ? 1 : 1 - Math.exp(-9 * dt); this.focus.x += (x - this.focus.x) * k; this.focus.z += (z - this.focus.z) * k;
    // Keep a playable width on tall windows: at least 8.5 units to each side.
    const half = Math.max(this.half, 8.5 / this.aspect), d = this.dist = half / Math.tan(FOV * Math.PI / 360); this.shake = Math.max(0, this.shake - dt * 2.6); const s = this.shake * this.shake * .55, t = performance.now() * .05;
    const ox = -(this.shift || 0) * half * this.aspect; this.camera.position.set(this.focus.x + ox + Math.sin(t * 1.7) * s, d * Math.sin(PITCH) + Math.sin(t * 2.3) * s, this.focus.z + d * Math.cos(PITCH)); this.camera.rotation.set(-PITCH, 0, 0); this.camera.updateMatrixWorld();
    this.uniforms.uUp.value.set(0, Math.cos(PITCH), -Math.sin(PITCH)); this.uniforms.uFogRange.value.set(d + half * .55, d + half * 2.1); this.ground.position.set(Math.round(this.focus.x), 0, Math.round(this.focus.z));
  }

  light(x, y, z, r, c, k = 1) { this.lights.push([x, y, z, r, c[0] * k, c[1] * k, c[2] * k]); }

  /** World point to CSS pixels. */
  project(x, y, z) { const v = this._v ??= new THREE.Vector3(); v.set(x, y, z).project(this.camera); return [(v.x + 1) / 2 * innerWidth, (1 - v.y) / 2 * innerHeight, v.z < 1]; }

  render(time) {
    this.uniforms.uTime.value = time % 1000; const U = this.uniforms, f = this.focus;
    this.lights.sort((a, b) => (Math.hypot(a[0] - f.x, a[2] - f.z) - a[3]) - (Math.hypot(b[0] - f.x, b[2] - f.z) - b[3]));
    const max = [4, 8, MAX_LIGHTS, MAX_LIGHTS][this.tier]; for (let i = 0; i < MAX_LIGHTS; i++) { const l = i < max && this.lights[i]; if (l) { U.uLights.value[i].set(l[0], l[1], l[2], l[3]); U.uLightCol.value[i].set(l[4], l[5], l[6]); } else U.uLights.value[i].w = 0; }
    this.lights.length = 0; const R = this.renderer; R.info.reset(); R.setRenderTarget(this.rt.scene); R.render(this.scene, this.camera);
    const pass = (m, to) => { this.fs.material = m; R.setRenderTarget(to); R.render(this.fsScene, this.fsCam); };
    const blur = (from, a, b, th, s) => { const u = this.mBlur.uniforms; u.t.value = from.texture; u.th.value = th; u.d.value.set(s / a.width, 0); pass(this.mBlur, a); u.t.value = a.texture; u.th.value = 0; u.d.value.set(0, s / a.height); pass(this.mBlur, b); };
    const F = this.mFinal.uniforms, tilt = this.tilt && this.tier > 0; if (tilt) blur(this.rt.scene, this.rt.halfB, this.rt.half, 0, 1.25); blur(this.rt.scene, this.rt.b1b, this.rt.b1, .82, 1.1); if (this.tier > 0) blur(this.rt.b1, this.rt.b2b, this.rt.b2, 0, 1.2);
    F.tS.value = this.rt.scene.texture; F.tH.value = this.rt.half.texture; F.tB1.value = this.rt.b1.texture; F.tB2.value = this.tier > 0 ? this.rt.b2.texture : this.rt.b1.texture; F.uTilt.value = tilt ? 1 : 0; pass(this.mFinal, null);
  }
}

export function texture(url, repeat) {
  return new THREE.TextureLoader().loadAsync(url).then(t => { t.magFilter = t.minFilter = THREE.NearestFilter; t.generateMipmaps = false; t.colorSpace = THREE.NoColorSpace; t.premultiplyAlpha = false; if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; } t.needsUpdate = true; return t; });
}
export { THREE };
