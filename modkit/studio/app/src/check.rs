//! Runs the window from a list of commands, off the screen and without sound, and takes pictures of it: `mod-studio --check <folder> <list.txt>`.
//! One command per line, each one waits until everything is loaded: `open <mod>` · `show <kind> <number or part of the name>` · `shot <name>` · `click x y` · `drag x y x y` · `wheel x y n` · `type <text>` · `key <name>` · `save` · `live` (follow what an AI does) · `state` · `expect <part of the state line>` · `undo [all]` · `wait <seconds>` · `size w h`
use crate::App; use egui::{Event, Key, Modifiers, PointerButton, Pos2, Vec2}; use std::{collections::VecDeque, io::Write, path::PathBuf, sync::{Arc, Mutex}, time::{Duration, Instant}};

type Shot = Arc<Mutex<Option<Arc<egui::ColorImage>>>>;
pub struct Check { out: PathBuf, todo: VecDeque<String>, pub events: VecDeque<Vec<Event>>, calm: u32, shot: Option<(Shot, PathBuf)>, log: std::fs::File, last: Instant, until: Instant, pub live: bool }
impl Check {
    pub fn new(out: PathBuf, list: PathBuf) -> Self { let _ = std::fs::create_dir_all(&out); let log = std::fs::File::create(out.join("check.txt")).expect("check.txt"); let t = std::fs::read_to_string(&list).expect("the list of commands"); Self { out, todo: t.lines().map(|l| l.trim().to_string()).filter(|l| !l.is_empty() && !l.starts_with('#')).collect(), events: VecDeque::new(), calm: 0, shot: None, log, last: Instant::now(), until: Instant::now(), live: false } }
    fn say(&mut self, t: &str) { let _ = writeln!(self.log, "{t}"); let _ = self.log.flush(); }
}
pub fn step(a: &mut App) {
    let Some(mut c) = a.check.take() else { return }; a.ctx.request_repaint();
    if let Some((s, p)) = &c.shot { let got = s.lock().unwrap().take(); if let Some(im) = got { let px: Vec<u8> = im.pixels().iter().flat_map(|c| [c.r(), c.g(), c.b(), 255]).collect(); let _ = image::RgbaImage::from_raw(im.width() as u32, im.height() as u32, px).unwrap().save(p); c.shot = None; c.last = Instant::now(); } else if c.last.elapsed() > Duration::from_secs(20) { c.say("FAIL no picture came"); c.shot = None } a.check = Some(c); return }
    if !c.events.is_empty() || Instant::now() < c.until || (a.busy() && !c.live) || a.building() || a.page.view().is_some_and(|v| v.loading()) { if c.last.elapsed() > Duration::from_secs(60) { c.say("FAIL still not ready after 60 s"); std::process::exit(1) } c.calm = 0; a.check = Some(c); return }
    c.calm += 1; if c.calm < 5 { a.check = Some(c); return } c.calm = 0; c.last = Instant::now();
    let Some(l) = c.todo.pop_front() else { c.say("finished"); a.dirty = false; a.check = Some(c); a.ctx.send_viewport_cmd(egui::ViewportCommand::Close); return };
    let (w, r) = l.split_once(' ').unwrap_or((&l, "")); let n: Vec<f32> = r.split_whitespace().filter_map(|x| x.parse().ok()).collect(); let at = |i: usize| Pos2::new(n.get(i).copied().unwrap_or(0.), n.get(i + 1).copied().unwrap_or(0.)); let press = |p, on| Event::PointerButton { pos: p, button: PointerButton::Primary, pressed: on, modifiers: Modifiers::NONE }; let r = r.to_string();
    match w {
        "open" => { a.dirty = false; if r.is_empty() { a.go_home() } else { a.pick(&r) } }
        "show" => { let (k, x) = r.split_once(' ').unwrap_or((&r, "0")); let l: Vec<_> = a.all.iter().chain(a.found.iter().flatten()).filter(|e| e.kind == k).cloned().collect(); let e = match x.parse::<usize>() { Ok(i) => l.get(i), Err(_) => l.iter().find(|e| e.name.contains(x) || e.key.contains(x)) }.cloned(); match e { Some(e) => a.show(&e), None => c.say(&format!("FAIL nothing to show for: {l}", l = r)) } }
        "shot" => { let s: Shot = Arc::default(); let t = s.clone(); a.ctx.request_screenshot(move |im| *t.lock().unwrap() = Some(im)); c.shot = Some((s, c.out.join(format!("{r}.png")))); }
        "click" => { c.events.extend([vec![Event::PointerMoved(at(0))], vec![press(at(0), true)], vec![press(at(0), false)], vec![Event::PointerGone]]); }
        "drag" => { c.events.push_back(vec![Event::PointerMoved(at(0))]); c.events.push_back(vec![press(at(0), true)]); for i in 1..=8 { c.events.push_back(vec![Event::PointerMoved(at(0) + (at(2) - at(0)) * (i as f32 / 8.))]); } c.events.push_back(vec![press(at(2), false)]); c.events.push_back(vec![Event::PointerGone]); }
        "wheel" => c.events.extend([vec![Event::PointerMoved(at(0))], vec![Event::MouseWheel { unit: egui::MouseWheelUnit::Line, delta: Vec2::new(0., n.get(2).copied().unwrap_or(1.)), phase: egui::TouchPhase::Move, source: egui::MouseWheelSource::Unknown, modifiers: Modifiers::NONE }]]),
        "type" => c.events.push_back(vec![Event::Text(r)]),
        "key" => { let (m, k) = match r.strip_prefix("ctrl+") { Some(k) => (Modifiers::COMMAND | Modifiers::CTRL, k), None => (Modifiers::NONE, r.as_str()) }; if let Some(k) = Key::from_name(k) { for p in [true, false] { c.events.push_back(vec![Event::Key { key: k, physical_key: None, pressed: p, repeat: false, modifiers: m }]) } } else { c.say(&format!("FAIL no such key: {k}")) } }
        "save" => a.save(), "live" => c.live = true, "wait" => c.until = Instant::now() + Duration::from_secs_f32(n.first().copied().unwrap_or(1.)),
        "size" => a.ctx.send_viewport_cmd(egui::ViewportCommand::InnerSize(at(0).to_vec2())),
        "expect" => { let t = a.told(); let ok = t.contains(&r); c.say(&format!("{} {r}{}", if ok { "pass" } else { "FAIL" }, if ok { String::new() } else { format!("   in: {t}") })) }
        "undo" => a.undo(r == "all"), "state" => { let t = a.told(); c.say(&t) } _ => c.say(&format!("FAIL unknown command: {w}")),
    }
    a.check = Some(c);
}
