//! Small things the views share: kinds of content, values that can be edited, texts with the game's own codes, steps.
use serde_json::{Value, json};

/// One kind of content. A new kind: a line here, a list in `entries`, a view in views.rs.
pub struct Kind { pub id: &'static str, pub one: &'static str, pub many: &'static str, pub sign: char }
const fn k(id: &'static str, one: &'static str, many: &'static str, sign: char) -> Kind { Kind { id, one, many, sign } }
pub const KINDS: [Kind; 10] = [
    k("items", "Item", "Items", '\u{E7FC}'), k("models", "3D model", "3D models", '\u{F158}'), k("pictures", "Picture", "Pictures", '\u{E8B9}'), k("screens", "Screen", "Screens", '\u{E7F4}'), k("places", "Place on the map", "Map", '\u{E707}'),
    k("quests", "Quest", "Quests", '\u{E8FD}'), k("texts", "Text", "Texts", '\u{E8D2}'), k("sounds", "Sound", "Sounds", '\u{E767}'), k("notes", "Project file", "Project", '\u{E8B7}'), k("files", "File", "Files", '\u{E8A5}')];
pub fn kind(id: &str) -> &'static Kind { KINDS.iter().find(|k| k.id == id).unwrap_or(&KINDS[9]) }

#[derive(Clone, Debug)]
pub struct Entry { pub kind: &'static str, pub key: String, pub name: String, pub sub: String, pub pic: Option<(&'static str, Value)>, pub model: Option<String>, pub data: Value }

pub fn s(v: &Value, k: &str) -> String { v[k].as_str().unwrap_or("").to_string() }
pub fn list<'a>(v: &'a Value, k: &str) -> impl Iterator<Item = &'a Value> { v[k].as_array().into_iter().flatten() }
pub fn tail(p: &str) -> String { p.rsplit('/').next().unwrap_or(p).to_string() }
pub fn short(n: &str) -> String { n.split('^').next().unwrap_or(n).to_string() }
pub fn use_of(n: &str) -> &'static str { if n.contains("_Alb") { "colour" } else if n.contains("_Nrm") { "bumps" } else if n.contains("_Spm") { "shine" } else if n.contains("_Em") { "glow" } else if n.contains("_Fx") || n.contains("_Ind") { "effect" } else { "picture" } }
pub fn square(at: &Value) -> String { let q = |i: usize| at[i].as_f64().unwrap_or(0.); let c = (((q(0) + 5000.) / 1000.).floor() as i64).clamp(0, 9) as u8; format!("{}-{}", (b'A' + c) as char, ((q(2) + 4000.) / 1000.).floor() as i64 + 1) }

/// Everything in a mod, as entries for the lists and tiles.
pub fn entries(c: &Value, cur: &str) -> Vec<Entry> {
    let mut o = vec![]; let new = cur.starts_with("new:"); let mut add = |kind, key: String, name: String, sub: String, pic, model, data: &Value| o.push(Entry { kind, key, name, sub, pic, model, data: data.clone() });
    for i in list(c, "items") { let ic = s(i, "icon"); add("items", s(i, "id"), s(i, "name"), if i["new"] == true { "new" } else { "changed" }.into(), (!ic.is_empty()).then(|| ("icon", json!({"mod": cur, "file": ic}))), None, i); }
    for m in list(c, "models") { add("models", s(m, "file"), s(m, "name"), format!("{} triangles", m["tris"]), None, Some(s(m, "file")), m); }
    for p in list(c, "pictures") { let n = s(p, "name"); add("pictures", format!("{}|{n}", s(p, "file")), short(&n), format!("{}×{} {}", p["w"], p["h"], use_of(&n)), Some(("png", json!({"mod": cur, "file": p["file"], "name": n}))), None, p); }
    for x in list(c, "screens") { add("screens", s(x, "file"), s(x, "name"), "screen".into(), None, None, x); }
    for p in list(c, "places") { add("places", format!("{}{}", s(p, "file"), p["hash"]), s(p, "name"), square(&p["at"]), None, None, p); }
    for q in list(c, "quests") { add("quests", s(q, "name"), s(q, "title"), format!("{} steps", list(q, "steps").count()), None, None, q); }
    for t in list(c, "texts") { add("texts", s(t, "msg") + &s(t, "label"), s(t, "label"), Coded::new(&s(t, "text")).text.chars().take(22).collect(), None, None, t); }
    for x in list(c, "sounds") { add("sounds", s(x, "file") + &s(x, "name"), s(x, "name"), tail(&s(x, "file")), None, None, x); }
    let own: Vec<String> = list(c, "own").filter_map(|x| x.as_str().map(Into::into)).collect(); let mut work = |n: &String, sub: &str| add("notes", n.clone(), tail(n), sub.into(), Some(("own", json!({"mod": cur, "name": n}))), None, &json!({"own": n}));
    if new { for n in own.iter().take(1) { work(n, "newest picture"); } } for n in own.iter().skip(new as usize).take(300) { work(n, "work picture"); }
    for n in list(c, "blends") { o.push(Entry { kind: "notes", key: n.as_str().unwrap_or("").into(), name: n.as_str().unwrap_or("").into(), sub: "Blender".into(), pic: None, model: None, data: json!({"blend": n}) }); }
    for n in list(c, "notes") { o.push(Entry { kind: "notes", key: n.as_str().unwrap_or("").into(), name: n.as_str().unwrap_or("").into(), sub: "text".into(), pic: None, model: None, data: json!({"note": n}) }); }
    for f in list(c, "files") { let z = f["size"].as_f64().unwrap_or(0.); o.push(Entry { kind: "files", key: s(f, "file"), name: tail(&s(f, "file")), sub: if z > 1048576. { format!("{:.1} MB", z / 1048576.) } else { format!("{:.0} KB", (z / 1024.).ceil()) }, pic: None, model: None, data: f.clone() }); }
    o.sort_by_key(|e| (KINDS.iter().position(|k| k.id == e.kind), if e.kind == "notes" { if e.data["blend"].is_string() { 0 } else if e.data["note"].is_string() { 1 } else { 2 } } else { 0 })); o
}

/// The game's control codes inside a text become ‹1›, ‹2› ... so that they survive editing.
#[derive(Clone, Default)]
pub struct Coded { pub text: String, marks: Vec<String> }
impl Coded {
    pub fn new(t: &str) -> Self {
        let u: Vec<u16> = t.encode_utf16().collect(); let (mut o, mut marks, mut i) = (String::new(), vec![], 0); let mut run: Vec<u16> = vec![];
        let flush = |run: &mut Vec<u16>, o: &mut String| { o.push_str(&String::from_utf16_lossy(run)); run.clear(); };
        while i < u.len() {
            let n = match u[i] { 14 => 4 + (u.get(i + 3).copied().unwrap_or(0) >> 1) as usize, 15 => 3, c if c < 32 && c != 10 => 1, _ => 0 };
            if n == 0 { run.push(u[i]); i += 1; } else { flush(&mut run, &mut o); let e = (i + n).min(u.len()); marks.push(String::from_utf16_lossy(&u[i..e])); o.push_str(&format!("‹{}›", marks.len())); i = e; }
        }
        flush(&mut run, &mut o); Self { text: o, marks }
    }
    pub fn back(&self, now: &str) -> String { let mut o = now.replace('\r', ""); for (i, m) in self.marks.iter().enumerate() { o = o.replace(&format!("‹{}›", i + 1), m); } o }
    pub fn has_codes(&self) -> bool { !self.marks.is_empty() }
}

/// A value that can be edited, and where it belongs.
#[derive(Clone)]
pub enum Edit { Yes(bool), Num(f64, bool), Row(Vec<f64>), Words(String) }
impl Edit {
    pub fn new(v: &Value) -> Option<Self> { Some(match v { Value::Bool(b) => Self::Yes(*b), Value::Number(n) => Self::Num(n.as_f64()?, !n.is_f64()), Value::String(t) => Self::Words(t.clone()), Value::Array(a) if !a.is_empty() && a.len() < 5 && a.iter().all(Value::is_number) => Self::Row(a.iter().filter_map(Value::as_f64).collect()), _ => return None }) }
    pub fn value(&self) -> Value { match self { Self::Yes(b) => json!(b), Self::Num(n, whole) => if *whole { json!(n.round() as i64) } else { json!(n) }, Self::Row(r) => json!(r), Self::Words(t) => json!(t) } }
    pub fn same(&self, o: &Self) -> bool { let near = |a: f64, b: f64| (a - b).abs() < 5e-5_f64.max(a.abs() * 1e-7); match (self, o) { (Self::Yes(a), Self::Yes(b)) => a == b, (Self::Num(a, _), Self::Num(b, _)) => near(*a, *b), (Self::Row(a), Self::Row(b)) => a.iter().zip(b).all(|(x, y)| near(*x, *y)), (Self::Words(a), Self::Words(b)) => a == b, _ => false } }
}
pub struct Field { pub title: String, pub was: Edit, pub now: Edit, pub at: Vec<Value>, pub turn: bool }
impl Field {
    pub fn new(title: &str, v: &Value, at: Vec<Value>) -> Option<Self> { let e = Edit::new(v)?; Some(Self { title: title.into(), was: e.clone(), now: e, at, turn: title.contains("turn") || title.contains("Rot") }) }
    pub fn steps(&self, o: &mut Vec<Value>) { if !self.now.same(&self.was) { for a in &self.at { o.push(json!({"do": "json", "file": a[0], "path": a[1], "value": self.now.value()})); } } }
    pub fn show(&mut self, ui: &mut egui::Ui, on: bool) -> bool {
        let t = self.turn; crate::look::prop(ui, &self.title.clone(), |ui| match &mut self.now {
            Edit::Yes(b) => ui.add_enabled(on, egui::Checkbox::without_text(b)).changed(),
            Edit::Num(n, whole) => { let mut v = [*n]; let r = ui.add(crate::look::Axes { v: &mut v, step: if *whole { 0.25 } else { (n.abs() * 0.01).clamp(0.002, 1.) }, on }); if *whole { v[0] = v[0].round() } let c = r.changed() || v[0] != *n; *n = v[0]; c }
            Edit::Row(r) => { let old = r.clone(); ui.add(crate::look::Axes { v: r, step: if t { 0.5 } else { 0.005 }, on }); *r != old }
            Edit::Words(w) => ui.add_enabled(on, egui::TextEdit::singleline(w).desired_width(f32::INFINITY)).changed(),
        })
    }
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test] fn codes_survive() { let t = "Hi \u{e}\u{0}\u{3}\u{2}\u{ffff}there\u{f}\u{1}\u{2} end\n2"; let c = Coded::new(t); assert_eq!(c.text, "Hi ‹1›there‹2› end\n2"); assert_eq!(c.back(&c.text), t); assert_eq!(c.back("‹2›x"), "\u{f}\u{1}\u{2}x"); }
    #[test] fn numbers_keep_their_kind() { let f = |v: Value| Edit::new(&v).unwrap().value(); assert_eq!(f(json!(5)), json!(5)); assert_eq!(f(json!(0.5)), json!(0.5)); assert_eq!(f(json!([1.0, 2.0, 3.0])), json!([1.0, 2.0, 3.0])); assert!(Edit::new(&json!({"a": 1})).is_none()); }
    #[test] fn only_changes_become_steps() { let mut f = Field::new("Attack", &json!(5), vec![json!(["a.txt", ["x"]]), json!(["b.txt", ["y"]])]).unwrap(); let mut o = vec![]; f.steps(&mut o); assert!(o.is_empty()); f.now = Edit::Num(9., true); f.steps(&mut o); assert_eq!(o.len(), 2); assert_eq!(o[1]["value"], json!(9)); }
    #[test] fn map_squares() { assert_eq!(square(&json!([0.0, 0.0, 0.0])), "F-5"); assert_eq!(square(&json!([-4999.0, 0.0, -3999.0])), "A-1"); }
}
