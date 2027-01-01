//! The engine: `studio/worker.py`, started without a window. One question at a time, answered on a thread of its own so that the window never waits.
use serde_json::{Value, json};
use std::{io::{Read, Write}, path::{Path, PathBuf}, process::{Child, Command, Stdio}, sync::mpsc::{Receiver, Sender, channel}, thread};

pub type Answer = Result<(Value, Vec<u8>), String>;
pub struct Worker { ask: Sender<(u64, String, Value)> }

impl Worker {
    pub fn start(kit: &Path, ctx: egui::Context, back: Sender<(u64, Answer)>) -> Self {
        let (ask, todo) = channel(); let py = kit.join("studio/worker.py");
        thread::spawn(move || run(py, todo, back, ctx)); Self { ask }
    }
    pub fn ask(&self, id: u64, what: &str, args: Value) { let _ = self.ask.send((id, what.into(), args)); }
}

fn open(py: &PathBuf) -> Result<Child, String> {
    let mut c = Command::new("python"); c.arg("-u").arg(py).stdin(Stdio::piped()).stdout(Stdio::piped()).stderr(Stdio::null()).env("PYTHONUTF8", "1");
    #[cfg(windows)] { use std::os::windows::process::CommandExt; c.creation_flags(0x0800_0000); }
    c.spawn().map_err(|e| format!("Python could not be started: {e}"))
}

fn part(o: &mut impl Read) -> std::io::Result<Vec<u8>> { let mut n = [0; 4]; o.read_exact(&mut n)?; let mut b = vec![0; u32::from_le_bytes(n) as usize]; o.read_exact(&mut b)?; Ok(b) }

fn talk(c: &mut Child, line: &str) -> std::io::Result<(Vec<u8>, Vec<u8>)> {
    let i = c.stdin.as_mut().unwrap(); i.write_all(line.as_bytes())?; i.write_all(b"\n")?; i.flush()?; let o = c.stdout.as_mut().unwrap(); Ok((part(o)?, part(o)?))
}

fn run(py: PathBuf, todo: Receiver<(u64, String, Value)>, back: Sender<(u64, Answer)>, ctx: egui::Context) {
    let mut child: Option<Child> = None;
    while let Ok((id, what, args)) = todo.recv() {
        if child.is_none() { match open(&py) { Ok(c) => child = Some(c), Err(e) => { let _ = back.send((id, Err(e))); ctx.request_repaint(); continue } } }
        let line = json!({"id": id, "do": what, "args": args}).to_string();
        let a = match talk(child.as_mut().unwrap(), &line) {
            Ok((h, b)) => match serde_json::from_slice::<Value>(&h) {
                Ok(mut v) => match v.get("error").and_then(Value::as_str) { Some(e) => Err(e.to_string()), None => Ok((v["ok"].take(), b)) },
                Err(e) => Err(format!("The engine gave an answer that cannot be read: {e}")),
            },
            Err(e) => { if let Some(mut c) = child.take() { let _ = c.kill(); let _ = c.wait(); } Err(format!("The engine stopped ({e}). studio/studio.log shows why; it starts again by itself.")) }
        };
        if back.send((id, a)).is_err() { break } ctx.request_repaint();
    }
}
