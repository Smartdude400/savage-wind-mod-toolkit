//! 3D models: loading what the engine sends, and drawing them with OpenGL inside the window or into a small picture.
use base64::Engine; use eframe::glow::{self, HasContext}; use egui::{ColorImage, Color32}; use serde_json::Value; use std::{collections::HashMap, sync::{Arc, Mutex}};

type M4 = [f32; 16];
fn mul(a: &M4, b: &M4) -> M4 { let mut o = [0.; 16]; for c in 0..4 { for r in 0..4 { for k in 0..4 { o[c * 4 + r] += a[k * 4 + r] * b[c * 4 + k]; } } } o }
fn persp(f: f32, a: f32, n: f32, z: f32) -> M4 { let t = 1. / (f / 2.).tan(); [t / a, 0., 0., 0., 0., t, 0., 0., 0., 0., (z + n) / (n - z), -1., 0., 0., 2. * z * n / (n - z), 0.] }
/// size, turn in degrees (x, y, z) and move in metres
pub fn place(s: f32, t: [f32; 3], m: [f32; 3]) -> M4 {
    let [a, b, c] = t.map(f32::to_radians); let (sx, cx, sy, cy, sz, cz) = (a.sin(), a.cos(), b.sin(), b.cos(), c.sin(), c.cos());
    [cz * cy * s, sz * cy * s, -sy * s, 0., (cz * sy * sx - sz * cx) * s, (sz * sy * sx + cz * cx) * s, cy * sx * s, 0., (cz * sy * cx + sz * sx) * s, (sz * sy * cx - cz * sx) * s, cy * cx * s, 0., m[0], m[1], m[2], 1.]
}
fn bytes(v: &Value) -> Vec<u8> { base64::engine::general_purpose::STANDARD.decode(v.as_str().unwrap_or("")).unwrap_or_default() }
fn floats(b: &[u8]) -> Vec<f32> { b.chunks_exact(4).map(|c| f32::from_le_bytes([c[0], c[1], c[2], c[3]])).collect() }
fn raw<T>(v: &[T]) -> &[u8] { unsafe { std::slice::from_raw_parts(v.as_ptr().cast(), std::mem::size_of_val(v)) } }

pub struct Part { v: Vec<f32>, i: Vec<u32>, pub tex: [Option<String>; 4] }
pub struct Model { pub parts: Vec<Part>, pub names: Vec<String>, pub lo: [f32; 3], pub hi: [f32; 3], pub tris: usize, pub bones: u64, pub texfile: String, pub pictures: Vec<String> }
impl Model {
    pub fn read(q: &Value) -> Self {
        let three = |k: &str| { let a = &q[k]; [0, 1, 2].map(|i| a[i].as_f64().unwrap_or(0.) as f32) }; let mut tris = 0; let mut names = vec![];
        let parts = q["shapes"].as_array().into_iter().flatten().map(|s| {
            let (p, n, t) = (floats(&bytes(&s["p"])), floats(&bytes(&s["n"])), floats(&bytes(&s["uv"]))); let c = p.len() / 3; let mut v = Vec::with_capacity(c * 8);
            for k in 0..c { v.extend_from_slice(&p[k * 3..k * 3 + 3]); v.extend_from_slice(n.get(k * 3..k * 3 + 3).unwrap_or(&[0., 1., 0.])); v.extend_from_slice(t.get(k * 2..k * 2 + 2).unwrap_or(&[0., 0.])); }
            let i: Vec<u32> = bytes(&s["i"]).chunks_exact(4).map(|c| u32::from_le_bytes([c[0], c[1], c[2], c[3]])).filter(|x| (*x as usize) < c).collect(); tris += i.len() / 3; names.push(s["name"].as_str().unwrap_or("").rsplit("__").next().unwrap_or("").to_string());
            Part { v, i, tex: ["alb", "nrm", "emm", "spm"].map(|k| s["tex"][k].as_str().map(Into::into)) }
        }).collect();
        Self { parts, names, lo: three("lo"), hi: three("hi"), tris, bones: q["bones"].as_u64().unwrap_or(0), texfile: q["texfile"].as_str().unwrap_or("").into(), pictures: q["pictures"].as_array().into_iter().flatten().filter_map(|x| x.as_str().map(Into::into)).collect() }
    }
    pub fn size(&self) -> [f32; 3] { [0, 1, 2].map(|i| self.hi[i] - self.lo[i]) }
    fn big(&self) -> f32 { self.size().into_iter().fold(0.05, f32::max) }
}

/// Where the camera stands.
#[derive(Clone, Copy)]
pub struct Eye { pub yaw: f32, pub pitch: f32, pub dist: f32, pub at: [f32; 3] }
impl Eye {
    pub fn home(m: &Model) -> Self {
        let d = m.size(); let long = d[1] < d[2] * 0.3 && d[0] < d[2] * 0.6;
        Self { yaw: if long { if d[0] < d[2] * 0.12 { 1.9 } else { 2.65 } } else { 0.5 }, pitch: if d[1] < d[0].max(d[2]) * 0.3 { 1.0 } else { 0.22 }, dist: m.big() * 2., at: [0, 1, 2].map(|i| (m.lo[i] + m.hi[i]) / 2.) }
    }
    pub fn turn(&mut self, d: egui::Vec2) { self.yaw -= d.x * 0.008; self.pitch = (self.pitch + d.y * 0.008).clamp(-1.5, 1.5); }
    pub fn slide(&mut self, d: egui::Vec2, high: f32) { let k = self.dist * 0.62 / high.max(1.); self.at[0] -= self.yaw.cos() * d.x * k; self.at[2] += self.yaw.sin() * d.x * k; self.at[1] += d.y * k; }
    pub fn zoom(&mut self, by: f32, m: &Model) { let b = m.big(); self.dist = (self.dist * by).clamp(b * 0.25, b * 9.); }
}
#[derive(Clone, Copy)]
pub struct Show { pub tex: bool, pub wire: bool, pub man: bool, pub grid: bool, pub world: M4 }
impl Default for Show { fn default() -> Self { Self { tex: true, wire: false, man: false, grid: true, world: place(1., [0.; 3], [0.; 3]) } } }

struct Gpu { prog: glow::Program, line: glow::Program, parts: Vec<(glow::VertexArray, i32, glow::VertexArray, i32)>, lines: Vec<(glow::VertexArray, i32)>, tex: HashMap<String, glow::Texture> }
pub struct Scene { pub model: Arc<Model>, gpu: Option<Gpu>, fresh: Vec<(String, ColorImage)> }
pub type Shared = Arc<Mutex<Scene>>;

const VERT: &str = "layout(location=0) in vec3 p;layout(location=1) in vec3 n;layout(location=2) in vec2 t;uniform mat4 m,w;out vec3 N,W;out vec2 T;void main(){vec4 q=w*vec4(p,1.);W=q.xyz;gl_Position=m*q;N=mat3(w)*n;T=t;}";
const FRAG: &str = "in vec3 N,W;in vec2 T;out vec4 o;uniform sampler2D a,b,e,s;uniform vec4 has;uniform vec3 eye;
void main(){vec4 c=has.x>.5?texture(a,T):vec4(.64,.66,.68,1.);if(c.a<.5)discard;vec3 V=normalize(eye-W),n=normalize(N);if(dot(n,V)<0.)n=-n;
if(has.y>.5){vec3 dp=dFdx(W),dq=dFdy(W);vec2 du=dFdx(T),dv=dFdy(T);vec3 r=cross(dq,n),u=cross(n,dp),X=r*du.x+u*dv.x,Y=r*du.y+u*dv.y;float k=inversesqrt(max(max(dot(X,X),dot(Y,Y)),1e-20));vec2 h=texture(b,T).xy*2.-1.;n=normalize(n*sqrt(max(1.-dot(h,h),.05))+(X*h.x-Y*h.y)*k);}
vec3 L=normalize(vec3(.45,.8,.5));float d=smoothstep(-.05,.28,dot(n,L));vec3 col=c.rgb*(mix(vec3(.60,.67,.78),vec3(1.48,1.42,1.30),d)+.12*n.y);float sp=has.w>.5?texture(s,T).r:.12;col+=sp*.35*smoothstep(.86,.95,dot(n,normalize(L+V)));col+=.14*pow(1.-max(dot(n,V),0.),3.);
if(has.z>.5)col+=texture(e,T).r*vec3(.1,.65,1.);o=vec4(col,1.);}";
const LVERT: &str = "layout(location=0) in vec3 p;uniform mat4 m;void main(){gl_Position=m*vec4(p,1.);}";
const LFRAG: &str = "uniform vec4 c;out vec4 o;void main(){o=vec4(c.rgb*c.a,c.a);}";

unsafe fn program(g: &glow::Context, v: &str, f: &str) -> Result<glow::Program, String> { unsafe {
    let p = g.create_program()?; let mut made = vec![];
    for (kind, src) in [(glow::VERTEX_SHADER, v), (glow::FRAGMENT_SHADER, f)] { let s = g.create_shader(kind)?; g.shader_source(s, &format!("#version 330 core\n{src}")); g.compile_shader(s); if !g.get_shader_compile_status(s) { return Err(g.get_shader_info_log(s)) } g.attach_shader(p, s); made.push(s); }
    g.link_program(p); if !g.get_program_link_status(p) { return Err(g.get_program_info_log(p)) } for s in made { g.detach_shader(p, s); g.delete_shader(s); } Ok(p)
} }
unsafe fn mesh(g: &glow::Context, v: &[f32], i: Option<&[u32]>, full: bool) -> Result<glow::VertexArray, String> { unsafe {
    let a = g.create_vertex_array()?; g.bind_vertex_array(Some(a)); let b = g.create_buffer()?; g.bind_buffer(glow::ARRAY_BUFFER, Some(b)); g.buffer_data_u8_slice(glow::ARRAY_BUFFER, raw(v), glow::STATIC_DRAW); let st = if full { 32 } else { 12 };
    g.enable_vertex_attrib_array(0); g.vertex_attrib_pointer_f32(0, 3, glow::FLOAT, false, st, 0); if full { g.enable_vertex_attrib_array(1); g.vertex_attrib_pointer_f32(1, 3, glow::FLOAT, false, st, 12); g.enable_vertex_attrib_array(2); g.vertex_attrib_pointer_f32(2, 2, glow::FLOAT, false, st, 24); }
    if let Some(i) = i { let e = g.create_buffer()?; g.bind_buffer(glow::ELEMENT_ARRAY_BUFFER, Some(e)); g.buffer_data_u8_slice(glow::ELEMENT_ARRAY_BUFFER, raw(i), glow::STATIC_DRAW); } g.bind_vertex_array(None); Ok(a)
} }

impl Scene {
    pub fn new(model: Arc<Model>) -> Shared { Arc::new(Mutex::new(Self { model, gpu: None, fresh: vec![] })) }
    /// Every picture the model needs, once.
    pub fn wanted(&self) -> Vec<String> { let mut v: Vec<String> = self.model.parts.iter().flat_map(|p| p.tex.iter().flatten().cloned()).collect(); v.sort(); v.dedup(); v }
    pub fn picture(&mut self, name: &str, im: ColorImage) { self.fresh.push((name.into(), im)); }

    unsafe fn ready(&mut self, g: &glow::Context) -> Result<(), String> { unsafe {
        if self.gpu.is_none() {
            let m = &self.model; let mut parts = vec![]; for p in &m.parts { let mut l = Vec::with_capacity(p.i.len() * 2); for t in p.i.chunks_exact(3) { l.extend_from_slice(&[t[0], t[1], t[1], t[2], t[2], t[0]]); } parts.push((mesh(g, &p.v, Some(&p.i), true)?, p.i.len() as i32, mesh(g, &p.v, Some(&l), true)?, l.len() as i32)); }
            let big = m.big(); let st = if big > 6. { 1. } else if big > 1.5 { 0.5 } else { 0.1 }; let e = (big / st).ceil() * st; let mut grid = vec![]; let mut x = -e; while x <= e + 1e-4 { grid.extend_from_slice(&[x, 0., -e, x, 0., e, -e, 0., x, e, 0., x]); x += st; }
            let (w, h) = (0.28, 1.7); let mut man = vec![]; for q in [[-w, 0., w, 0.], [w, 0., w, h], [w, h, -w, h], [-w, h, -w, 0.], [-w, h - 0.35, w, h - 0.35], [-w, 0.8, w, 0.8]] { man.extend_from_slice(&[q[0], q[1], 0., q[2], q[3], 0.]); }
            let lines = vec![(mesh(g, &grid, None, false)?, grid.len() as i32 / 3), (mesh(g, &man, None, false)?, man.len() as i32 / 3)]; self.gpu = Some(Gpu { prog: program(g, VERT, FRAG)?, line: program(g, LVERT, LFRAG)?, parts, lines, tex: HashMap::new() });
        }
        let gpu = self.gpu.as_mut().unwrap();
        for (n, im) in self.fresh.drain(..) {
            let t = g.create_texture()?; g.bind_texture(glow::TEXTURE_2D, Some(t)); let px: Vec<u8> = im.pixels().iter().flat_map(|c| c.to_srgba_unmultiplied()).collect(); g.tex_image_2d(glow::TEXTURE_2D, 0, glow::RGBA8 as i32, im.width() as i32, im.height() as i32, 0, glow::RGBA, glow::UNSIGNED_BYTE, glow::PixelUnpackData::Slice(Some(&px)));
            g.generate_mipmap(glow::TEXTURE_2D); g.tex_parameter_i32(glow::TEXTURE_2D, glow::TEXTURE_MIN_FILTER, glow::LINEAR_MIPMAP_LINEAR as i32); g.tex_parameter_i32(glow::TEXTURE_2D, glow::TEXTURE_MAG_FILTER, glow::LINEAR as i32); if let Some(old) = gpu.tex.insert(n, t) { g.delete_texture(old); }
        }
        Ok(())
    } }

    /// Draws into whatever is bound; `aspect` is width through height.
    pub fn draw(&mut self, g: &glow::Context, eye: Eye, show: Show, aspect: f32) { unsafe {
        if let Err(e) = self.ready(g) { eprintln!("3D: {e}"); return } let (m, gpu) = (self.model.clone(), self.gpu.as_ref().unwrap()); let big = m.big();
        let (sy, cy, sp, cp) = (eye.yaw.sin(), eye.yaw.cos(), eye.pitch.sin(), eye.pitch.cos()); let f = [sy * cp, sp, cy * cp]; let r = [cy, 0., -sy]; let u = [f[1] * r[2] - f[2] * r[1], f[2] * r[0] - f[0] * r[2], f[0] * r[1] - f[1] * r[0]];
        let e = [0, 1, 2].map(|i| eye.at[i] + f[i] * eye.dist); let dt = |a: [f32; 3]| -(a[0] * e[0] + a[1] * e[1] + a[2] * e[2]); let view = [r[0], u[0], f[0], 0., r[1], u[1], f[1], 0., r[2], u[2], f[2], 0., dt(r), dt(u), dt(f), 1.]; let vp = mul(&persp(0.62, aspect.max(0.01), eye.dist / 60., eye.dist * 12. + big * 4.), &view);
        g.enable(glow::DEPTH_TEST); g.depth_mask(true); g.depth_func(glow::LEQUAL); g.disable(glow::BLEND); g.disable(glow::CULL_FACE); g.clear_depth_f32(1.); g.clear(glow::DEPTH_BUFFER_BIT);
        g.use_program(Some(gpu.prog)); let at = |n: &str| g.get_uniform_location(gpu.prog, n); g.uniform_matrix_4_f32_slice(at("m").as_ref(), false, &vp); g.uniform_matrix_4_f32_slice(at("w").as_ref(), false, &show.world); g.uniform_3_f32(at("eye").as_ref(), e[0], e[1], e[2]); for (i, n) in ["a", "b", "e", "s"].iter().enumerate() { g.uniform_1_i32(at(n).as_ref(), i as i32); }
        g.enable(glow::POLYGON_OFFSET_FILL); g.polygon_offset(1., 1.);
        for (p, (va, n, _, _)) in m.parts.iter().zip(&gpu.parts) {
            let mut has = [0f32; 4]; for i in 0..4 { let t = p.tex[i].as_ref().and_then(|t| gpu.tex.get(t)).filter(|_| show.tex); has[i] = t.is_some() as u8 as f32; g.active_texture(glow::TEXTURE0 + i as u32); g.bind_texture(glow::TEXTURE_2D, t.copied()); }
            g.uniform_4_f32(at("has").as_ref(), has[0], has[1], has[2], has[3]); g.bind_vertex_array(Some(*va)); g.draw_elements(glow::TRIANGLES, *n, glow::UNSIGNED_INT, 0);
        }
        g.disable(glow::POLYGON_OFFSET_FILL); g.active_texture(glow::TEXTURE0); g.use_program(Some(gpu.line)); let (lm, lc) = (g.get_uniform_location(gpu.line, "m"), g.get_uniform_location(gpu.line, "c")); g.enable(glow::BLEND); g.blend_func(glow::ONE, glow::ONE_MINUS_SRC_ALPHA);
        let (d, mid) = (m.size(), [(m.lo[0] + m.hi[0]) / 2., (m.lo[2] + m.hi[2]) / 2.]); let ground = if (m.lo[1] > -0.05 && big > 0.9) || d[1] > big * 0.7 { m.lo[1] } else { m.lo[1] - big * 0.06 };
        if show.grid { g.uniform_matrix_4_f32_slice(lm.as_ref(), false, &mul(&vp, &place(1., [0.; 3], [mid[0], ground, mid[1]]))); g.uniform_4_f32(lc.as_ref(), 1., 1., 1., 0.13); g.bind_vertex_array(Some(gpu.lines[0].0)); g.draw_arrays(glow::LINES, 0, gpu.lines[0].1); }
        if show.man { g.uniform_matrix_4_f32_slice(lm.as_ref(), false, &mul(&vp, &place(1., [0.; 3], [mid[0] - d[0] / 2. - 0.5, ground, mid[1]]))); g.uniform_4_f32(lc.as_ref(), 0.62, 0.72, 0.82, 1.); g.bind_vertex_array(Some(gpu.lines[1].0)); g.draw_arrays(glow::LINES, 0, gpu.lines[1].1); }
        if show.wire { g.uniform_matrix_4_f32_slice(lm.as_ref(), false, &mul(&vp, &show.world)); g.uniform_4_f32(lc.as_ref(), 0.9, 0.9, 0.9, 0.5); for (_, _, va, n) in &gpu.parts { g.bind_vertex_array(Some(*va)); g.draw_elements(glow::LINES, *n, glow::UNSIGNED_INT, 0); } }
        g.bind_vertex_array(None); g.use_program(None); g.disable(glow::DEPTH_TEST);
    } }

    /// A small picture of the model for a card or a tile.
    pub fn portrait(&mut self, g: &glow::Context, w: i32, h: i32) -> Option<ColorImage> { unsafe {
        let (k, old) = (2, g.get_parameter_framebuffer(glow::DRAW_FRAMEBUFFER_BINDING)); let (bw, bh) = (w * k, h * k); let fb = g.create_framebuffer().ok()?; g.bind_framebuffer(glow::FRAMEBUFFER, Some(fb)); let rb = |f: u32, a: u32| { let r = g.create_renderbuffer().ok(); g.bind_renderbuffer(glow::RENDERBUFFER, r); g.renderbuffer_storage(glow::RENDERBUFFER, f, bw, bh); g.framebuffer_renderbuffer(glow::FRAMEBUFFER, a, glow::RENDERBUFFER, r); r };
        let (c, d) = (rb(glow::RGBA8, glow::COLOR_ATTACHMENT0), rb(glow::DEPTH_COMPONENT24, glow::DEPTH_ATTACHMENT)); let good = g.check_framebuffer_status(glow::FRAMEBUFFER) == glow::FRAMEBUFFER_COMPLETE; let mut px = vec![0u8; (bw * bh * 4) as usize];
        if good { g.disable(glow::SCISSOR_TEST); g.viewport(0, 0, bw, bh); g.clear_color(0., 0., 0., 0.); g.clear(glow::COLOR_BUFFER_BIT); let eye = Eye::home(&self.model); self.draw(g, eye, Show { grid: false, ..Default::default() }, w as f32 / h as f32); g.read_pixels(0, 0, bw, bh, glow::RGBA, glow::UNSIGNED_BYTE, glow::PixelPackData::Slice(Some(&mut px))); }
        g.bind_framebuffer(glow::FRAMEBUFFER, old); g.delete_framebuffer(fb); for r in [c, d].into_iter().flatten() { g.delete_renderbuffer(r); } if !good { return None }
        let mut out = Vec::with_capacity((w * h) as usize); for y in 0..h { for x in 0..w { let mut s = [0u32; 4]; for (dx, dy) in [(0, 0), (1, 0), (0, 1), (1, 1)] { let i = (((bh - 1 - (y * k + dy)) * bw + x * k + dx) * 4) as usize; for q in 0..4 { s[q] += px[i + q] as u32; } } let a = s[3] / 4; out.push(Color32::from_rgba_premultiplied((s[0] / 4) as u8, (s[1] / 4) as u8, (s[2] / 4) as u8, a as u8)); } }
        Some(ColorImage::new([w as usize, h as usize], out))
    } }
    pub fn free(&mut self, g: &glow::Context) { if let Some(p) = self.gpu.take() { unsafe { for (_, t) in p.tex { g.delete_texture(t); } for (a, _, b, _) in p.parts { g.delete_vertex_array(a); g.delete_vertex_array(b); } for (a, _) in p.lines { g.delete_vertex_array(a); } g.delete_program(p.prog); g.delete_program(p.line); } } }
}
