//! Mod Studio: look at your mods and change them. This is the window; reading and changing game files is done by the kit's own engine (`studio/worker.py`).
//! main.rs: the app, its panels and the live feed · views.rs: what happens when something is opened · scene.rs: 3D · data.rs: kinds of content and values · look.rs: colours and small parts.
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]
mod check; mod data; mod look; mod scene; mod views; mod worker;
use data::{Entry, KINDS, entries, kind, list, s}; use egui::{Align, Color32, ColorImage, Key, Layout, Pos2, Rect, ScrollArea, Sense, Stroke, TextureHandle, Ui, Vec2}; use look::*; use serde_json::{Value, json};
use std::{collections::{HashMap, HashSet, VecDeque}, path::PathBuf, sync::{Arc, mpsc::{Receiver, channel}}, time::{Duration, Instant, SystemTime, UNIX_EPOCH}}; use worker::{Answer, Worker};

pub const GAME: &str = "@game";
type Job = Box<dyn FnOnce(&mut App, Answer)>;
pub enum Pic { Wait, Got(TextureHandle, Arc<ColorImage>), Bad }
#[derive(Clone, Copy, PartialEq)] enum Low { Content, Log }
#[derive(Clone, Copy, PartialEq)] enum Tone { Plain, Ai, Bad }
struct Line { time: String, text: String, tone: Tone, shot: Option<String> }
/// Something that waits for a yes, for example leaving without saving.
struct Ask { text: String, yes: String, then: Box<dyn FnOnce(&mut App)> }
#[derive(Default)] struct Live { since: f64, off: f64, text: String, who: String, t: f64, shot: String, shot_t: f64, shot_mod: String, shot_text: String, hidden: String, stamp: String, waiting: String, mods: String, busy: bool, files: HashMap<String, f64>, mine: bool, next: Option<Instant> }

pub struct App {
    pub ctx: egui::Context, pub gl: Option<Arc<eframe::glow::Context>>, a: Worker, b: Worker, rx: Receiver<(u64, Answer)>, next: u64, wait: HashMap<u64, Job>,
    pub mods: Vec<Value>, pub running: bool, pub cur: String, pub con: Value, pub all: Vec<Entry>, pub found: Option<Vec<Entry>>, pub sel: Option<(String, String)>, pub page: views::Page, pub turn: Option<views::Page>, pub dirty: bool, pub visit: u64,
    pics: HashMap<String, Pic>, pub stamp: u64, faces: HashMap<String, Option<TextureHandle>>, face_todo: VecDeque<(String, String, String)>, face_now: Option<(String, scene::Shared, Vec<String>, String)>, face_wait: bool,
    kind: String, word: String, home_word: String, open: HashSet<String>, low: Low, log: Vec<Line>, toast: Option<(String, bool, Instant)>, state: String, asking: Option<Ask>, big: Option<String>, live: Live, building: Option<(String, String, Instant)>, game_next: Instant, flip: Option<(String, bool)>, newer: Option<String>, mixing: bool, pub eyes: HashMap<String, scene::Eye>, pub check: Option<check::Check>,
}

fn now() -> f64 { SystemTime::now().duration_since(UNIX_EPOCH).map(|d| d.as_secs_f64()).unwrap_or(0.) }
/// "wip:X" is a newer build of X that is not installed yet, "new:x" a project without a build.
pub fn title(m: &str) -> String { if m == GAME { "Original game".into() } else if let Some(x) = m.strip_prefix("wip:") { format!("{x} (new version)") } else if let Some(x) = m.strip_prefix("new:") { let t = x.replace('_', " "); let mut c = t.chars(); c.next().map(|f| f.to_uppercase().collect::<String>() + c.as_str()).unwrap_or_default() } else { m.into() } }

impl App {
    fn new(cc: &eframe::CreationContext<'_>, kit: PathBuf, first: Option<String>, check: Option<check::Check>) -> Self {
        look::setup(&cc.egui_ctx); let (tx, rx) = channel(); let mut x = Self { a: Worker::start(&kit, cc.egui_ctx.clone(), tx.clone()), b: Worker::start(&kit, cc.egui_ctx.clone(), tx), ctx: cc.egui_ctx.clone(), gl: cc.gl.clone(), rx, next: 1, wait: HashMap::new(), mods: vec![], running: false, cur: String::new(), con: Value::Null, all: vec![], found: None, sel: None, page: views::Page::Empty, turn: None, dirty: false, visit: 0, pics: HashMap::new(), stamp: 0, faces: HashMap::new(), face_todo: VecDeque::new(), face_now: None, face_wait: false, kind: "all".into(), word: String::new(), home_word: String::new(), open: HashSet::new(), low: Low::Content, log: vec![], toast: None, state: String::new(), asking: None, big: None, live: Live::default(), building: None, flip: None, newer: None, mixing: false, eyes: HashMap::new(), game_next: Instant::now() + Duration::from_secs(12), check };
        x.refresh(move |a| { a.say_log("Mod Studio is ready."); if let Some(m) = first { a.pick(&m); } }); x
    }
    // ---------- asking the engine ----------
    pub fn ask(&mut self, what: &str, args: Value, f: impl FnOnce(&mut App, Answer) + 'static) { self.next += 1; self.wait.insert(self.next, Box::new(f)); self.a.ask(self.next, what, args); }
    /// The second engine: pictures and the live feed, so that they never hold up a click.
    pub fn ask_side(&mut self, what: &str, args: Value, f: impl FnOnce(&mut App, Answer) + 'static) { self.next += 1; self.wait.insert(self.next, Box::new(f)); self.b.ask(self.next, what, args); }
    /// Like `ask`, but an error is only shown and an answer that comes after something else was opened is dropped.
    pub fn open_with(&mut self, what: &str, args: Value, f: impl FnOnce(&mut App, Value) + 'static) { self.visit += 1; let v = self.visit; self.set_page(views::Page::Wait); self.ask(what, args, move |a, r| { if a.visit != v { return } match r { Ok((q, _)) => f(a, q), Err(e) => { a.say(&e, true); a.page = views::Page::Trouble(e); } } }); }
    pub fn busy(&self) -> bool { !self.wait.is_empty() || !self.face_todo.is_empty() || self.face_now.is_some() }
    pub fn pic(&mut self, what: &'static str, args: &Value) -> Option<(TextureHandle, Arc<ColorImage>)> {
        let key = format!("{what}{args}{}", if what == "shot" { 0 } else { self.stamp });
        match self.pics.get(&key) { Some(Pic::Got(t, c)) => return Some((t.clone(), c.clone())), Some(_) => return None, None => {} } self.pics.insert(key.clone(), Pic::Wait);
        self.ask_side(what, args.clone(), move |a, r| { let p = match r.ok().and_then(|(_, b)| image::load_from_memory(&b).ok()) { Some(i) => { let i = i.to_rgba8(); let c = ColorImage::from_rgba_unmultiplied([i.width() as usize, i.height() as usize], i.as_raw()); let t = a.ctx.load_texture(&key, c.clone(), egui::TextureOptions { mipmap_mode: Some(egui::TextureFilter::Linear), ..egui::TextureOptions::LINEAR }); Pic::Got(t, Arc::new(c)) } None => Pic::Bad }; a.pics.insert(key, p); });
        None
    }
    /// A small picture of a 3D model, made once, one after another.
    fn face(&mut self, m: &str, file: &str) -> Option<TextureHandle> { let key = format!("{m}|{file}|{}", self.stamp); if let Some(f) = self.faces.get(&key) { return f.clone() } self.faces.insert(key.clone(), None); self.face_todo.push_back((key, m.into(), file.into())); None }
    fn faces_on(&mut self) {
        if self.face_now.is_none() && !self.face_wait && let Some((key, m, f)) = self.face_todo.pop_front() { self.face_wait = true; let k = key.clone(); self.ask_side("model", json!({"mod": m, "file": f}), move |a, r| { a.face_wait = false; if let Ok((q, _)) = r { let sc = scene::Scene::new(Arc::new(scene::Model::read(&q))); let w = sc.lock().unwrap().wanted(); a.face_now = Some((k, sc, w, m)) } }); }
        if let Some((key, sc, mut left, m)) = self.face_now.take() { let tf = sc.lock().unwrap().model.texfile.clone(); left.retain(|n| match self.want(&m, &tf, n) { Some(Some(im)) => { sc.lock().unwrap().picture(n, (*im).clone()); false } Some(None) => false, None => true });
            if left.is_empty() { if let Some(g) = self.gl.clone() { let mut z = sc.lock().unwrap(); if let Some(c) = z.portrait(&g, 288, 162) { self.faces.insert(key.clone(), Some(self.ctx.load_texture(&key, c, egui::TextureOptions::LINEAR))); } z.free(&g); } self.ctx.request_repaint(); } else { self.face_now = Some((key, sc, left, m)); } }
    }
    /// None: still loading. Some(None): there is none.
    pub fn want(&mut self, m: &str, file: &str, name: &str) -> Option<Option<Arc<ColorImage>>> { let a = json!({"mod": m, "file": file, "name": name}); if let Some((_, c)) = self.pic("png", &a) { return Some(Some(c)) } matches!(self.pics.get(&format!("png{a}{}", self.stamp)), Some(Pic::Bad)).then_some(None) }
    // ---------- telling ----------
    fn line(&mut self, text: String, tone: Tone, shot: Option<String>, at: Option<f64>) { let t = at.unwrap_or_else(now) as i64 + local_offset(); self.log.push(Line { time: format!("{:02}:{:02}:{:02}", t.rem_euclid(86400) / 3600, t.rem_euclid(3600) / 60, t.rem_euclid(60)), text, tone, shot }); if self.log.len() > 400 { self.log.remove(0); } }
    pub fn say_log(&mut self, t: &str) { self.line(t.into(), Tone::Plain, None, None); self.state = t.into(); }
    pub fn say(&mut self, t: &str, bad: bool) { self.line(t.into(), if bad { Tone::Bad } else { Tone::Plain }, None, None); self.state = t.into(); self.toast = Some((t.into(), bad, Instant::now())); }
    // ---------- mods ----------
    pub fn ready(&self) -> bool { self.cur != GAME && self.mods.iter().any(|m| m["id"] == *self.cur && m["ready"] != false) }
    fn waiting(&self) -> usize { list(&self.con, "steps").map(|x| x["go"].to_string()).collect::<HashSet<_>>().len() }
    fn refresh(&mut self, then: impl FnOnce(&mut App) + 'static) {
        self.ask("mods", json!({}), move |a, r| match r { Err(e) => a.say(&e, true), Ok((q, _)) => { a.mods = q["mods"].as_array().cloned().unwrap_or_default(); a.running = q["game"] == true; if a.cur.is_empty() || a.cur == GAME { return then(a) } let c = a.cur.clone(); a.ask("mod", json!({"mod": c}), move |a, r| { match r { Ok((q, _)) if a.cur == c => { a.all = entries(&q, &c); a.con = q } Ok(_) => {} Err(e) => a.say(&e, true) } then(a) }) } });
    }
    /// After a change: everything is read again and the same thing is opened again.
    pub fn again(&mut self, t: &str) { self.live.mine = true; self.live.stamp.clear(); self.stamp += 1; self.pics.retain(|k, _| k.starts_with("shot")); self.dirty = false; self.ask_side("fresh", json!({}), |_, _| {}); if !t.is_empty() { self.say(t, false); } self.refresh(|a| match a.sel.clone().and_then(|(k, key)| a.all.iter().find(|e| e.kind == k && e.key == key).cloned()) { Some(e) => a.show(&e), None => a.overview() }); }
    pub fn change(&mut self, steps: Vec<Value>, t: &str) { if steps.is_empty() { return self.say("Nothing is different.", false) } let t = if t.is_empty() { "Saved as a waiting change. The game does not have it yet.".to_string() } else { t.to_string() }; let m = self.cur.clone(); self.ask("change", json!({"mod": m, "steps": steps}), move |a, r| match r { Ok(_) => a.again(&t), Err(e) => a.say(&e, true) }); }
    /// Runs `f`, but asks first when something was changed and not saved.
    pub fn leave(&mut self, f: impl FnOnce(&mut App) + 'static) { if self.dirty { self.asking = Some(Ask { text: "Leave without saving your change?".into(), yes: "Leave".into(), then: Box::new(move |a| { a.dirty = false; f(a) }) }) } else { f(self) } }
    pub fn go_home(&mut self) { self.leave(|a| { a.visit += 1; a.cur.clear(); a.con = Value::Null; a.all.clear(); a.found = None; a.sel = None; a.set_page(views::Page::Empty); a.refresh(|_| {}); }); }
    pub fn pick(&mut self, m: &str) {
        let m = m.to_string(); self.leave(move |a| { if m != GAME && !a.mods.iter().any(|x| x["id"] == *m) { return a.say(&format!("{m} is no longer there."), true) } a.visit += 1; a.cur = m.clone(); a.con = Value::Null; a.all.clear(); a.found = None; a.sel = None; a.kind = "all".into(); a.word.clear(); a.low = Low::Content; a.open = ["items", "models"].map(Into::into).into(); a.live.stamp.clear(); a.overview(); if m == GAME { return }
            let c = m.clone(); a.ask("mod", json!({"mod": m}), move |a, r| { if a.cur != c { return } match r { Err(e) => a.say(&e, true), Ok((q, _)) => { a.all = entries(&q, &c); a.con = q; if let Some(e) = a.all.first().cloned() { a.show(&e) } } } }) });
    }
    pub fn overview(&mut self) { self.visit += 1; self.sel = None; self.set_page(views::Page::Empty); }
    pub fn set_page(&mut self, p: views::Page) { self.let_go(); self.page = p; self.dirty = false; }
    fn let_go(&mut self) { let p = std::mem::take(&mut self.page); self.forget(&p) }
    /// Remembers where the camera stood and gives the graphics card its memory back.
    fn forget(&mut self, p: &views::Page) { if let Some(v) = p.view() { self.eyes.insert(v.key(), v.eye); if let Some(g) = self.gl.clone() { v.scene.lock().unwrap().free(&g) } } }
    /// For checks: what is open and what waits, in one line.
    pub fn told(&self) -> String { format!("mod {:?} · open {:?} · parts {} · waiting {} · unsaved {} · would change {} · last word: {}", self.cur, self.sel.as_ref().map(|x| x.0.clone() + " " + &x.1).unwrap_or_default(), self.all.len(), self.waiting(), self.dirty, json!(self.steps().iter().map(|s| { let mut s = s.clone(); if s["data"].is_string() { s["data"] = json!("…") } s }).collect::<Vec<_>>()), self.state) }
    pub fn show(&mut self, e: &Entry) { let e = e.clone(); self.leave(move |a| { a.sel = Some((e.kind.into(), e.key.clone())); a.open.insert(e.kind.into()); a.open_entry(&e); }); }
    fn search_game(&mut self) {
        let w = self.word.trim().to_string(); if w.is_empty() { return } self.state = "Searching the whole game …".into();
        self.ask("find", json!({"q": w}), |a, r| match r { Err(e) => a.say(&e, true), Ok((q, _)) => { let mut f = vec![];
            for x in list(&q, "items") { let ic = s(x, "icon"); f.push(Entry { kind: "items", key: s(x, "id"), name: s(x, "name"), sub: s(x, "id"), pic: (!ic.is_empty()).then(|| ("icon", json!({"mod": GAME, "file": ic}))), model: None, data: x.clone() }); }
            for x in list(&q, "quests") { f.push(Entry { kind: "quests", key: s(x, "name"), name: s(x, "title"), sub: format!("{} steps", list(x, "steps").count()), pic: None, model: None, data: x.clone() }); }
            for x in list(&q, "models") { f.push(Entry { kind: "models", key: s(x, "file"), name: s(x, "name"), sub: "3D model".into(), pic: None, model: None, data: x.clone() }); }
            let more = q["more"][0].as_u64() > Some(150) || q["more"][1].as_u64() > Some(150); a.state = format!("{} found{}", f.len(), if more { " (more exist: add a word)" } else { "" }); a.kind = "all".into(); a.found = Some(f); } });
    }
    pub fn undo(&mut self, all: bool) { let m = self.cur.clone(); self.ask("undo", json!({"mod": m, "all": all}), move |a, r| match r { Ok(_) => a.again(if all { "All waiting changes are gone." } else { "Undone." }), Err(e) => a.say(&e, true) }); }
    pub fn building(&self) -> bool { self.building.is_some() }
    /// Turns a mod on or off. The engine takes along what it needs and puts everything together, so order does not matter.
    fn switch(&mut self, m: &str, on: bool) {
        self.mixing = true; self.state = "Putting your mods together …".into(); self.ask("switch", json!({"mod": m, "on": on}), move |a, r| { a.mixing = false; match r { Err(e) => { let t = format!("Nothing was changed. {e}"); a.refresh(move |a| a.say(&t, true)) } Ok((q, _)) => { let w: Vec<String> = list(&q, "switched").filter_map(Value::as_str).map(str::to_string).collect(); let t = format!("{}: {}.{}", if on { "Switched on" } else { "Switched off" }, w.join(", "), if w.len() < 2 { "" } else if on { " These belong together." } else { " These need each other." }); a.refresh(move |a| a.say(&t, false)) } } });
    }
    /// Puts a newer version of a mod in, which an AI has finished.
    fn update(&mut self, m: &str) { let n = m.to_string(); self.mixing = true; self.state = format!("Updating {n} …"); self.ask("update", json!({"mod": m}), move |a, r| { a.mixing = false; let (t, bad) = match r { Err(e) => (e, true), Ok(_) => (format!("{n} is up to date. The old version is kept in modkit/backups."), false) }; a.refresh(move |a| a.say(&t, bad)) }); }
    /// Is an AI at work on this mod right now?
    fn at_work(&self, who: &str) -> bool { self.ai_on() && self.live.who == who || now() + self.live.off - self.live.files.get(who).copied().unwrap_or(0.) < 150. }
    fn play(&mut self) { self.mixing = true; self.state = "Starting the game …".into(); self.ask("play", json!({}), |a, r| { a.mixing = false; match r { Err(e) => a.say(&e, true), Ok(_) => { a.running = true; a.say("The game is starting.", false) } } }); }
    fn install(&mut self) { let m = self.cur.clone(); self.state = "Putting your changes in …".into(); self.ask("install", json!({"mod": m}), |a, r| match r { Err(e) => a.say(&e, true), Ok((q, _)) => { for n in list(&q, "notes") { a.say_log(n.as_str().unwrap_or("")); } let w: Vec<_> = list(&q, "mods").filter_map(Value::as_str).collect(); a.again(&format!("In the game now: {}. The old version is kept in modkit/backups.", w.join(", "))) } }); }
    fn rebuild(&mut self) { let m = self.cur.clone(); self.ask("rebuild", json!({"mod": m}), move |a, r| match r { Err(e) => a.say(&e, true), Ok(_) => { a.low = Low::Log; a.say_log(&format!("Rebuilding {m} …")); a.building = Some((m, String::new(), Instant::now())); } }); }
    fn watch_build(&mut self) {
        let Some((m, was, t)) = self.building.take() else { return }; if t.elapsed() < Duration::from_millis(700) { self.building = Some((m, was, t)); return }
        self.ask("job", json!({}), move |a, r| { let Ok((q, _)) = r else { return }; let out = s(&q, "out"); let new = out.strip_prefix(was.as_str()).unwrap_or(&out).trim_end().to_string(); for l in new.lines().filter(|l| !l.trim().is_empty()) { a.line(l.into(), Tone::Plain, None, None); } if q["busy"] == true { a.building = Some((m, out, Instant::now())) } else { let ok = q["ok"] == true; if a.cur == m { a.again(""); } a.say(if ok { "Rebuilt and put in the game." } else { "It did not work. The Log shows why." }, !ok) } });
    }
    // ---------- live: what an AI is doing, and what it has changed ----------
    fn live_on(&mut self) {
        if self.live.busy || self.live.next.is_some_and(|t| t > Instant::now()) { return } self.live.busy = true; self.live.next = Some(Instant::now() + Duration::from_secs(2)); let q = json!({"since": self.live.since, "mod": self.cur});
        self.ask_side("live", q, |a, r| { a.live.busy = false; let Ok((r, _)) = r else { return }; let first = a.live.since == 0.; let t0 = r["now"].as_f64().unwrap_or(0.); a.live.off = t0 - now(); if first { a.live.since = t0 - 1. }
            if let Some(b) = r["built"].as_str().map(str::to_string) && a.cur.starts_with("new:") && !a.dirty { a.refresh(move |a| if a.mods.iter().any(|m| m["id"] == *b) { a.pick(&b) }); return }
            for e in list(&r, "events") { let (t, what, state, who, shot) = (e["t"].as_f64().unwrap_or(0.), s(e, "what"), s(e, "state"), s(e, "mod"), s(e, "pic")); a.live.since = a.live.since.max(t); if first && t0 - t > 150. { continue }
                if !shot.is_empty() { a.live.shot = shot.clone(); a.live.shot_t = t; a.live.shot_mod = who.clone(); if what != "Took a picture" { a.live.shot_text = what.clone() } a.pics.remove(&format!("shot{}0", json!({"name": shot}))); }
                if (state != "done" || what.ends_with("works")) && what != "Took a picture" { a.live.text = what.clone(); if !(who.is_empty() && what.starts_with("Trying")) { a.live.who = who.clone() } } a.live.t = a.live.t.max(t);
                let end = if state == "done" && !what.ends_with("works") { " – done" } else if state == "failed" && !what.contains("failed") && !what.contains("crashed") { " – failed" } else { "" }; a.line(format!("AI: {what}{end}"), if state == "failed" { Tone::Bad } else { Tone::Ai }, (!shot.is_empty()).then_some(shot), Some(t)); }
            for f in list(&r, "files") { let (m, t, file) = (s(f, "mod"), f["t"].as_f64().unwrap_or(0.), s(f, "file")); let old = a.live.files.insert(m.clone(), t); if old.is_none_or(|o| o < t) && (old.is_some() || !first) { a.line(format!("AI: changed {file} ({})", title(&m)), Tone::Ai, None, Some(t)); if t >= a.live.t { a.live.t = t; a.live.text = format!("Working on {}: {file}", title(&m)); a.live.who = m; } } }
            let (ms, st) = (r["mods"].to_string(), r["stamp"].to_string()); if a.cur.is_empty() { if !a.live.mods.is_empty() && a.live.mods != ms { a.stamp += 1; a.refresh(|_| {}); } } else if a.cur != GAME {
                if !a.live.stamp.is_empty() && a.live.stamp != st && !a.live.mine { if a.live.waiting == st { if a.dirty { a.state = "An AI changed this mod. Save or leave your change to see it.".into() } else { a.live.stamp = st; let t = format!("Updated: {}", title(&a.cur)); a.again(""); a.line(t, Tone::Ai, None, None); } } else { a.live.waiting = st } } else { a.live.stamp = st } a.live.mine = false; }
            a.live.mods = ms; });
    }
    fn ai_on(&self) -> bool { self.live.t > 0. && now() + self.live.off - self.live.t < 150. }
    // ---------- panels ----------
    fn toolbar(&mut self, ui: &mut Ui) {
        ui.horizontal_centered(|ui| {
            let (r, _) = ui.allocate_exact_size(Vec2::splat(20.), Sense::hover()); let c = r.center(); for (k, col) in [(8., ICON), (4.5, BAR), (2., ICON)] { ui.painter().add(egui::Shape::convex_polygon(vec![c + Vec2::new(0., -k), c + Vec2::new(k, 0.), c + Vec2::new(0., k), c + Vec2::new(-k, 0.)], col, Stroke::NONE)); }
            ui.label(bold("Mod Studio").size(13.)); ui.separator();
            if !self.cur.is_empty() {
                let (n, own, save) = (self.waiting(), self.ready(), self.page.can_save() && self.ready()); if button(ui, '\u{E80F}', "Home", true, false).on_hover_text("Back to all mods").clicked() { self.go_home() } ui.separator();
                if button(ui, '\u{E74E}', "Save change", save, self.dirty).on_hover_text("Ctrl + S").clicked() { self.save() }
                if button(ui, '\u{E7A7}', "Undo last", n > 0, false).clicked() { self.undo(false) }
                if button(ui, '\u{E74D}', "Throw all away", n > 0, false).clicked() { self.asking = Some(Ask { text: format!("Throw away all waiting changes of {}?", title(&self.cur)), yes: "Throw away".into(), then: Box::new(|a| a.undo(true)) }) } ui.separator();
                let w = if n > 0 { format!("Put in the game ({n})") } else { "Put in the game".into() }; if button(ui, '\u{E898}', &w, n > 0 && !self.running && self.building.is_none(), n > 0).on_disabled_hover_text(if self.running { "Close the game first." } else { "No change is waiting." }).clicked() { self.install() }
                if own && self.con["go"] == true && button(ui, '\u{E72C}', "Rebuild mod", self.building.is_none() && !self.running, false).on_hover_text("Uses the Blender files and lists of the project").clicked() { self.rebuild() }
                if own && !s(&self.con, "folder").is_empty() && button(ui, '\u{E838}', "Open folder", true, false).clicked() { let m = self.cur.clone(); self.ask("folder", json!({"mod": m}), |a, r| if let Err(e) = r { a.say(&e, true) }) }
            }
            ui.with_layout(Layout::right_to_left(Align::Center), |ui| { ui.label(if self.running { "Game is open" } else { dim("Game is closed").text().to_string().leak() }).on_hover_text(if self.running { "Close the game before you put changes in." } else { "Changes can be put in." }); let (r, _) = ui.allocate_exact_size(Vec2::splat(9.), Sense::hover()); ui.painter().circle_filled(r.center(), 4., if self.running { WARM } else { Color32::from_gray(110) }); if button(ui, '\u{E768}', "Play", !self.running && !self.mixing, true).on_hover_text("Starts the game with the mods that are switched on").clicked() { self.play() } if !self.wait.is_empty() { ui.add(egui::Spinner::new().size(14.).color(ACCENT)); } });
        });
    }
    fn status(&mut self, ui: &mut Ui) {
        ui.horizontal_centered(|ui| { ui.label(small(if self.state.is_empty() { "Ready" } else { &self.state })); if let Some(t) = self.con["trouble"].as_array() { ui.label(small("some files could not be read").color(BAD)).on_hover_text(t.iter().filter_map(Value::as_str).collect::<Vec<_>>().join("\n")); }
            ui.with_layout(Layout::right_to_left(Align::Center), |ui| { ui.label(small(if self.cur == GAME { "Look only".into() } else if self.cur.is_empty() { format!("{} mods", self.mods.iter().filter(|m| !s(m, "id").starts_with("wip:")).count()) } else if self.ready() { title(&self.cur) } else { format!("{}: look only until it is in the game", title(&self.cur)) })); ui.separator(); let on = self.ai_on(); if ui.add(egui::Label::new(if on { small(format!("● AI: {}", self.live.text)).color(ACCENT) } else { small("No AI is working") }).truncate().sense(Sense::click())).clicked() && !self.cur.is_empty() { self.low = Low::Log } }); });
    }
    fn row(ui: &mut Ui, deep: f32, sign: Option<(char, Color32)>, text: &str, right: &str, on: bool) -> egui::Response {
        let (r, q) = ui.allocate_exact_size(Vec2::new(ui.available_width(), 20.), Sense::click()); if ui.is_rect_visible(r) { if on { across(ui, r, ACCENT_LOW); } else if q.hovered() { across(ui, r, HOVER); } let p = ui.painter(); let mut x = r.left() + deep;
            if let Some((c, col)) = sign { p.text(Pos2::new(x + 7., r.center().y), egui::Align2::CENTER_CENTER, c, egui::FontId::new(12., egui::FontFamily::Name("icon".into())), col); x += 20.; } let w = if right.is_empty() { 0. } else { p.text(Pos2::new(r.right(), r.center().y), egui::Align2::RIGHT_CENTER, right, egui::FontId::proportional(11.5), DIM).width() + 10. };
            p.with_clip_rect(Rect::from_min_max(r.min, Pos2::new(r.right() - w - 4., r.bottom()))).text(Pos2::new(x, r.center().y), egui::Align2::LEFT_CENTER, text, egui::FontId::proportional(12.5), if on { Color32::WHITE } else { TEXT }); } q
    }
    fn outliner(&mut self, ui: &mut Ui) {
        tabs(ui, &["Contents"], 0, SIDE); let mut open: Option<Entry> = None; let list = if self.cur == GAME { self.found.clone().unwrap_or_default() } else { self.all.clone() };
        ScrollArea::vertical().id_salt("outliner").auto_shrink(false).show(ui, |ui| { ui.spacing_mut().item_spacing.y = 0.; if Self::row(ui, 0., Some(('\u{E7B8}', ICON)), &title(&self.cur), "", self.sel.is_none()).clicked() { self.leave(|a| a.overview()) }
            for k in &KINDS { let n = list.iter().filter(|e| e.kind == k.id).count(); if n == 0 { continue } let on = self.open.contains(k.id); if Self::row(ui, 8., Some((if on { '\u{E70D}' } else { '\u{E76C}' }, DIM)), k.many, &n.to_string(), false).clicked() { if on { self.open.remove(k.id); } else { self.open.insert(k.id.into()); } self.kind = k.id.into(); self.low = Low::Content; }
                if on { for e in list.iter().filter(|e| e.kind == k.id).take(400) { let sel = self.sel.as_ref().is_some_and(|(a, b)| a == e.kind && *b == e.key); if Self::row(ui, 24., Some((k.sign, ICON)), &e.name, "", sel).on_hover_text(&e.sub).clicked() { open = Some(e.clone()) } } } } });
        if let Some(e) = open { self.show(&e) }
    }
    fn tile(&mut self, ui: &mut Ui, e: &Entry) -> bool {
        let k = kind(e.kind); let sel = self.sel.as_ref().is_some_and(|(a, b)| a == e.kind && *b == e.key); let (r, q) = ui.allocate_exact_size(Vec2::new(104., 116.), Sense::click()); if !ui.is_rect_visible(r) { return false }
        let tex = match (&e.pic, &e.model) { (Some((w, a)), _) => self.pic(w, a).map(|t| t.0), (_, Some(f)) => { let m = self.cur.clone(); self.face(&m, f) } _ => None }; let p = ui.painter().with_clip_rect(r.intersect(ui.clip_rect())); if sel { p.rect_filled(r, 3, ACCENT_LOW); } else if q.hovered() { p.rect_filled(r, 3, HOVER); } let b = Rect::from_min_size(r.min + Vec2::splat(4.), Vec2::new(r.width() - 8., 74.));
        if let Some(t) = tex { if e.kind == "pictures" { checks(&p, b) } else { p.rect_filled(b, 2, BACK); } let z = fit(t.resolution_vec2(), b.size(), 4.); p.image(t.id(), Rect::from_center_size(b.center(), z), Rect::from_min_max(Pos2::ZERO, Pos2::new(1., 1.)), Color32::WHITE); } else { p.rect_filled(b, 2, BACK); p.text(b.center(), egui::Align2::CENTER_CENTER, k.sign, egui::FontId::new(26., egui::FontFamily::Name("icon".into())), ICON); }
        let sub = if e.sub.is_empty() { k.one } else { &e.sub }; for (t, z, y, c) in [(&*e.name, 12., 27., if sel { Color32::WHITE } else { TEXT }), (sub, 11., 11., if sel { TEXT } else { DIM })] { p.text(Pos2::new(r.center().x, r.bottom() - y), egui::Align2::CENTER_CENTER, squeeze_to(&p, t, z, r.width() - 8.), egui::FontId::proportional(z), c); } q.on_hover_text(&e.name).clicked()
    }
    fn browser(&mut self, ui: &mut Ui) {
        let game = self.cur == GAME; if let Some(i) = tabs(ui, &["Everything inside", "Log"], (self.low == Low::Log) as usize, SIDE) { self.low = if i == 0 { Low::Content } else { Low::Log } }
        if self.low == Low::Content { ui.horizontal(|ui| { { let hint = if game { "Search the whole game, then press Enter" } else { "Search in this mod" }; let r = ui.add(egui::TextEdit::singleline(&mut self.word).hint_text(hint).desired_width(280.)); if game && ((r.lost_focus() && ui.input(|i| i.key_pressed(Key::Enter))) || button(ui, '\u{E721}', "Search", true, true).clicked()) { self.search_game() } } }); ui.separator(); }
        if self.low == Low::Log { let mut big = None; ScrollArea::vertical().id_salt("log").auto_shrink(false).stick_to_bottom(true).show(ui, |ui| { ui.spacing_mut().item_spacing.y = 2.; for l in &self.log { ui.horizontal(|ui| { ui.label(small(&l.time).monospace()); let t = egui::RichText::new(&l.text).size(12.5); ui.add(egui::Label::new(match l.tone { Tone::Plain => t, Tone::Ai => t.color(ACCENT), Tone::Bad => t.color(BAD) }).wrap()); if let Some(n) = &l.shot && ui.small_button("picture").clicked() { big = Some(n.clone()) } }); } }); if big.is_some() { self.big = big } return }
        let all = if game { self.found.clone().unwrap_or_default() } else { self.all.clone() }; let mut open = None; let w = if game { String::new() } else { self.word.to_lowercase() };
        egui::Panel::left("kinds").resizable(false).exact_size(170.).frame(egui::Frame::new().inner_margin(egui::Margin { right: 10, ..Default::default() })).show(ui, |ui| { ScrollArea::vertical().id_salt("kinds").auto_shrink(false).show(ui, |ui| { ui.spacing_mut().item_spacing.y = 0.; if Self::row(ui, 6., None, "Everything", "", self.kind == "all").clicked() { self.kind = "all".into() } for k in &KINDS { let n = all.iter().filter(|e| e.kind == k.id).count(); if n > 0 && Self::row(ui, 6., Some((k.sign, ICON)), k.many, &n.to_string(), self.kind == k.id).clicked() { self.kind = k.id.into() } } }) });
        let show: Vec<Entry> = all.into_iter().filter(|e| if self.kind == "all" { game || e.kind != "files" } else { e.kind == self.kind }).filter(|e| w.is_empty() || (e.name.clone() + &e.sub).to_lowercase().contains(&w)).collect();
        egui::CentralPanel::no_frame().frame(egui::Frame::new().inner_margin(egui::Margin { left: 8, ..Default::default() })).show(ui, |ui| { if show.is_empty() { ui.centered_and_justified(|ui| ui.label(dim(if game && self.found.is_none() { "Type something above and press Enter, for example: lynel, shield, kakariko." } else if self.con.is_null() && !game { "Reading the mod …" } else { "Nothing here." }))); return }
            let per = ((ui.available_width() + 6.) / 110.).floor().max(1.) as usize; ScrollArea::vertical().id_salt(("tiles", &self.kind)).auto_shrink(false).show_rows(ui, 116., show.len().div_ceil(per), |ui, rows| for y in rows { ui.horizontal(|ui| for e in show.iter().skip(y * per).take(per) { if self.tile(ui, e) { open = Some(e.clone()) } }); }); });
        if let Some(e) = open { self.show(&e) }
    }
    fn home(&mut self, ui: &mut Ui) {
        ui.add_space(18.); ui.horizontal(|ui| { ui.add_space(20.); ui.vertical(|ui| { ui.label(bold("Your mods").size(18.)); ui.label(dim(if self.mods.is_empty() { "No mods yet. Ask your AI helper to make one; it will show up here." } else { "Switch them on or off; the rest happens by itself. Click one to look inside." })); }); ui.with_layout(Layout::right_to_left(Align::Center), |ui| { ui.add_space(20.); ui.add(egui::TextEdit::singleline(&mut self.home_word).hint_text("Search your mods").background_color(HEAD).desired_width(240.)); }); }); ui.add_space(12.);
        let w = self.home_word.to_lowercase(); let mut cards: Vec<Value> = self.mods.iter().filter(|m| w.is_empty() || (s(m, "id") + &s(m, "about")).to_lowercase().contains(&w)).cloned().collect(); let ready: Vec<String> = cards.iter().filter_map(|m| s(m, "id").strip_prefix("wip:").map(str::to_string)).filter(|n| !self.at_work(n) && self.mods.iter().any(|m| m["id"] == **n)).collect();
        cards.retain(|m| !s(m, "id").strip_prefix("wip:").is_some_and(|n| ready.iter().any(|r| r == n))); for m in &mut cards { if ready.contains(&s(m, "id")) { m["newer"] = json!(true) } } cards.sort_by_key(|m| m["ready"] != false); if w.is_empty() || "original game".contains(&w) { cards.push(json!({"id": GAME, "about": "Look up any item, creature, quest or 3D model from the game itself.", "on": true})) } let mut pick = None;
        ScrollArea::vertical().id_salt("home").auto_shrink(false).show(ui, |ui| { let room = ui.available_width() - 40.; let per = ((room + 16.) / 300.).floor().max(1.); let wide = (room - 16. * (per - 1.)) / per; for row in cards.chunks(per as usize) { ui.horizontal(|ui| { ui.add_space(20.); ui.spacing_mut().item_spacing.x = 16.; for m in row { if self.card(ui, m, wide) { pick = Some(s(m, "id")) } } }); ui.add_space(16.); } }); if let Some(m) = self.newer.take() { self.update(&m) } else if let Some((m, on)) = self.flip.take() { self.switch(&m, on) } else if let Some(m) = pick { self.pick(&m) }
    }
    fn card(&mut self, ui: &mut Ui, m: &Value, wide: f32) -> bool {
        let (id, game) = (s(m, "id"), m["id"] == GAME); let high = wide * 9. / 16.; let (r, q) = ui.allocate_exact_size(Vec2::new(wide, high + 104.), Sense::click()); if !ui.is_rect_visible(r) { return false } let c = &m["cover"]; let mut whole = false;
        let tex = if let Some(o) = c["own"].as_str() { whole = true; self.pic("own", &json!({"mod": id, "name": o})).map(|t| t.0) } else if let Some(i) = c["icon"].as_str() { self.pic("icon", &json!({"mod": id, "file": i})).map(|t| t.0) } else if let Some(f) = c["model"].as_str() { self.face(&id, f) } else { None };
        let who = id.trim_start_matches("wip:"); let work = self.at_work(who); let p = ui.painter(); p.rect(r, 3, if q.hovered() { HOVER } else { PANEL }, Stroke::new(1., if work { ACCENT } else { LINE }), egui::StrokeKind::Inside); let b = Rect::from_min_size(r.min + Vec2::splat(1.), Vec2::new(wide - 2., high)); let off = m["on"] != true && m["ready"] != false; let tint = if off { Color32::from_gray(120) } else { Color32::WHITE };
        p.rect_filled(b, egui::CornerRadius { nw: 2, ne: 2, sw: 0, se: 0 }, VIEW); if let Some(t) = tex { let z = t.resolution_vec2(); if whole { let k = (z.x / z.y) / (b.width() / b.height()); let (ux, uy) = if k > 1. { ((1. - 1. / k) / 2., 0.) } else { (0., (1. - k) / 2.) }; p.add(egui::epaint::RectShape::filled(b, egui::CornerRadius { nw: 2, ne: 2, sw: 0, se: 0 }, tint).with_texture(t.id(), Rect::from_min_max(Pos2::new(ux, uy), Pos2::new(1. - ux, 1. - uy)))); } else { p.image(t.id(), Rect::from_center_size(b.center(), fit(z, b.size() * 0.86, 2.)), Rect::from_min_max(Pos2::ZERO, Pos2::new(1., 1.)), tint); } } else { p.text(b.center(), egui::Align2::CENTER_CENTER, if game { '\u{E774}' } else { '\u{E7B8}' }, egui::FontId::new(44., egui::FontFamily::Name("icon".into())), DIM); }
        let (tag, col) = if game { ("look only", DIM) } else if id.starts_with("wip:") { ("new version, being made", WARM) } else if m["ready"] == false { ("being made", WARM) } else if m["on"] == true { ("on", TEXT) } else { ("off", DIM) }; let g = p.layout_no_wrap(tag.into(), egui::FontId::proportional(11.5), col); let tr = Rect::from_min_size(Pos2::new(r.right() - g.size().x - 22., b.bottom() + 12.), g.size() + Vec2::new(12., 4.)); let own = !game && m["ready"] != false; let tr = if own { Rect::from_min_size(Pos2::new(r.right() - 44., b.bottom() + 12.), Vec2::new(32., 17.)) } else { p.galley(tr.min + Vec2::new(6., 2.), g, col); tr };
        let inner = r.shrink2(Vec2::new(12., 0.)); p.with_clip_rect(Rect::from_min_max(inner.min, Pos2::new(tr.left() - 8., r.bottom()))).text(Pos2::new(inner.left(), b.bottom() + 21.), egui::Align2::LEFT_CENTER, title(&id).replace(" (new version)", ""), egui::FontId::new(13.5, egui::FontFamily::Name("bold".into())), TEXT);
        let about = if work && !self.live.text.is_empty() && self.live.who == who { self.live.text.clone() } else { let t = s(m, "about"); t.split_inclusive(". ").filter(|x| !x.starts_with("Keep it above")).collect() }; let mut j = egui::text::LayoutJob::simple(about, egui::FontId::proportional(12.), if work { ACCENT } else { DIM }, inner.width()); j.wrap.max_rows = 2; let g = p.layout_job(j); p.galley(Pos2::new(inner.left(), b.bottom() + 38.), g, DIM); let n = m["changes"].as_u64().unwrap_or(0); if n > 0 { p.text(Pos2::new(inner.left(), r.bottom() - 13.), egui::Align2::LEFT_CENTER, format!("● {n} {} waiting", if n > 1 { "changes" } else { "change" }), egui::FontId::proportional(11.5), WARM); }
        if own { let on = m["on"] == true; let can = !self.running && !self.mixing; let need: Vec<&str> = list(m, "needs").filter_map(Value::as_str).collect(); let w = ui.interact(tr.expand(5.), ui.scope_id().with(("switch", &id)), Sense::click()).on_hover_text(if self.running { "Close the game first.".into() } else if need.is_empty() { if on { "On. Click to switch it off.".to_string() } else { "Off. Click to switch it on.".into() } } else { format!("{} It needs: {}.", if on { "On." } else { "Off." }, need.join(", ")) });
            let p = ui.painter(); let a = if can { 1. } else { 0.45 }; p.rect(tr, 9, (if on { ACCENT_LOW } else { BACK }).gamma_multiply(a), Stroke::new(1., if w.hovered() && can { DIM } else { LINE }), egui::StrokeKind::Inside); p.circle_filled(Pos2::new(if on { tr.right() - 9. } else { tr.left() + 9. }, tr.center().y), 5.5, (if on { Color32::WHITE } else { DIM }).gamma_multiply(a)); if w.clicked() { if can { self.flip = Some((id.clone(), !on)) } return false }
            if m["newer"] == true { let u = Rect::from_min_size(Pos2::new(r.right() - 74., r.bottom() - 32.), Vec2::new(62., 22.)); p.text(Pos2::new(r.left() + 12., u.center().y), egui::Align2::LEFT_CENTER, if n > 0 { "" } else { "A new version is ready" }, egui::FontId::proportional(11.5), WARM); if ui.new_child(egui::UiBuilder::new().max_rect(u)).add_sized(u.size(), egui::Button::new("Update")).on_hover_text(if can { "Puts the new version in the game" } else { "Close the game first." }).clicked() { if can { self.newer = Some(id.clone()) } return false } } }
        q.clicked()
    }
    fn overlays(&mut self, ctx: &egui::Context) {
        if let Some((t, bad, at)) = self.toast.clone() { let life = if bad { 9. } else { 3.5 }; if at.elapsed().as_secs_f32() > life { self.toast = None } else { ctx.request_repaint_after(Duration::from_millis(300)); let r = egui::Area::new(egui::Id::unique("toast")).anchor(egui::Align2::CENTER_BOTTOM, [0., -44.]).order(egui::Order::Foreground).show(ctx, |ui| egui::Frame::new().fill(HEAD).stroke(Stroke::new(1., if bad { BAD } else { LINE })).corner_radius(3).inner_margin(12).show(ui, |ui| { ui.set_max_width(620.); ui.label(t) })); if r.response.interact(Sense::click()).clicked() { self.toast = None } } }
        let t = now() + self.live.off; if !self.live.shot.is_empty() && t - self.live.shot_t < 90. && self.live.hidden != self.live.shot { let n = self.live.shot.clone(); if let Some((tex, _)) = self.pic("shot", &json!({"name": n})) { let (who, mut go) = (self.live.shot_mod.clone(), None); let to = [format!("wip:{who}"), who.clone()].into_iter().find(|i| self.mods.iter().any(|m| m["id"] == **i) && *i != self.cur);
            egui::Area::new(egui::Id::unique("pip")).anchor(egui::Align2::RIGHT_BOTTOM, [-16., -40.]).order(egui::Order::Foreground).show(ctx, |ui| egui::Frame::new().fill(PANEL).stroke(Stroke::new(1., LINE)).corner_radius(3).inner_margin(8).show(ui, |ui| { ui.set_width(300.); let z = fit(tex.resolution_vec2(), Vec2::new(300., 220.), 2.); if ui.add(egui::Image::new((tex.id(), z)).sense(Sense::click())).on_hover_text("Click to enlarge").clicked() { self.big = Some(n.clone()) } ui.horizontal(|ui| { ui.add(egui::Label::new(small(if self.live.shot_text.is_empty() { "Test picture" } else { &self.live.shot_text })).truncate()); ui.with_layout(Layout::right_to_left(Align::Center), |ui| { if ui.small_button("Hide").clicked() { self.live.hidden = n.clone() } if let Some(m) = &to && ui.small_button("Open").on_hover_text(title(m)).clicked() { go = Some(m.clone()) } }); }); })); if let Some(m) = go { self.pick(&m) } } }
        if let Some(n) = self.big.clone() { let tex = self.pic("shot", &json!({"name": n})); let r = egui::Modal::new(egui::Id::unique("big")).show(ctx, |ui| match tex { Some((t, _)) => { let z = fit(t.resolution_vec2(), ctx.content_rect().size() * 0.88, 2.); ui.add(egui::Image::new((t.id(), z)).sense(Sense::click())).clicked() } None => { ui.spinner(); false } }); if r.inner || r.should_close() { self.big = None } }
        if let Some(a) = &self.asking { let (text, yes) = (a.text.clone(), a.yes.clone()); let r = egui::Modal::new(egui::Id::unique("ask")).show(ctx, |ui| { ui.set_width(340.); ui.label(bold(text).size(13.5)); ui.add_space(12.); ui.horizontal(|ui| { let y = button(ui, '\u{E73E}', &yes, true, true).clicked(); (y, button(ui, '\u{E711}', "Cancel", true, false).clicked()) }).inner }); if r.inner.0 { if let Some(a) = self.asking.take() { (a.then)(self) } } else if r.inner.1 || r.should_close() { self.asking = None } }
    }
}
/// Seconds to add for the clock on the wall.
fn local_offset() -> i64 {
    #[cfg(windows)] { #[repr(C)] struct T([u16; 8]); #[link(name = "kernel32")] unsafe extern "system" { fn GetLocalTime(t: *mut T); fn GetSystemTime(t: *mut T); } let (mut a, mut b) = (T([0; 8]), T([0; 8])); unsafe { GetSystemTime(&mut b); GetLocalTime(&mut a); } let m = |t: &T| t.0[4] as i64 * 60 + t.0[5] as i64; let mut d = m(&a) - m(&b); if d > 840 { d -= 1440 } if d < -720 { d += 1440 } d * 60 }
    #[cfg(not(windows))] { 0 }
}

impl eframe::App for App {
    fn logic(&mut self, ctx: &egui::Context, _: &mut eframe::Frame) {
        while let Ok((id, a)) = self.rx.try_recv() { if let Some(f) = self.wait.remove(&id) { f(self, a) } }
        self.faces_on(); self.watch_build(); if self.check.as_ref().is_none_or(|c| c.live) { self.live_on(); } if Instant::now() > self.game_next { self.game_next = Instant::now() + Duration::from_secs(12); self.ask_side("mods", json!({}), |a, r| if let Ok((q, _)) = r { a.running = q["game"] == true }); }
        if ctx.input(|i| i.modifiers.command && i.key_pressed(Key::S)) && self.page.can_save() && self.ready() { self.save() } if ctx.input(|i| i.viewport().close_requested()) && self.dirty && self.check.is_none() { ctx.send_viewport_cmd(egui::ViewportCommand::CancelClose); self.asking = Some(Ask { text: "Close without saving your change?".into(), yes: "Close".into(), then: Box::new(|a| { a.dirty = false; a.ctx.send_viewport_cmd(egui::ViewportCommand::Close) }) }) }
        check::step(self); ctx.request_repaint_after(Duration::from_millis(500));
    }
    fn ui(&mut self, ui: &mut Ui, _: &mut eframe::Frame) {
        let bar = |c: Color32| egui::Frame::new().fill(c).inner_margin(egui::Margin::symmetric(SIDE as i8, 0)); let panel = egui::Frame::new().fill(PANEL).inner_margin(egui::Margin { left: SIDE as i8, right: SIDE as i8, top: 0, bottom: 4 }); let ctx = ui.ctx().clone();
        egui::Panel::top("tools").exact_size(36.).frame(bar(BAR)).show(ui, |ui| self.toolbar(ui)); egui::Panel::bottom("status").exact_size(22.).frame(bar(PANEL)).show(ui, |ui| self.status(ui));
        if self.cur.is_empty() { egui::CentralPanel::no_frame().frame(egui::Frame::new().fill(BACK)).show(ui, |ui| self.home(ui)); } else {
            let mut page = std::mem::take(&mut self.page); let v = self.visit;
            egui::Panel::bottom("browser").resizable(true).default_size(236.).size_range(110.0..=560.).frame(panel).show(ui, |ui| self.browser(ui)); egui::Panel::left("outliner").resizable(true).default_size(232.).size_range(150.0..=460.).frame(panel).show(ui, |ui| self.outliner(ui));
            egui::Panel::right("details").resizable(true).default_size(344.).size_range(240.0..=620.).frame(panel).show(ui, |ui| self.details(ui, &mut page)); egui::CentralPanel::no_frame().frame(egui::Frame::new().fill(BACK)).show(ui, |ui| self.stage(ui, &mut page));
            if self.visit == v && matches!(self.page, views::Page::Empty) { self.page = page } else { self.forget(&page) }
        }
        if let Some(p) = self.turn.take() { self.set_page(p) } self.overlays(&ctx);
    }
    fn raw_input_hook(&mut self, _: &egui::Context, raw: &mut egui::RawInput) { if let Some(c) = &mut self.check { raw.focused = true; raw.events.clear(); raw.events.extend(c.events.pop_front().unwrap_or_default()); } }
    fn on_exit(&mut self, _: Option<&eframe::glow::Context>) { views::silence(); }
}

/// The sign of the app in the task bar: the same one as at the top left.
fn sign() -> egui::IconData { let n = 64; let mut rgba = Vec::with_capacity(n * n * 4); for y in 0..n { for x in 0..n { let d = (x as f32 - 31.5).abs() + (y as f32 - 31.5).abs(); let c = if d < 8. { TEXT } else if d < 17. { BAR } else { TEXT }; rgba.extend_from_slice(&[c.r(), c.g(), c.b(), ((31. - d).clamp(0., 1.) * 255.) as u8]); } } egui::IconData { rgba, width: n as u32, height: n as u32 } }
/// The kit's folder: from MOD_STUDIO_KIT, or upwards from this program.
fn kit() -> Option<PathBuf> { if let Ok(k) = std::env::var("MOD_STUDIO_KIT") { return Some(k.into()) } let e = std::env::current_exe().ok()?; e.ancestors().find(|p| p.join("lib/studio.py").exists()).map(Into::into) }
fn main() -> eframe::Result {
    let a: Vec<String> = std::env::args().skip(1).collect(); let after = |n: &str| a.iter().position(|x| x == n).and_then(|i| a.get(i + 1)).cloned(); let check = after("--check").map(|d| { let list = a.iter().position(|x| x == "--check").and_then(|i| a.get(i + 2)).expect("--check <folder> <list.txt>"); check::Check::new(d.into(), list.into()) }); let first = after("--open"); let Some(kit) = kit() else { eprintln!("The modkit folder was not found."); std::process::exit(1) };
    let mut v = egui::ViewportBuilder::default().with_title("Mod Studio").with_app_id("mod-studio").with_icon(sign()).with_inner_size([1360., 860.]).with_min_inner_size([900., 560.]); if check.is_some() { v = v.with_position([-9000., 0.]).with_active(false).with_taskbar(false) }
    eframe::run_native("Mod Studio", eframe::NativeOptions { viewport: v, depth_buffer: 24, multisampling: 4, persist_window: false, ..Default::default() }, Box::new(move |cc| Ok(Box::new(App::new(cc, kit, first, check)))))
}
