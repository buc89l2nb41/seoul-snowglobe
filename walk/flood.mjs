// 첫 물살: 얕은 물 방정식을 격자 위에서 실시간으로 풀고(HLLC, 2차), 거품과 물보라를 얹는다.
// 격자 좌표: x 동쪽, y 북쪽(three의 -z). 상태 = (깊이, 깊이×속도x, 깊이×속도y, 거품)
export function makeFlood(T, ren, c) {
  const { U, PN, COMMON, PANO, LIT, RINGS, D0, touch, S } = c, gl = ren.getContext();
  const X0 = -24, Y0 = -38, WX = 48, WY = 57.6, DX = touch ? .16 : .10, NX = Math.round(WX / DX), NY = Math.round(WY / DX), DT = touch ? .006 : .004;
  const cam = new T.Camera, scn = new T.Scene, tri = new T.Mesh(new T.PlaneGeometry(2, 2)); tri.frustumCulled = false; scn.add(tri);
  const rt = (w, h, type, f, n = 1) => { const o = { type, format: T.RGBAFormat, minFilter: f, magFilter: f, depthBuffer: false, generateMipmaps: false }; return n > 1 ? new T.WebGLMultipleRenderTargets(w, h, n, o) : new T.WebGLRenderTarget(w, h, o) };
  const pass = (m, t) => { tri.material = m; ren.setRenderTarget(t); ren.render(scn, cam) };
  const quad = (fs, u) => new T.RawShaderMaterial({ glslVersion: T.GLSL3, depthTest: false, depthWrite: false, uniforms: u, vertexShader: 'in vec3 position;out vec2 u;void main(){u=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: 'precision highp float;precision highp int;precision highp sampler2D;\n' + fs });

  /* ---- 물을 막는 것: 성문 벽, 문짝, 담장, 받침돌, 기둥, 나무 ---- */
  const mask = new Uint8Array(NX * NY), box = (a, b, p, q) => { for (let j = Math.max(0, Math.floor((p - Y0) / DX)); j < Math.min(NY, (q - Y0) / DX); j++) for (let i = Math.max(0, Math.floor((a - X0) / DX)); i < Math.min(NX, (b - X0) / DX); i++) mask[j * NX + i] = 255 };
  const disc = (x, y, r) => { for (let j = Math.floor((y - r - Y0) / DX); j <= (y + r - Y0) / DX; j++) for (let i = Math.floor((x - r - X0) / DX); i <= (x + r - X0) / DX; i++) if (i >= 0 && j >= 0 && i < NX && j < NY && Math.hypot(X0 + (i + .5) * DX - x, Y0 + (j + .5) * DX - y) < r) mask[j * NX + i] = 255 };
  let x = -13; const site = []; for (const [cx, r] of D0.doors) { box(x, cx - r, -5.1, 5.1); x = cx + r; for (const s of [-1, 1]) { const q = cx + s * (r - .11); box(q - .05, q + .05, .4, .4 + r * .96); site.push([cx + s * r, -5.2], [cx + s * r, 5.3]) } } box(x, 13, -5.1, 5.1);
  for (const s of [-1, 1]) { box(s * 18.5 - 5.5, s * 18.5 + 5.5, -.4, .4); box(s * 23.8 - .4, s * 23.8 + .4, -38, 20); box(s * 8.6 - 1, s * 8.6 + 1, -15.2, -13.2); site.push([s * 8.6, -13.2], [s * 7.6, -13.4]); disc(s * 6.2, 15.5, .6); for (const y of [-9.4, -16.6, -23.8, 11.5]) { disc(s * 3.9, y, .26); site.push([s * 3.9, y + .3]) } }
  for (const t of D0.trees) if (Math.abs(t[0]) < 23 && t[1] < 19 && t[1] > -37) disc(t[0], t[1], .2);
  box(-24, 24, 19.3, 20);
  const M = new T.DataTexture(mask, NX, NY, T.RedFormat, T.UnsignedByteType); M.needsUpdate = true;

  /* ---- 거품 무늬와 잔물결 (이어 붙는 타일) ---- */
  const n = 512, tile = new Uint8Array(n * n * 4), hgt = new Float32Array(n * n), foam = new Float32Array(n * n);
  let seed = 9; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (const [k, a] of [[7, .50], [17, .30], [41, .20]]) { const P = Float32Array.from({ length: k * k * 2 }, rnd); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const u = i / n * k, v = j / n * k, a0 = Math.floor(u), b0 = Math.floor(v); let d1 = 9, d2 = 9; for (let q = -1; q < 2; q++) for (let p = -1; p < 2; p++) { const e = (((b0 + q) % k + k) % k * k + ((a0 + p) % k + k) % k) * 2, d = Math.hypot(a0 + p + P[e] - u, b0 + q + P[e + 1] - v); if (d < d1) { d2 = d1; d1 = d } else if (d < d2) d2 = d } foam[j * n + i] += a * (1 - Math.min(1, (d2 - d1) * 1.7)) } }
  for (let o = 0, k = 5, a = .5; o < 6; o++, k *= 2, a *= .56) { const P = Float32Array.from({ length: k * k }, rnd), g = (i, j) => P[(j % k) * k + i % k]; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { let u = i / n * k, v = j / n * k; const p = Math.floor(u), q = Math.floor(v); u -= p; v -= q; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); const h = (g(p, q) * (1 - u) + g(p + 1, q) * u) * (1 - v) + (g(p, q + 1) * (1 - u) + g(p + 1, q + 1) * u) * v; hgt[j * n + i] += a * (1 - Math.abs(2 * h - 1)) } }
  { const at = (i, j) => hgt[((j + n) % n) * n + (i + n) % n]; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const e = (j * n + i) * 4; tile[e] = 128 + 127 * Math.max(-1, Math.min(1, (at(i + 1, j) - at(i - 1, j)) * 7)); tile[e + 1] = 128 + 127 * Math.max(-1, Math.min(1, (at(i, j + 1) - at(i, j - 1)) * 7)); tile[e + 2] = 255 * Math.min(1, foam[j * n + i]); tile[e + 3] = 255 * Math.min(1, hgt[j * n + i] / 1.05) } }
  const TI = new T.DataTexture(tile, n, n, T.RGBAFormat, T.UnsignedByteType); TI.wrapS = TI.wrapT = T.RepeatWrapping; TI.generateMipmaps = true; TI.minFilter = T.LinearMipmapLinearFilter; TI.magFilter = T.LinearFilter; TI.anisotropy = 8; TI.needsUpdate = true;

  const GRID = `const vec2 O=vec2(${X0.toFixed(1)},${Y0.toFixed(1)}),WD=vec2(${WX.toFixed(1)},${WY.toFixed(1)});const float DX=${DX.toFixed(3)};const ivec2 SZ=ivec2(${NX},${NY});`;
  /* ---- 흐름 계산 ---- */
  const sim = quad(GRID + `uniform sampler2D st,mk;uniform float dt,src,time;uniform vec4 pl;in vec2 u;out vec4 o;const float G=9.81;
  bool solid(ivec2 p){return p.x<0||p.x>=SZ.x||p.y>=SZ.y||(p.y>=0&&texelFetch(mk,p,0).r>.5);}
  vec3 prim(ivec2 p){p.y=max(p.y,0);vec3 q=texelFetch(st,p,0).xyz;return q.x<.0015?vec3(q.x,0.,0.):vec3(q.x,q.yz/q.x);}
  vec3 mm(vec3 a,vec3 b){return mix(vec3(0.),sign(a)*min(abs(a),abs(b)),step(vec3(0.),a*b));}
  vec3 face(ivec2 p,ivec2 d){ // p와 p+d 사이로 지나가는 양 (수직 성분을 y에 둔다)
   bool sa=solid(p),sb=solid(p+d);if(sa&&sb)return vec3(0.);vec3 a=prim(p),b=prim(p+d);if(d.y==1){a=a.xzy;b=b.xzy;}
   if(sa){a=b*vec3(1.,-1.,1.);}else if(sb){b=a*vec3(1.,-1.,1.);}else{vec3 e=prim(p-d),f=prim(p+2*d);if(d.y==1){e=e.xzy;f=f.xzy;}vec3 s1=solid(p-d)?vec3(0.):mm(a-e,b-a),s2=solid(p+2*d)?vec3(0.):mm(b-a,f-b);if(min(a.x,b.x)>.01){a+=.5*s1;b-=.5*s2;}}
   float ca=sqrt(G*max(a.x,0.)),cb=sqrt(G*max(b.x,0.));if(a.x<1e-4&&b.x<1e-4)return vec3(0.);
   float sl=min(a.y-ca,b.y-cb),sr=max(a.y+ca,b.y+cb);if(a.x<1e-4)sl=b.y-2.*cb;if(b.x<1e-4)sr=a.y+2.*ca;
   vec2 fa=vec2(a.x*a.y,a.x*a.y*a.y+.5*G*a.x*a.x),fb=vec2(b.x*b.y,b.x*b.y*b.y+.5*G*b.x*b.x),f=sl>=0.?fa:sr<=0.?fb:(sr*fa-sl*fb+sl*sr*(vec2(b.x,b.x*b.y)-vec2(a.x,a.x*a.y)))/(sr-sl);
   return vec3(f,f.x*(f.x>0.?a.z:b.z));}
  float hs(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
  float fo(ivec2 p,float d){p=clamp(p,ivec2(0),SZ-1);return solid(p)?d:texelFetch(st,p,0).a;}
  void main(){ivec2 p=ivec2(gl_FragCoord.xy);if(solid(p)){o=vec4(0.);return;}vec4 q=texelFetch(st,p,0);const ivec2 I=ivec2(1,0),J=ivec2(0,1);
   vec3 a=face(p-I,I),b=face(p,I),c=face(p-J,J).xzy,d=face(p,J).xzy;vec3 Q=q.xyz-dt/DX*(b-a+d-c);vec2 w=O+(vec2(p)+.5)*DX;
   // 물이 들어오는 곳: 안뜰 양옆, 홍예문에서 바로 보이지 않는 자리
   float zn=smoothstep(7.5,9.5,abs(w.x))*smoothstep(21.,19.5,abs(w.x))*smoothstep(7.,8.5,w.y)*smoothstep(18.5,17.,w.y);float r=zn*src;Q.x+=dt*r;Q.yz+=dt*r*vec2(-sign(w.x)*2.2,-2.6);
   Q.x=max(Q.x,0.);vec2 v=Q.x>.0015?Q.yz/Q.x:vec2(0.);float s=length(v);
   float mn=.020+.010*hs(floor(w*2.2)),cf=G*mn*mn/pow(max(Q.x,.004),1.333);v/=1.+dt*cf*s;s=length(v);if(s>8.)v*=8./s;
   float pd=length(w-pl.xy);v*=1.-min(.9,dt*14.*smoothstep(.34,.12,pd));if(Q.x<.0015)v*=0.;
   vec3 L=prim(p-I),R=prim(p+I),D=prim(p-J),Up=prim(p+J);if(solid(p-I))L.yz=-v;if(solid(p+I))R.yz=-v;if(solid(p-J))D.yz=-v;if(solid(p+J))Up.yz=-v;
   float dv=(R.y-L.y+Up.z-D.z)/(2.*DX);vec2 gh=vec2(R.x-L.x,Up.x-D.x)/(2.*DX);float cr=abs((R.z-L.z-Up.y+D.y)/(2.*DX));s=length(v);
   vec2 bk=(w-v*dt-O)/DX-.5;ivec2 e=ivec2(floor(bk));vec2 f=fract(bk);float F=mix(mix(fo(e,q.a),fo(e+I,q.a),f.x),mix(fo(e+J,q.a),fo(e+I+J,q.a),f.x),f.y);
   float gen=5.*smoothstep(1.,5.,-dv)+3.2*smoothstep(.30,.9,length(gh))*smoothstep(.8,2.2,s)+7.*smoothstep(1.4,3.,s)*smoothstep(.22,.03,Q.x)*smoothstep(.12,.5,length(gh)+.05*max(0.,-dv))+1.4*smoothstep(4.,13.,cr)*smoothstep(.5,2.,s);
   F+=dt*gen*(1.-F);F*=exp(-dt*(.95-.35*smoothstep(1.5,.2,s)));o=vec4(Q.x,Q.x*v,Q.x<.0015?0.:clamp(F,0.,1.));}`, { st: { value: null }, mk: { value: M }, dt: { value: DT }, src: { value: 0 }, time: U.time, pl: { value: new T.Vector4 } });
  // 그리기용: 벽 안쪽을 이웃 값으로 채워 벽에 닿는 물이 꺼지지 않게 한다
  const pack = quad(GRID + `uniform sampler2D st,mk;out vec4 o;void main(){ivec2 p=ivec2(gl_FragCoord.xy);vec4 q=texelFetch(st,p,0);if(texelFetch(mk,p,0).r>.5){vec4 s=vec4(0.);float w=0.;for(int j=-3;j<4;j++)for(int i=-3;i<4;i++){ivec2 e=clamp(p+ivec2(i,j),ivec2(0),SZ-1);if(texelFetch(mk,e,0).r<.5){float k=1./float(i*i+j*j);s+=texelFetch(st,e,0)*k;w+=k;}}q=w>0.?s/w:vec4(0.);}
   else{vec4 s=q*4.;float w=4.;for(int k=0;k<4;k++){ivec2 e=clamp(p+(k==0?ivec2(1,0):k==1?ivec2(-1,0):k==2?ivec2(0,1):ivec2(0,-1)),ivec2(0),SZ-1);if(texelFetch(mk,e,0).r<.5){s+=texelFetch(st,e,0);w+=1.;}}q=s/w;}
   o=vec4(q.x,q.x>.002?q.yz/q.x:vec2(0.),q.a);}`, { st: { value: null }, mk: { value: M } });
  let A = rt(NX, NY, T.FloatType, T.NearestFilter), B = rt(NX, NY, T.FloatType, T.NearestFilter); const W = rt(NX, NY, T.HalfFloatType, T.LinearFilter); U.waterT.value = W.texture;

  /* ---- 물보라 ---- */
  const PNN = touch ? 96 : 176, KS = 28; const sites = []; for (let i = 0; i < KS; i++) sites.push(new T.Vector2(...site[i % site.length]));
  let P0 = rt(PNN, PNN, T.FloatType, T.NearestFilter, 2), P1 = rt(PNN, PNN, T.FloatType, T.NearestFilter, 2);
  const part = quad(GRID + `layout(location=0)out vec4 oP;layout(location=1)out vec4 oV;uniform sampler2D pT,vT,waterT,mk;uniform float dt,time,seed;uniform vec2 site[${KS}];uniform vec2 me;
  vec4 h4(vec4 p){p=fract(p*vec4(.1031,.1030,.0973,.1099));p+=dot(p,p.wzxy+33.33);return fract((p.xxyz+p.yzzw)*p.zywx);}
  vec4 wt(vec2 w){return textureLod(waterT,(w-O)/WD,0.);}bool sol(vec2 w){return textureLod(mk,(w-O)/WD,0.).r>.5;}
  void main(){ivec2 i=ivec2(gl_FragCoord.xy);vec4 P=texelFetch(pT,i,0),V=texelFetch(vT,i,0);
   if(P.w>0.){float mist=step(.72,V.w);V.y-=9.81*dt*mix(1.,.42,mist);V.xyz*=exp(-dt*mix(.25,2.4,mist));V.xz+=dt*mist*vec2(1.2,.5);vec3 n=P.xyz+V.xyz*dt;if(n.y<4.&&sol(vec2(n.x,-n.z))){V.xz*=-.25;n.xz=P.xz;}P.xyz=n;P.w-=dt;if(P.y<wt(vec2(P.x,-P.z)).x-.03)P.w=0.;oP=P;oV=V;return;}
   oP=vec4(0.,-9.,0.,0.);oV=vec4(0.);
   for(int k=0;k<5;k++){vec4 r=h4(vec4(vec2(i),seed*61.7,float(k)*17.3)),r2=h4(vec4(vec2(i.yx)+7.,seed*37.1,float(k)*5.7));vec2 p;if(r.x<.5)p=site[int(r.y*${KS}.)]+(r.zw-.5)*vec2(1.3,1.5);else p=r2.x<.5?vec2(mix(-9.6,9.6,r.y),mix(-24.,-4.,r.z)):me+(r.yz-.5)*16.;
    if(sol(p))continue;vec4 s=wt(p);float sp=length(s.yz);if(s.x<.015||sp<.9)continue;vec2 d=s.yz/sp;float hit=sol(p+d*.18)||sol(p+d*.32)?1.:0.;float I=hit*smoothstep(1.,3.4,sp)*min(1.,s.x*5.)+.85*smoothstep(.40,.85,s.w)*smoothstep(1.9,4.2,sp)*smoothstep(.02,.12,s.x);if(r2.y>I)continue;
    float ki=r2.z;float up=hit>.5?sp*(.35+.85*r2.w*r2.w):sp*(.10+.60*r2.w*r2.w*r2.w);vec2 a=(vec2(r.w,fract(r.w*31.7))-.5);vec2 h=hit>.5?-d*sp*.10+vec2(-d.y,d.x)*sp*a.x*1.1+a*.5:s.yz*(.75+.45*r.w)+a*1.1;
    oP=vec4(p.x,s.x+.02,-p.y,mix(.5,1.25,r.w));oV=vec4(h.x,min(up,4.6),-h.y,ki);return;}}`, { pT: { value: null }, vT: { value: null }, waterT: U.waterT, mk: { value: M }, dt: { value: 0 }, time: U.time, seed: { value: 0 }, site: { value: sites }, me: { value: new T.Vector2 } });
  const pg = new T.BufferGeometry; pg.setAttribute('position', new T.BufferAttribute(new Float32Array(PNN * PNN * 3), 3));
  const spray = new T.Points(pg, new T.ShaderMaterial({ glslVersion: T.GLSL3, transparent: true, depthWrite: false, uniforms: Object.assign({}, U, { pT: { value: null }, vT: { value: null }, tile: { value: TI } }), vertexShader: COMMON + LIT + `uniform sampler2D pT,vT;uniform float ph;out vec4 c;out vec4 q;
   void main(){ivec2 i=ivec2(gl_VertexID%${PNN},gl_VertexID/${PNN});vec4 P=texelFetch(pT,i,0),V=texelFetch(vT,i,0);if(P.w<=0.){gl_Position=vec4(2.,2.,2.,1.);gl_PointSize=0.;return;}float mist=step(.72,V.w),age=1.-min(1.,P.w/1.1);vec4 v=viewMatrix*vec4(P.xyz,1.);float d=max(-v.z,.05),s=mist>.5?mix(.22,.80,age):mix(.08,.24,fract(V.w*13.));gl_PointSize=min(s*ph/d,mist>.5?420.:110.);
   bool in_=abs(P.x)<13.&&abs(P.z)<5.1;vec3 E=lit(P.xyz)*(in_?.8:1.);c=vec4(E*mix(.40,.27,mist),mix(.70,.065,mist)*smoothstep(0.,.25,P.w)*smoothstep(.5,2.2,d));q=vec4(fract(V.w*vec2(57.1,91.7)),age,mist);gl_Position=projectionMatrix*v;}`,
   fragmentShader: `precision highp float;uniform sampler2D tile;in vec4 c;in vec4 q;out vec4 o;void main(){vec2 p=gl_PointCoord-.5;float r=length(p)*2.;if(r>1.)discard;float t=q.x*6.283,a;vec2 k=mat2(cos(t),sin(t),-sin(t),cos(t))*p;if(q.w>.5){float m=textureLod(tile,k*.42+q.xy,1.5).a;a=smoothstep(1.,.05,r)*smoothstep(.12,.75,m)*1.3;}else{a=0.;for(int j=0;j<9;j++){vec3 h=fract(sin(float(j)*vec3(12.99,78.23,37.72)+q.x*91.+q.y*47.)*43758.5);vec2 e=k-(h.xy-.5)*(.30+.62*q.z);float z=mix(.022,.085,h.z*h.z)*(1.-.35*q.z);e.y*=.72;a+=smoothstep(z,z*.35,length(e));}a=min(a,1.);}if(a<.01)discard;o=vec4(c.rgb,c.a*a);}` }));
  spray.frustumCulled = false; spray.renderOrder = 6; spray.userData.fall = true;

  /* ---- 물 표면 ---- */
  const gx = NX, gy = NY, g = new T.BufferGeometry, pos = new Float32Array(gx * gy * 2), idx = new Uint32Array((gx - 1) * (gy - 1) * 6); for (let j = 0, e = 0; j < gy; j++) for (let i = 0; i < gx; i++) { pos[e++] = X0 + (i + .5) * DX; pos[e++] = Y0 + (j + .5) * DX } for (let j = 0, e = 0; j < gy - 1; j++) for (let i = 0; i < gx - 1; i++) { const a = j * gx + i; idx[e++] = a; idx[e++] = a + 1; idx[e++] = a + gx; idx[e++] = a + 1; idx[e++] = a + gx + 1; idx[e++] = a + gx }
  g.setAttribute('xy', new T.BufferAttribute(pos, 2)); g.setIndex(new T.BufferAttribute(idx, 1));
  const FLOW = GRID + `uniform sampler2D tile;
  // 물살을 따라 무늬를 흘린다: 두 장을 번갈아 섞어 늘어짐을 감춘다
  vec4 flow(vec2 p,vec2 v,float sc,float T,float lod){float a=time/T,k0=floor(a),f0=a-k0,b=a+.5,k1=floor(b),f1=b-k1,w=abs(2.*f0-1.);vec2 u0=(p-v*(f0-.5)*T)/sc+k0*vec2(.37,.71),u1=(p-v*(f1-.5)*T)/sc+k1*vec2(.53,.29)+.5;vec4 q0=lod<0.?texture(tile,u0):textureLod(tile,u0,lod),q1=lod<0.?texture(tile,u1):textureLod(tile,u1,lod);return mix(q0,q1,w);}`;
  const water = new T.Mesh(g, new T.RawShaderMaterial({ glslVersion: T.GLSL3, transparent: true, depthWrite: true, side: T.DoubleSide, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, uniforms: Object.assign({}, U, PN, { tile: { value: TI } }),
   vertexShader: 'precision highp float;precision highp int;' + COMMON + FLOW + `in vec2 xy;uniform mat4 projectionMatrix,viewMatrix;out vec3 w;out vec2 p;
   void main(){p=xy;vec4 s=textureLod(waterT,(xy-O)/WD,0.);float sp=length(s.yz),k=smoothstep(.8,3.8,sp)*(.35+.65*s.w);float a=flow(xy,s.yz,2.3,.8,3.).a-.5,b=flow(xy+3.,s.yz,.95,.55,2.5).a-.5;float y=s.x+(a*1.7+b*1.0)*min(s.x*1.1,.40)*k;w=vec3(xy.x,s.x<.004?-.05:y,-xy.y);gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}`,
   fragmentShader: 'precision highp float;precision highp int;' + COMMON + PANO + FLOW + RINGS + `uniform mat4 projectionMatrix,viewMatrix;in vec3 w;in vec2 p;out vec4 o;
   vec3 ground(vec3 q){vec3 s=vec3(0.);float ws=0.;for(int i=0;i<K;i++){if(pn[i].w<=0.)continue;vec3 v=q-pn[i].xyz;float d=length(v);vec2 u=dirUV(v/d);float z=dec(dep1(i,ivec2(floor(vec2(u.x,1.-u.y)*dres))));float k=pn[i].w*(abs(log(z/d))<.22?1.:.002);float e=.9/d/6.28;s+=min(colr(i,u,vec2(e,0.),vec2(0.,e*2.)).rgb,vec3(.6))*k;ws+=k;}return s/max(ws,1e-9);}
   void main(){vec2 uv=(p-O)/WD;vec4 s=texture(waterT,uv);float h=s.x;if(h<.005)discard;vec2 v=s.yz;float sp=length(v),ed=distance(eye,w);
    vec2 t=1./vec2(SZ);vec2 gr=vec2(texture(waterT,uv+vec2(t.x,0.)).x-texture(waterT,uv-vec2(t.x,0.)).x,texture(waterT,uv+vec2(0.,t.y)).x-texture(waterT,uv-vec2(0.,t.y)).x)/(2.*DX);
    float en=smoothstep(.15,3.2,sp);vec4 a=flow(p,v,2.3,.8,-1.),b=flow(p*mat2(.8,.6,-.6,.8),v*mat2(.8,.6,-.6,.8),.85,.55,-1.),c=flow(p+1.7,v,.31,.4,-1.);
    vec2 dn=((a.rg-.5)*1.1+(b.rg-.5)*.9*mat2(.8,-.6,.6,.8)+(c.rg-.5)*.45)*mix(.10,1.15,en)*smoothstep(.0,.05,h);dn+=vec2(1.,-1.)*rings(w.xz)*smoothstep(10.,3.,ed)*.45*(1.-.7*en);
    vec2 sl=clamp(gr,-1.4,1.4)+dn;vec3 n=normalize(vec3(-sl.x,1.,sl.y)),V=normalize(eye-w);if(dot(n,V)<.03)n=normalize(n+V*(.03-dot(n,V)));
    float F=.02+.98*pow(1.-clamp(dot(n,V),0.,1.),5.);F*=mix(.92,.62,en);
    vec3 L=ground(vec3(w.x,.0,w.z));                          // 이미 계산해 둔 바닥의 밝기로 그 자리의 빛을 안다
    float sa=0.,sb=0.;for(int i=0;i<16;i++){vec3 q=lampA[i]-w;float d2=dot(q,q)+.4;float k=1./d2;sb+=k;sa+=k*max(0.,dot(n,q/sqrt(d2))*.8+.2);}float sh=mix(.55+.45*n.y,sa/max(sb,1e-4)*1.7,.72);
    vec3 mud=(L*vec3(1.22,.98,.70)+vec3(.0030,.0034,.0036))*(.35+.75*sh);
    vec3 R=vec3(0.);float ro=mix(.03,.11,en);for(int i=0;i<4;i++){float q=float(i)*1.571+.6;vec3 r=reflect(-V,normalize(n+vec3(cos(q),0.,sin(q))*ro*.6));r.y=abs(r.y)+.01;vec3 z=w+r*4.5;vec4 k=projectionMatrix*viewMatrix*vec4(z.x,2.*hp-z.y,z.z,1.);R+=min(textureLod(refl,clamp(k.xy/k.w*.5+.5,.002,.998),mix(1.,2.6,en)).rgb,vec3(6.));}R*=.25;
    float tr=exp(-h*mix(11.,26.,en)/max(V.y,.22));
    // 거품: 짙은 곳은 덩어리, 옅은 곳은 그물 무늬만 남는다
    float pt=a.b*.45+b.b*.38+c.b*.30,f=clamp(s.w*1.12-.06,0.,1.);float fm=smoothstep(.98-f*.72,1.16-f*.52,pt+.22*(a.a-.5)+.16*(c.a-.5))*smoothstep(.0,.35,f+.1);fm*=smoothstep(.004,.02,h);
    vec3 fc=min(L*vec3(3.7,3.5,3.2)+.010,vec3(.62,.60,.56))*(.25+.95*sh)*(.50+.85*c.a+.5*(b.a-.5));
    vec3 C=mud*(1.-tr)*(1.-F)+R*F;float al=1.-tr*(1.-F);C=mix(C,fc,fm*.88);al=mix(al,1.,fm*.88);
    C=haze(C/max(al,.02),w)*al;float ed2=smoothstep(.005,.014,h);o=vec4(C,al)*ed2;}` }));
  water.frustumCulled = false; water.renderOrder = 3; water.userData.fall = true;

  /* ---- 발밑의 깊이와 물살을 읽어 걷기에 쓴다 (기다리지 않고 한두 장면 늦게) ---- */
  const PB = rt(2, 1, T.FloatType, T.NearestFilter), probe = quad(GRID + `uniform sampler2D waterT;uniform vec4 at;in vec2 u;out vec4 o;void main(){vec2 p=gl_FragCoord.x<1.?at.xy:at.zw;o=vec4(0.);for(int j=-1;j<2;j++)for(int i=-1;i<2;i++)o+=textureLod(waterT,(p+vec2(i,j)*(gl_FragCoord.x<1.?.25:1.2)-O)/WD,0.)/9.;
   // 첫 칸의 a에는 거품 대신 둘레 1.2m 안의 가장 높은 물 높이를 담는다 (깊으면 몸이 떠오른다)
   if(gl_FragCoord.x<1.){float t=0.;for(int j=-3;j<4;j++)for(int i=-3;i<4;i++)t=max(t,textureLod(waterT,(p+vec2(i,j)*.4-O)/WD,0.).x);o.a=t;}}`, { waterT: U.waterT, at: { value: new T.Vector4 } });
  const pbo = gl.createBuffer(); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, pbo); gl.bufferData(gl.PIXEL_PACK_BUFFER, 32, gl.STREAM_READ); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); let sync = null; const got = new Float32Array(8);
  const me = { h: 0, u: 0, v: 0, top: 0, t: 0, ahead: 0, src: 0 };
  function read() { if (sync) { const r = gl.clientWaitSync(sync, 0, 0); if (r === gl.TIMEOUT_EXPIRED) return; gl.deleteSync(sync); sync = null; gl.bindBuffer(gl.PIXEL_PACK_BUFFER, pbo); gl.getBufferSubData(gl.PIXEL_PACK_BUFFER, 0, got); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null);[me.h, me.u, me.v, me.top, me.ahead] = got }
    probe.uniforms.at.value.set(S.x, S.y, S.x + Math.sin(S.yaw) * 5, S.y + Math.cos(S.yaw) * 5); pass(probe, PB); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, pbo); gl.readPixels(0, 0, 2, 1, gl.RGBA, gl.FLOAT, 0); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); sync = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); gl.flush() }

  // 시간표(초): 졸졸 흘러나오다 5초에 터지고, 잦아든 뒤 빠져나간다
  const CUE = [[0, .004], [3, .012], [5, .03], [5.6, .75], [10, .70], [13, .30], [24, .16], [40, .05], [55, 0]];
  const cue = t => { for (let i = 1; i < CUE.length; i++)if (t < CUE[i][0]) { const [a, p] = CUE[i - 1], [b, q] = CUE[i]; return p + (q - p) * (t - a) / (b - a) } return 0 };
  let acc = 0, hp = 0;
  function reset() { me.t = 0; hp = me.top = me.h = 0; U.hp.value = 0; for (const r of [A, B, W, P0, P1]) { ren.setRenderTarget(r); ren.setClearColor(0, 0); ren.clear() } ren.setRenderTarget(null) }
  function step(dt) {
    const at = ren.autoClear; ren.autoClear = false; me.t += dt; acc = Math.min(acc + dt, DT * 9); const u = sim.uniforms; me.src = u.src.value = cue(me.t); u.pl.value.set(S.x, S.y, 0, 0);
    while (acc >= DT) { acc -= DT; u.st.value = A.texture; pass(sim, B);[A, B] = [B, A] }
    pack.uniforms.st.value = A.texture; pass(pack, W);
    const q = part.uniforms; q.pT.value = P0.texture[0]; q.vT.value = P0.texture[1]; q.dt.value = dt; q.seed.value = Math.random(); q.me.value.set(S.x, S.y); pass(part, P1);[P0, P1] = [P1, P0]; spray.material.uniforms.pT.value = P0.texture[0]; spray.material.uniforms.vT.value = P0.texture[1];
    read(); hp += (Math.max(0, me.ahead * .7 + me.h * .3) - hp) * (1 - Math.exp(-dt * 3)); U.hp.value = hp; ren.autoClear = at
  }
  reset();
  return { step, reset, me, water, spray, get A() { return A }, NX, NY, X0, Y0, DX, DT, sim };
}
