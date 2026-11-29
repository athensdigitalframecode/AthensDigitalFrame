/* Hero headline glass warp (port of React Bits WarpText, raw WebGL, no library). The real <h1> stays in the DOM for
   layout, selection and screen readers; its words are painted from their computed styles into a texture and drawn
   through a moving glass lens. Off under reduced motion or without WebGL: the CSS headline stays. */
(function () {
  var h1 = document.querySelector('.hero .h1');
  if (!h1 || !window.matchMedia || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var cv = document.createElement('canvas'), gl = null;
  try { gl = cv.getContext('webgl', { alpha: true, antialias: true, premultipliedAlpha: true }); } catch (e) {}
  if (!gl) return;

  var P = { warpStrength: 0.08, warpScale: 1.7, speed: 0.55, influence: 0.42, strength: 0.38, refraction: 0.018,
    chromatic: 0.35, idleDrift: 0.2, ripple: 1, fadeMs: 1200, rippleLife: 1.6 };

  var VS = 'attribute vec2 aP;varying vec2 vUv;void main(){vUv=aP*.5+.5;gl_Position=vec4(aP,0.,1.);}';
  var FS = 'precision highp float;uniform sampler2D uTex;uniform vec2 uRes,uPtr;uniform float uAct,uTime,uWS,uWSc,uSpd,uInf,uStr,uRef,uChr,uRip,uIntro,uReveal;' +
    'uniform vec4 uClk[4];varying vec2 vUv;' +
    'float hash(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}' +
    'float noise(vec2 p){vec2 i=floor(p),f=fract(p),u=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),u.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),u.x),u.y);}' +
    'float fbm(vec2 p){float v=0.,a=.5;for(int i=0;i<4;i++){v+=a*noise(p);p*=2.02;a*=.5;}return v;}' +
    'vec4 tx(vec2 uv){if(uv.x<0.||uv.x>1.||uv.y<0.||uv.y>1.)return vec4(0.);return texture2D(uTex,uv);}' +
    'void main(){vec2 uv=vUv;float asp=uRes.x/max(uRes.y,1.),time=uTime*uSpd,sc=max(uWSc,.001);' +
    'vec2 dr=vec2(time*.055,-time*.045);float n1=fbm(uv*sc*3.1+dr),n2=fbm((uv+19.17)*sc*3.4-dr.yx);' +
    'vec2 amb=(vec2(n1,n2)-.5)*(uWS*.045+uIntro*.18);' +
    'vec2 pd=uv-uPtr,ad=vec2(pd.x*asp,pd.y);float d=length(ad),r=max(uInf,.001),t=clamp(d/r,0.,1.);' +
    'float lens=smoothstep(r,0.,d)*uAct,bulge=t*(1.-t)*(1.-t)*6.75*uAct;vec2 dir=d>1e-4?vec2(ad.x/asp,ad.y)/d:vec2(0.);' +
    'float ring=(sin(d*28.-time*4.2)*.5)*uRip;vec2 pw=dir*ring*bulge*uStr*.016-dir*bulge*uStr*.045;' +
    'vec2 sh=vec2(0.);float sl=0.;for(int i=0;i<4;i++){vec4 c=uClk[i];if(c.w<=0.)continue;vec2 cd=uv-c.xy,ca=vec2(cd.x*asp,cd.y);' +
    'float cl=length(ca),age=c.z,o=(cl-age*.9)/(.06+age*.06),e=exp(-o*o)*(1.-smoothstep(0.,1.6,age))*smoothstep(0.,.08,age)*c.w;' +
    'vec2 cdir=cl>1e-4?vec2(ca.x/asp,ca.y)/cl:vec2(0.);sh-=cdir*o*e*.09;sl+=e;}' +
    'vec2 bend=pw+sh,rest=uv+amb,sd=amb+bend;float sln=length(sd);sd=sln>1e-5?sd/sln:vec2(.7071);' +
    'vec2 split=sd*uRef*.16*(.35+lens*1.65+uIntro*3.);float disp=uChr*.5;' +
    'vec3 ink=vec3(0.),cov=vec3(0.),w=vec3(0.);for(int i=0;i<7;i++){float k=1.-float(i)/3.;vec4 tp=tx(rest+bend*(1.+disp*k)+split*k);' +
    'vec3 b=vec3(max(k,0.),1.-abs(k),max(-k,0.));ink+=tp.rgb*b;cov+=tp.a*b;w+=b;}' +
    'ink/=w;cov/=w;float a=max(max(cov.r,cov.g),cov.b);vec3 col=min(ink+(lens+sl*.5)*cov.g*.055,vec3(a));gl_FragColor=vec4(col,a)*uReveal;}';

  function sh(type, src) { var s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s; }
  var pr = gl.createProgram();
  gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr);
  if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return;
  gl.useProgram(pr);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  var aP = gl.getAttribLocation(pr, 'aP'); gl.enableVertexAttribArray(aP); gl.vertexAttribPointer(aP, 2, gl.FLOAT, false, 0, 0);
  var U = {};
  ['uRes', 'uPtr', 'uAct', 'uTime', 'uWS', 'uWSc', 'uSpd', 'uInf', 'uStr', 'uRef', 'uChr', 'uRip', 'uIntro', 'uReveal', 'uClk'].forEach(function (n) {
    U[n] = gl.getUniformLocation(pr, n === 'uClk' ? 'uClk[0]' : n);
  });
  gl.uniform1f(U.uWSc, P.warpScale); gl.uniform1f(U.uSpd, P.speed);
  gl.uniform1f(U.uInf, P.influence); gl.uniform1f(U.uStr, P.strength); 
  gl.uniform1f(U.uChr, P.chromatic); gl.uniform1f(U.uRip, P.ripple);
  var tex = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D, tex);
  [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER].forEach(function (k) { gl.texParameteri(gl.TEXTURE_2D, k, gl.LINEAR); });
  [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T].forEach(function (k) { gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE); });
  gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
  gl.clearColor(0, 0, 0, 0);

  cv.className = 'wt-gl'; cv.setAttribute('aria-hidden', 'true');
  var paint = document.createElement('canvas'), ctx = paint.getContext('2d');
  var ready = false, lost = false, raf = 0, onScreen = true, last = 0, gain = 0, t0 = performance.now();
  var ptr = { x: .5, y: .5, tx: .5, ty: .5, act: 0, on: false };
  var clicks = new Float32Array(16), slot = 0;

  /* paint each word where the browser laid it out, with its own font and colour (italic gold word included) */
  function raster() {
    var box = cv.getBoundingClientRect(), dpr = Math.min(devicePixelRatio || 1, 2);
    if (box.width <= 0 || box.height <= 0) return;
    cv.width = paint.width = Math.round(box.width * dpr); cv.height = paint.height = Math.round(box.height * dpr);
    gl.viewport(0, 0, cv.width, cv.height); gl.uniform2f(U.uRes, cv.width, cv.height);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, box.width, box.height); ctx.textBaseline = 'alphabetic';
    h1.querySelectorAll('.hw').forEach(function (el, i) {
      var r = el.getBoundingClientRect(), cs = getComputedStyle(el);
      ctx.font = cs.fontStyle + ' ' + cs.fontWeight + ' ' + cs.fontSize + ' ' + cs.fontFamily;
      if ('letterSpacing' in ctx) ctx.letterSpacing = cs.letterSpacing;
      var m = ctx.measureText(el.textContent), asc = m.fontBoundingBoxAscent, des = m.fontBoundingBoxDescent;
      var x = r.left - box.left, y = r.top - box.top + (r.height - asc - des) / 2 + asc, fs = parseFloat(cs.fontSize);
      ctx.fillStyle = cs.color; ctx.fillText(el.textContent, x, y);
      if (i === 1) { // the CSS hairline under the italic word, at its settled state
        ctx.globalAlpha = .3; ctx.fillStyle = getComputedStyle(h1).getPropertyValue('--gold') || '#C9A96E';
        ctx.fillRect(x + fs * .06, r.bottom - box.top - fs * .04 - 1, r.width - fs * .16, 1); ctx.globalAlpha = 1;
      }
    });
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, paint);
    ready = true;
  }

  /* before the canvas is attached its box is 0x0 and the maths gives NaN, which blanks the layer for good */
  function uvOf(e) { var b = cv.getBoundingClientRect(); return [(e.clientX - b.left) / b.width, 1 - (e.clientY - b.top) / b.height]; }
  h1.addEventListener('pointermove', function (e) { if (!ready || e.pointerType === 'touch') return; var p = uvOf(e); ptr.tx = p[0]; ptr.ty = p[1]; ptr.on = true; });
  h1.addEventListener('pointerleave', function () { ptr.on = false; });
  h1.addEventListener('pointerdown', function (e) { if (!ready) return; var p = uvOf(e), o = slot * 4; slot = (slot + 1) % 4; clicks[o] = p[0]; clicks[o + 1] = p[1]; clicks[o + 2] = 0; clicks[o + 3] = 1; });

  function loop(now) {
    raf = 0; if (lost) return;
    var dt = last ? Math.min(now - last, 50) : 16, el = (now - t0) / 1000; last = now;
    if (gain < 1) gain = Math.min(1, gain + dt / P.fadeMs);
    var g = gain * gain * (3 - 2 * gain); // the warp eases in from the still CSS text, so the swap is invisible
    var ix = .5 + Math.sin(el * .33) * (.08 + P.idleDrift * .2), iy = .5 + Math.cos(el * .27) * (.06 + P.idleDrift * .2);
    var f = 1 - Math.exp(-dt / (ptr.on ? 130 : 470));
    ptr.x += ((ptr.on ? ptr.tx : ix) - ptr.x) * f; ptr.y += ((ptr.on ? ptr.ty : iy) - ptr.y) * f;
    ptr.act += ((ptr.on ? 1 : P.idleDrift) - ptr.act) * (1 - Math.exp(-dt / 270));
    for (var i = 0; i < 16; i += 4) if (clicks[i + 3] > 0 && (clicks[i + 2] += dt / 1000) > P.rippleLife) clicks[i + 3] = 0;
    gl.uniform1f(U.uWS, P.warpStrength * g); gl.uniform1f(U.uRef, P.refraction * g);
    gl.uniform2f(U.uPtr, ptr.x, ptr.y); gl.uniform1f(U.uAct, ptr.act * g); gl.uniform1f(U.uTime, el);
    gl.uniform1f(U.uIntro, 0); gl.uniform1f(U.uReveal, ready ? 1 : 0); gl.uniform4fv(U.uClk, clicks);
    gl.clear(gl.COLOR_BUFFER_BIT); gl.drawArrays(gl.TRIANGLES, 0, 3);
    run();
  }
  function run() { if (!raf && !lost && onScreen && !document.hidden) raf = requestAnimationFrame(loop); }
  function stop() { if (raf) cancelAnimationFrame(raf); raf = 0; }

  cv.addEventListener('webglcontextlost', function (e) { e.preventDefault(); lost = true; stop(); h1.classList.remove('wt-on'); cv.remove(); });
  document.addEventListener('visibilitychange', function () { document.hidden ? stop() : run(); });

  /* starts only once the CSS headline entrance (word rise + underline) has finished */
  (document.fonts ? document.fonts.ready : Promise.resolve()).then(function () {
    return Promise.all(h1.getAnimations({ subtree: true }).map(function (a) { return a.finished; }));
  }).then(function () {
    if (lost) return;
    h1.appendChild(cv); h1.classList.add('wt-on'); // .wt-on hides the DOM ink; the words already sit at rest to be measured
    raster();
    new ResizeObserver(raster).observe(h1);
    new IntersectionObserver(function (en) { onScreen = en[0].isIntersecting; onScreen ? run() : stop(); }).observe(h1);
    run();
  });
})();
