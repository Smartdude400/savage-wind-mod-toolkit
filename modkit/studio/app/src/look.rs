//! Colours, letters and small building blocks. Change the look here.
use egui::{Color32, CornerRadius, FontData, FontDefinitions, FontFamily, FontId, Response, RichText, Stroke, TextStyle, Ui, Vec2, Widget};
use std::sync::Arc;

// Plain greys like the Unity editor, and one quiet blue only for what is chosen or matters.
pub const BAR: Color32 = Color32::from_gray(0x1e);
pub const STRIP: Color32 = Color32::from_gray(0x28);
pub const BACK: Color32 = Color32::from_gray(0x2a);
pub const PANEL: Color32 = Color32::from_gray(0x38);
pub const HEAD: Color32 = Color32::from_gray(0x3f);
pub const VIEW: Color32 = Color32::from_gray(0x46);
pub const HOVER: Color32 = Color32::from_gray(0x45);
pub const RAISED: Color32 = Color32::from_gray(0x52);
pub const LINE: Color32 = Color32::from_gray(0x20);
pub const EDGE: Color32 = Color32::from_gray(0x2e);
pub const TEXT: Color32 = Color32::from_gray(0xd2);
pub const DIM: Color32 = Color32::from_gray(0x9c);
pub const ICON: Color32 = Color32::from_gray(0xb4);
pub const ACCENT: Color32 = Color32::from_rgb(112, 160, 208);
pub const ACCENT_LOW: Color32 = Color32::from_rgb(44, 93, 135);
pub const WARM: Color32 = Color32::from_rgb(210, 172, 98);
pub const BAD: Color32 = Color32::from_rgb(217, 112, 104);
/// The empty edge left and right in the panels. Tabs, headings and chosen rows are drawn across it.
pub const SIDE: f32 = 10.;

pub fn setup(ctx: &egui::Context) {
    let mut f = FontDefinitions::default(); let w = std::env::var("WINDIR").unwrap_or("C:/Windows".into());
    let mut add = |n: &str, file: &str| match std::fs::read(format!("{w}/Fonts/{file}")) { Ok(b) => { f.font_data.insert(n.into(), Arc::new(FontData::from_owned(b))); true } Err(_) => false };
    let (ui, bold, sign, icon, code) = (add("ui", "segoeui.ttf"), add("bold", "seguisb.ttf"), add("sign", "seguisym.ttf"), add("icon", "segmdl2.ttf"), add("code", "consola.ttf"));
    let base = f.families[&FontFamily::Proportional].clone(); let chain = |first: Option<&str>| { let mut v: Vec<String> = first.map(Into::into).into_iter().collect(); if ui { v.push("ui".into()) } if sign { v.push("sign".into()) } v.extend(base.clone()); v };
    f.families.insert(FontFamily::Proportional, chain(None)); f.families.insert(FontFamily::Name("bold".into()), chain(bold.then_some("bold"))); f.families.insert(FontFamily::Name("icon".into()), chain(icon.then_some("icon")));
    let mut m = f.families[&FontFamily::Monospace].clone(); if code { m.insert(0, "code".into()) } if sign { m.push("sign".into()) } f.families.insert(FontFamily::Monospace, m); ctx.set_fonts(f);
    ctx.set_theme(egui::Theme::Dark);
    ctx.all_styles_mut(|s| {
        s.text_styles = [(TextStyle::Small, 11.5), (TextStyle::Body, 12.5), (TextStyle::Button, 12.5), (TextStyle::Heading, 16.)].map(|(t, z)| (t, FontId::proportional(z))).into_iter().chain([(TextStyle::Monospace, FontId::monospace(12.))]).collect();
        s.spacing.item_spacing = Vec2::new(6., 4.); s.spacing.button_padding = Vec2::new(8., 3.); s.spacing.interact_size.y = 22.; s.interaction.selectable_labels = true;
        let v = &mut s.visuals; v.dark_mode = true; v.panel_fill = PANEL; v.window_fill = PANEL; v.extreme_bg_color = BACK; v.faint_bg_color = HEAD; v.window_corner_radius = CornerRadius::same(3); v.menu_corner_radius = CornerRadius::same(3); v.override_text_color = Some(TEXT); v.selection.bg_fill = ACCENT_LOW; v.selection.stroke = Stroke::new(1., Color32::WHITE); v.window_stroke = Stroke::new(1., LINE); v.hyperlink_color = ACCENT;
        for (x, fill, line) in [(&mut v.widgets.noninteractive, PANEL, LINE), (&mut v.widgets.inactive, RAISED, EDGE), (&mut v.widgets.hovered, Color32::from_gray(0x62), EDGE), (&mut v.widgets.active, ACCENT_LOW, EDGE), (&mut v.widgets.open, RAISED, EDGE)] { x.bg_fill = fill; x.weak_bg_fill = fill; x.bg_stroke = Stroke::new(1., line); x.corner_radius = CornerRadius::same(3); x.expansion = 0.; }
    });
}

pub fn bold(t: impl Into<String>) -> RichText { RichText::new(t).family(FontFamily::Name("bold".into())) }
pub fn dim(t: impl Into<String>) -> RichText { RichText::new(t).color(DIM) }
pub fn small(t: impl Into<String>) -> RichText { RichText::new(t).color(DIM).size(11.5) }
pub fn icon(c: char, col: Color32, size: f32) -> RichText { RichText::new(c.to_string()).family(FontFamily::Name("icon".into())).size(size).color(col) }

/// A button with a sign in front of its words.
pub fn button(ui: &mut Ui, sign: char, words: &str, on: bool, main: bool) -> Response {
    let col = if main && on { Color32::WHITE } else { TEXT }; let mut j = egui::text::LayoutJob::default();
    j.append(&sign.to_string(), 0., egui::TextFormat { font_id: FontId::new(13., FontFamily::Name("icon".into())), color: col, valign: egui::Align::Center, ..Default::default() });
    if !words.is_empty() { j.append(words, 7., egui::TextFormat { font_id: FontId::proportional(12.5), color: col, valign: egui::Align::Center, ..Default::default() }); }
    let mut b = egui::Button::new(j); if main && on { b = b.fill(ACCENT_LOW) } ui.add_enabled(on, b)
}

/// A painter that may also use the empty edge of the panel.
fn wide(ui: &Ui) -> egui::Painter { ui.painter().with_clip_rect(ui.clip_rect().expand2(Vec2::new(SIDE, 0.))) }
/// The background of a row, from edge to edge.
pub fn across(ui: &Ui, r: egui::Rect, col: Color32) { wide(ui).rect_filled(r.expand2(Vec2::new(SIDE, 0.)), 0, col); }
/// The tabs at the top of a panel; `side` is its empty edge. Says which one was clicked.
pub fn tabs(ui: &mut Ui, names: &[&str], on: usize, side: f32) -> Option<usize> {
    let (r, _) = ui.allocate_exact_size(Vec2::new(ui.available_width(), 24.), egui::Sense::hover()); let p = wide(ui); let all = r.expand2(Vec2::new(side, 0.)); p.rect_filled(all, 0, STRIP); let (mut x, mut hit) = (all.left(), None);
    for (i, n) in names.iter().enumerate() {
        let g = p.layout_no_wrap(n.to_string(), FontId::proportional(12.), if i == on { TEXT } else { DIM }); let t = egui::Rect::from_min_size(egui::pos2(x, r.top()), Vec2::new(g.size().x + 22., r.height())); let q = ui.interact(t, ui.scope_id().with(("tab", i)), egui::Sense::click());
        if i == on { p.rect_filled(t, 0, PANEL); if names.len() > 1 { p.rect_filled(egui::Rect::from_min_size(t.min, Vec2::new(t.width(), 2.)), 0, ACCENT_LOW); } } else if q.hovered() { p.rect_filled(t, 0, EDGE); }
        p.galley(egui::pos2(x + 11., t.center().y - g.size().y / 2.), g, TEXT); if q.clicked() { hit = Some(i) } x = t.right() + 1.;
    }
    hit
}
/// A folding group in Details, with a heading from edge to edge.
pub fn section(ui: &mut Ui, title: &str, open: bool, body: impl FnOnce(&mut Ui)) {
    let mut st = egui::collapsing_header::CollapsingState::load_with_default_open(ui.ctx(), ui.make_persistent_id(("section", title)), open);
    let (r, q) = ui.allocate_exact_size(Vec2::new(ui.available_width(), 23.), egui::Sense::click()); if q.clicked() { st.toggle(ui) }
    let all = r.expand2(Vec2::new(SIDE, 0.)); let p = wide(ui); p.rect_filled(all, 0, if q.hovered() { HOVER } else { HEAD }); p.hline(all.x_range(), all.top(), Stroke::new(1., LINE)); if !st.is_open() { p.hline(all.x_range(), all.bottom(), Stroke::new(1., LINE)); }
    let c = egui::pos2(r.left() + 3., r.center().y); let v = if st.is_open() { [(-4., -2.), (4., -2.), (0., 3.)] } else { [(-2., -4.), (3., 0.), (-2., 4.)] }; p.add(egui::Shape::convex_polygon(v.map(|(x, y)| c + Vec2::new(x, y)).to_vec(), DIM, Stroke::NONE));
    p.text(egui::pos2(r.left() + 14., r.center().y), egui::Align2::LEFT_CENTER, title, FontId::new(12.5, FontFamily::Name("bold".into())), TEXT);
    st.show_body_unindented(ui, |ui| { ui.add_space(3.); body(ui); ui.add_space(7.); });
}
/// One line: a name on the left, something to change on the right.
pub fn prop<R>(ui: &mut Ui, name: &str, body: impl FnOnce(&mut Ui) -> R) -> R {
    ui.horizontal(|ui| { let w = (ui.available_width() * 0.36).clamp(70., 150.); ui.allocate_ui_with_layout(Vec2::new(w, 22.), egui::Layout::left_to_right(egui::Align::Center), |ui| { ui.set_width(w); ui.add(egui::Label::new(dim(name)).truncate()).on_hover_text(name); }); body(ui) }).inner
}
pub fn note(ui: &mut Ui, t: &str) { ui.add(egui::Label::new(small(t)).wrap()); }

/// A number without needless zeros.
pub fn plain(n: f64) -> String { let t = format!("{n:.4}"); let t = t.trim_end_matches('0').trim_end_matches('.'); if t == "-0" { "0".into() } else { t.into() } }
/// A long name that keeps its beginning and its end.
pub fn squeeze(t: &str, most: usize) -> String { let c: Vec<char> = t.chars().collect(); if c.len() <= most { return t.into() } let a = most / 2 - 1; c[..a].iter().chain(&['…']).chain(&c[c.len() - (most - a - 1)..]).collect() }
/// Numbers side by side, with X, Y, Z in front when there are several. Drag them or type.
pub struct Axes<'a> { pub v: &'a mut [f64], pub step: f64, pub on: bool }
impl Widget for Axes<'_> {
    fn ui(self, ui: &mut Ui) -> Response {
        let n = self.v.len().max(1); let sign = if n > 1 { 14. } else { 0. }; let w = ((ui.available_width() - 6. * (n as f32 - 1.)) / n as f32 - sign).clamp(34., 130.); let mut r: Option<Response> = None;
        ui.horizontal(|ui| { ui.spacing_mut().item_spacing.x = 0.; ui.visuals_mut().widgets.inactive.weak_bg_fill = BACK; ui.visuals_mut().widgets.hovered.weak_bg_fill = STRIP; for (i, x) in self.v.iter_mut().enumerate() {
            if i > 0 { ui.add_space(6.); } if n > 1 { let (b, _) = ui.allocate_exact_size(Vec2::new(sign, 22.), egui::Sense::hover()); ui.painter().text(b.left_center(), egui::Align2::LEFT_CENTER, ["X", "Y", "Z"][i.min(2)], FontId::proportional(11.5), DIM); }
            let q = ui.add_enabled_ui(self.on, |ui| ui.add_sized([w, 22.], egui::DragValue::new(x).speed(self.step).max_decimals(4).custom_formatter(|n, _| plain(n)))).inner;
            r = Some(match r.take() { Some(o) => o | q, None => q });
        } });
        r.unwrap_or_else(|| ui.label(""))
    }
}
/// The checkerboard behind see-through pictures.
pub fn checks(p: &egui::Painter, r: egui::Rect) {
    p.rect_filled(r, 0, Color32::from_gray(38)); let s = 10.; let (nx, ny) = ((r.width() / s).ceil() as i32, (r.height() / s).ceil() as i32); if nx * ny > 12000 { return }
    for y in 0..ny { for x in 0..nx { if (x + y) % 2 == 0 { p.rect_filled(egui::Rect::from_min_size(r.min + Vec2::new(x as f32 * s, y as f32 * s), Vec2::splat(s)).intersect(r), 0, Color32::from_gray(52)); } } }
}
/// The largest size of a picture that fits.
pub fn fit(size: Vec2, room: Vec2, most: f32) -> Vec2 { size * (room.x / size.x.max(1.)).min(room.y / size.y.max(1.)).min(most) }
/// The longest form of a name that fits into a width.
pub fn squeeze_to(p: &egui::Painter, t: &str, size: f32, wide: f32) -> String { let mut n = t.chars().count(); loop { let s = squeeze(t, n); if n <= 6 || p.layout_no_wrap(s.clone(), FontId::proportional(size), TEXT).size().x <= wide { return s } n -= 1 } }
