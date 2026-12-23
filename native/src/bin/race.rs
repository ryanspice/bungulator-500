#![cfg_attr(target_os = "windows", windows_subsystem = "windows")]
use gpui::{prelude::*, *};
use serde_json::Value;
use std::{
    sync::{Arc, Mutex},
    time::Duration,
};
use tungstenite::client::IntoClientRequest;
const FINISH: f32 = 1750.;
const GOLD: u32 = 0xffc943;
const INK: u32 = 0x170d30;
const MINT: u32 = 0x5effdf;
const PINK: u32 = 0xff466b;
const WHITE: u32 = 0xfff4d6;
const TWITCH: u32 = 0x9a5cff;
const YOUTUBE: u32 = 0xff3b3b;
const KICK: u32 = 0x53fc18;
type Feed = Arc<Mutex<Arc<Value>>>;
fn receive(feed: Feed) {
    let port = std::env::var("ORBIT_LOCAL_PORT")
        .ok()
        .and_then(|v| v.parse::<u16>().ok())
        .unwrap_or(8766);
    let address = format!("127.0.0.1:{port}");
    loop {
        let mut req = format!("ws://{address}/live")
            .into_client_request()
            .unwrap();
        req.headers_mut()
            .insert("Origin", format!("http://{address}").parse().unwrap());
        if let Ok(stream) = std::net::TcpStream::connect(&address) {
            let _ = stream.set_read_timeout(Some(Duration::from_secs(4)));
            if let Ok((mut ws, _)) = tungstenite::client(req, stream) {
                while let Ok(msg) = ws.read() {
                    if let tungstenite::Message::Text(body) = msg {
                        if let Ok(frame) = serde_json::from_str::<Value>(&body) {
                            if frame[5].is_array() && frame[6].is_object() {
                                *feed.lock().unwrap() = Arc::new(frame);
                            }
                        }
                    }
                }
            }
        }
        *feed.lock().unwrap() = Arc::new(Value::Null);
        std::thread::sleep(Duration::from_secs(1));
    }
}
fn n(v: &Value) -> f32 {
    v.as_f64().unwrap_or_default() as f32
}
fn txt(v: &Value) -> &str {
    v.as_str().unwrap_or("")
}
struct Course(Vec<(f32, f32)>);
impl Course {
    fn offset(&self, s: f32) -> (f32, f32) {
        let t = ((s - 15.) / 48.).max(0.);
        let i = t as usize;
        let Some(pair) = self.0.get(i..i + 2) else {
            return (0., 0.);
        };
        let t = t.fract();
        let u = t * t * (3. - 2. * t);
        let (a, b) = (pair[0], pair[1]);
        (a.0 + (b.0 - a.0) * u, a.1 + (b.1 - a.1) * u)
    }
    fn bend(&self, s: f32) -> f32 {
        10. * (s * 0.045).sin() + 3. * (s * 0.084).sin() + self.offset(s).0
    }
    fn hill(&self, s: f32) -> f32 {
        2.8 * (s * 0.057).sin() + 1.6 * (s * 0.107 + 0.4).sin() + self.offset(s).1
    }
    fn bank(&self, s: f32) -> f32 {
        0.19 * (s * 0.045).sin() + 0.07 * (s * 0.084).sin() + 0.012 * self.offset(s).0
    }
}
#[derive(Clone, Copy)]
struct P(f32, f32, f32);
#[derive(Clone, Copy)]
struct Avatar {
    skin: usize,
    initial: char,
    ring: u32,
}
// Tiny 3x5 pixel font for avatar initials.
fn glyph_rows(ch: char) -> [u8; 5] {
    match ch.to_ascii_uppercase() {
        'A' => [0b010, 0b101, 0b111, 0b101, 0b101],
        'B' => [0b110, 0b101, 0b110, 0b101, 0b110],
        'C' => [0b011, 0b100, 0b100, 0b100, 0b011],
        'D' => [0b110, 0b101, 0b101, 0b101, 0b110],
        'E' => [0b111, 0b100, 0b110, 0b100, 0b111],
        'F' => [0b111, 0b100, 0b110, 0b100, 0b100],
        'G' => [0b011, 0b100, 0b101, 0b101, 0b011],
        'H' => [0b101, 0b101, 0b111, 0b101, 0b101],
        'I' => [0b111, 0b010, 0b010, 0b010, 0b111],
        'J' => [0b001, 0b001, 0b001, 0b101, 0b010],
        'K' => [0b101, 0b101, 0b110, 0b101, 0b101],
        'L' => [0b100, 0b100, 0b100, 0b100, 0b111],
        'M' => [0b101, 0b111, 0b111, 0b101, 0b101],
        'N' => [0b101, 0b111, 0b111, 0b111, 0b101],
        'O' => [0b010, 0b101, 0b101, 0b101, 0b010],
        'P' => [0b110, 0b101, 0b110, 0b100, 0b100],
        'Q' => [0b010, 0b101, 0b101, 0b111, 0b011],
        'R' => [0b110, 0b101, 0b110, 0b101, 0b101],
        'S' => [0b011, 0b100, 0b010, 0b001, 0b110],
        'T' => [0b111, 0b010, 0b010, 0b010, 0b010],
        'U' => [0b101, 0b101, 0b101, 0b101, 0b111],
        'V' => [0b101, 0b101, 0b101, 0b101, 0b010],
        'W' => [0b101, 0b101, 0b111, 0b111, 0b101],
        'X' => [0b101, 0b101, 0b010, 0b101, 0b101],
        'Y' => [0b101, 0b101, 0b010, 0b010, 0b010],
        'Z' => [0b111, 0b001, 0b010, 0b100, 0b111],
        '0' => [0b111, 0b101, 0b101, 0b101, 0b111],
        '1' => [0b010, 0b110, 0b010, 0b010, 0b111],
        '2' => [0b110, 0b001, 0b010, 0b100, 0b111],
        '3' => [0b110, 0b001, 0b010, 0b001, 0b110],
        '4' => [0b101, 0b101, 0b111, 0b001, 0b001],
        '5' => [0b111, 0b100, 0b110, 0b001, 0b110],
        '6' => [0b011, 0b100, 0b111, 0b101, 0b111],
        '7' => [0b111, 0b001, 0b010, 0b010, 0b010],
        '8' => [0b010, 0b101, 0b010, 0b101, 0b010],
        '9' => [0b111, 0b101, 0b111, 0b001, 0b110],
        _ => [0b111, 0b001, 0b010, 0b000, 0b010],
    }
}
struct Cam {
    course: Course,
    w: f32,
    h: f32,
    x: f32,
    y: f32,
    z: f32,
    cy: f32,
    sy: f32,
    cp: f32,
    sp: f32,
    f: f32,
    mode: usize,
    s: f32,
}
impl Cam {
    fn new(d: &Value, w: f32, h: f32) -> Self {
        let course = Course(
            d[6]["route"]
                .as_array()
                .into_iter()
                .flatten()
                .map(|v| (n(&v[0]), n(&v[1])))
                .collect(),
        );
        let s = n(&d[5][0][3]);
        let t = n(&d[1]);
        let choice = n(&d[6]["show"]["camera"]) as usize;
        // Endless loop races never switch to the finish camera.
        let looping = d[6]["show"]["loop"] == true;
        let mode = match txt(&d[0]) {
            "Racing" if (1..=6).contains(&choice) => choice,
            "Winner" => 4,
            "Racing" if !looping && FINISH - s < 25. => 4,
            "Racing" => [1, 5, 3, 6, 2][(t / 3.65) as usize % 5],
            _ => 0,
        };
        let sweep = if choice == 0 {
            (std::f32::consts::PI * (t % 3.65) / 3.65).cos()
        } else {
            0.
        };
        let (back, side, high, ahead) = [
            (21., 8., 7.8, 2.),
            (15., 1.4, 5.6, 3.),
            (22., -8. + 3. * sweep, 15., 2.),
            (13. + 4. * sweep, 11., 7. + 2. * sweep, 1.),
            (16., -6., 6., 5.),
            (30., -25., 16., 1.),
            (4., 1., 26., 1.),
        ][mode];
        let (mut x, mut y, mut z) = (
            course.bend(s - back) + side,
            course.hill(s) * 0.74 + course.hill(s - back) * 0.26 + high,
            s - back,
        );
        if mode == 5 {
            let anchor = s + (1.825 - t % 3.65) * 15.;
            x = course.bend(anchor) - 38.;
            y = course.hill(anchor) + 22.;
            z = anchor - 26.;
        }
        let dx = course.bend(s) * 0.6 + course.bend(s + ahead) * 0.4 - x;
        let dz = s + ahead - z;
        let (sy, cy) = dx.atan2(dz).sin_cos();
        let (sp, cp) = (course.hill(s + ahead) - y).atan2(dx.hypot(dz)).sin_cos();
        Self {
            course,
            w,
            h,
            x,
            y,
            z,
            cy,
            sy,
            cp,
            sp,
            f: (w * 0.87).min(h * 1.12),
            mode,
            s,
        }
    }
    fn at(&self, s: f32, x: f32, h: f32) -> P {
        let a = self.course.bend(s) + x - self.x;
        let b = self.course.hill(s) + self.course.bank(s) * x + h - self.y;
        let d = s - self.z;
        let depth = a * self.sy + d * self.cy;
        let k = self.f / (depth * self.cp + b * self.sp).max(0.25);
        P(
            self.w * 0.5 + (a * self.cy - d * self.sy) * k,
            self.h * 0.48 - (b * self.cp - depth * self.sp) * k,
            k,
        )
    }
}
// Quantize every world primitive to a single virtual console grid.
// Coalesce horizontal runs so GPUI paints only the final visible pixels.
struct Paint {
    w: f32,
    h: f32,
    pixels: Vec<u32>,
    depth: Vec<f32>,
    layer: f32,
    prop: bool,
    racers: Vec<P>,
    fade_tree: bool,
}
impl Paint {
    fn rect(&mut self, x: f32, y: f32, w: f32, h: f32, color: u32) {
        let a = x.round().max(0.) as usize;
        let b = (x.round() + w.round().max(1.)).min(self.w) as usize;
        if b <= a {
            return;
        }
        for j in
            (y.round().max(0.) as usize)..((y.round() + h.round().max(1.)).min(self.h) as usize)
        {
            let off = j * self.w as usize;
            if self.prop {
                for i in off + a..off + b {
                    // Ordered transparency keeps the original console palette intact.
                    if self.fade_tree && ((i - off) % 2 != 0 || j % 2 != 0) {
                        continue;
                    }
                    if self.layer >= self.depth[i] {
                        self.pixels[i] = color;
                        self.depth[i] = self.layer;
                    }
                }
            } else {
                self.pixels[off + a..off + b].fill(color);
                if self.layer > 0. {
                    self.depth[off + a..off + b].fill(self.layer);
                }
            }
        }
    }
    fn disk(&mut self, x: f32, y: f32, r: f32, color: u32) {
        let r = r.round().clamp(1., 120.) as i32;
        for j in -r..=r {
            let a = (((r * r - j * j) as f32).sqrt()).round();
            self.rect(x - a, y + j as f32, 2. * a + 1., 1., color)
        }
    }
    fn patch(&mut self, points: [P; 4], color: u32) {
        let top = points
            .iter()
            .map(|v| v.1)
            .fold(self.h, f32::min)
            .max(0.)
            .floor() as i32;
        let bottom = points
            .iter()
            .map(|v| v.1)
            .fold(0., f32::max)
            .min(self.h)
            .ceil() as i32;
        for j in top..bottom {
            let y = j as f32 + 0.5;
            let (mut l, mut r) = (self.w, 0f32);
            for i in 0..4 {
                let (a, b) = (points[i], points[(i + 1) % 4]);
                if (a.1 > y) != (b.1 > y) {
                    let x = a.0 + (y - a.1) * (b.0 - a.0) / (b.1 - a.1);
                    l = l.min(x);
                    r = r.max(x);
                }
            }
            if r > l {
                self.rect(l, j as f32, r.round() - l.round(), 1., color)
            }
        }
    }
    fn present(&self, win: &mut Window, w: f32, h: f32) {
        // One textured quad for the whole pixel buffer. Emitting a quad per
        // colour run (the old path) meant tens of thousands of scene entries
        // per frame and capped the feed at ~7 fps.
        let mut bytes = vec![0u8; self.w as usize * self.h as usize * 4];
        for (i, c) in self.pixels.iter().enumerate() {
            // Atlas texture is BGRA-ordered.
            let o = i * 4;
            bytes[o] = (c & 255) as u8;
            bytes[o + 1] = (c >> 8 & 255) as u8;
            bytes[o + 2] = (c >> 16 & 255) as u8;
            bytes[o + 3] = 255;
        }
        let buf = image::RgbaImage::from_raw(self.w as u32, self.h as u32, bytes).unwrap();
        let img = Arc::new(gpui::RenderImage::new(smallvec::SmallVec::from_buf([
            image::Frame::new(buf),
        ])));
        let _ = win.paint_image(
            Bounds::new(point(px(0.), px(0.)), size(px(w), px(h))),
            Corners::default(),
            img.clone(),
            0,
            false,
        );
        // Atlas eviction: retire the image from two frames ago so the sprite
        // atlas holds a handful of tiles instead of one per frame forever.
        thread_local! {
            static RING: std::cell::RefCell<Vec<Arc<gpui::RenderImage>>> =
                const { std::cell::RefCell::new(Vec::new()) };
        }
        RING.with(|ring| {
            let mut ring = ring.borrow_mut();
            ring.push(img);
            while ring.len() > 2 {
                let old = ring.remove(0);
                let _ = win.drop_image(old);
            }
        });
    }
    fn stage(&mut self, color: usize, beat: usize) {
        let (cx, h) = (self.w / 2., self.h);
        let x = cx - h * 0.12;
        for j in 0..self.h as usize {
            let t = j as f32 / h;
            self.rect(
                0.,
                j as f32,
                self.w,
                1.,
                [0x150d30, 0x281448, 0x391859, 0x612166, 0x912959, 0xf05162]
                    [((t * 9.) as usize).min(5)],
            );
            for sign in [-1., 1.] {
                let offset = h * (0.33 - t * 0.56);
                self.rect(
                    cx + sign * offset - h * t * 0.15,
                    j as f32,
                    h * t * 0.3,
                    1.,
                    if t < 0.35 { 0x552663 } else { 0xbe3963 },
                );
            }
        }
        for i in 0..(self.w / 8.) as usize + 1 {
            for j in 0..2 {
                self.rect(
                    i as f32 * 8.,
                    h * 0.52 + j as f32 * 8.,
                    8.,
                    8.,
                    if (i + j) % 2 == 0 { WHITE } else { INK },
                );
            }
        }
        for i in 0..65 {
            self.rect(
                (i * 79 % 997) as f32 / 997. * self.w,
                ((i * 47 + beat * 3) % 157) as f32 / 157. * h * 0.52,
                2.,
                4.,
                [MINT, GOLD, WHITE, 0xff3676][i % 4],
            );
        }
        self.rect(0., h * 0.52 + 16., self.w, h, INK);
        for j in 0..6 {
            self.rect(0., h * (0.65 + j as f32 * 0.065), self.w, 1., 0x402054);
        }
        for (y, w, c) in [
            (0.49, 0.14, GOLD),
            (0.51, 0.14, 0xff7937),
            (0.53, 0.12, 0x772645),
            (0.60, 0.16, GOLD),
        ] {
            self.rect(x - w * h, h * y, 2. * w * h, h * (0.62 - y), c);
        }
        self.rect(x - 2., h * 0.538, 5., h * 0.053, WHITE);
        self.rect(x - 5., h * 0.548, 4., 3., WHITE);
        self.rect(x - 6., h * 0.585, 13., 2., WHITE);
        self.marble(P(x, h * 0.49, h * 0.25), 0., color, false, None, beat as f32 * 0.12);
        for i in -2i32..=2 {
            let a = x + i as f32 * 6.;
            self.rect(a - 3., h * 0.205, 6., 6., GOLD);
            if i % 2 == 0 {
                self.rect(a - 2., h * 0.205 - 6., 4., 7., GOLD);
                self.disk(a, h * 0.205 - 7., 2., WHITE);
            }
        }
    }
    fn mascot(&mut self, mood: &str, beat: usize, travel: f32) {
        static ART: std::sync::OnceLock<Value> = std::sync::OnceLock::new();
        let art =
            ART.get_or_init(|| serde_json::from_str(include_str!("../../../meanut.json")).unwrap());
        let scale = 1. + (self.h * 0.49 / 76. - 1.) * travel;
        let left = 3. + (self.w * 0.5 + self.h * 0.04 - 3.) * travel;
        let top = 3. + (self.h * 0.08 - 3.) * travel;
        let frames = &art["poses"][mood];
        let pose = &frames[beat % frames.as_array().unwrap().len()];
        for (y, row) in pose.as_array().unwrap().iter().enumerate() {
            for (x, ch) in txt(row).chars().enumerate() {
                let index = ch.to_digit(16).unwrap() as usize;
                if index != 0 {
                    self.rect(
                        left + x as f32 * scale,
                        top + y as f32 * scale,
                        scale,
                        scale,
                        art["palette"][index].as_u64().unwrap() as u32,
                    )
                }
            }
        }
    }
    fn palm(&mut self, x: f32, y: f32, h: f32) {
        let mut pieces = Vec::with_capacity(100);
        let mut part = |x, y, w, h, col| pieces.push((x, y, w, h, col));
        let u = h / 24.;
        for i in 0..19 {
            let j = i as f32;
            part(
                x + j * u * 0.11,
                y - j * u,
                2. * u,
                1.2 * u,
                if i % 2 == 0 { 0x65204d } else { INK },
            )
        }
        for dir in [-1., 1.] {
            for l in 0..3 {
                for i in 0..10 {
                    let t = i as f32 / 10.;
                    let a = l as f32;
                    let xx = x + 2. * u + dir * h * t * (0.58 - 0.1 * a);
                    let yy = y - 18. * u + h * ((0.7 - 0.24 * a) * t * t - 0.52 * t - a * 0.075);
                    part(xx, yy, 2. * u, 2.8 * u, [0x211442, 0x055769, 0x10a390][l]);
                    if l == 2 {
                        part(xx, yy, 2. * u, 0.6 * u, MINT)
                    }
                }
            }
        }
        self.fade_tree = self.racers.iter().any(|&P(a, b, k)| {
            let radius = k * 0.55 + 2.;
            self.layer > k
                && (a - x).abs() < h + radius
                && (b - y).abs() < 1.2 * h + radius
                && pieces.iter().any(|&(l, t, w, h, _)| {
                    (a - a.clamp(l, l + w)).hypot(b - b.clamp(t, t + h)) < radius
                })
        });
        for (l, t, w, h, col) in pieces {
            self.rect(l, t, w, h, col)
        }
        self.fade_tree = false;
    }
    fn sky(&mut self, cam: &Cam, theme: &str) {
        let (w, h) = (self.w, self.h);
        let night = (0.32..0.68).contains(&(cam.s / FINISH));
        let sky = match theme {
            "Lagoon" => [0x0c1145, 0x17276b, 0x165b98, 0x1a9aaf, 0x52edca],
            "Candy" => [0x240e44, 0x752174, 0xe84398, 0xff72b7, 0xffae93],
            _ if night => [0x100c32, 0x201652, 0x372588, 0x495ed3, 0x73bffe],
            _ => [0x321450, 0x722263, 0xc63567, 0xff624e, 0xffaf47],
        };
        for (i, col) in sky.into_iter().enumerate() {
            self.rect(0., h * i as f32 * 0.082, w, h * 0.083 + 1., col)
        }
        let sun = w * (0.58 - cam.sy * 0.25);
        let r = h * 0.132;
        for i in -35..35 {
            let f = i as f32 / 35.;
            let a = (1. - f * f).sqrt() * r;
            if i < 0 || i % 5 != 0 {
                self.rect(
                    sun - a,
                    h * 0.21 + f * r,
                    2. * a,
                    r / 35. + 1.,
                    if night {
                        MINT
                    } else if i < 0 {
                        WHITE
                    } else {
                        GOLD
                    },
                )
            }
        }
        for i in 0..55 {
            self.rect(
                ((i * 317) as f32 - cam.sy * 140.).rem_euclid(w),
                ((i * i * 37) % 115) as f32 * h / 650.,
                2.,
                2.,
                WHITE,
            )
        }
        let u = (h / 260.).max(0.6);
        for i in -2..(w / (8. * u)) as i32 + 3 {
            let x = i as f32 * 8. * u - (cam.sy * 128. * u) % (8. * u);
            let b = h * (0.04 + 0.116 * (i as f32 * 14.32).sin().abs());
            self.rect(x, h * 0.4 - b, 7. * u, b + 2., INK);
            for j in 1..(b / (5. * u)) as i32 {
                self.rect(
                    x + u,
                    h * 0.4 - b + j as f32 * 5. * u,
                    3. * u,
                    u,
                    if j % 2 == 0 { PINK } else { GOLD },
                )
            }
        }
        self.rect(0., h * 0.4, w, h, 0x282054);
        for i in 0..92 {
            let a = i as f32;
            let y = h * (0.4 + 0.6 * (a / 92.).powi(2));
            self.rect(0., y, w, u * 0.64, 0x59418d);
            self.rect(
                sun + a * (a * 43.).sin() * u,
                y,
                a * u,
                u,
                if night { MINT } else { 0xec7985 },
            )
        }
    }
    fn banana(&mut self, x: f32, y: f32, k: f32) {
        for i in -4..5 {
            let a = i as f32;
            self.disk(x + k * a / 4., y - k * a * a / 17., k * 0.34, INK);
            self.disk(x + k * a / 4., y - k * a * a / 17., k * 0.24, GOLD)
        }
    }
    fn scenery(&mut self, cam: &Cam, z: i32, d: &Value, lobby: bool) {
        let s = z as f32;
        // Starting grid: clip distant track-level buildings and palm bases crowding the horizon.
        if lobby && s - cam.s > 105. {
            return;
        }
        for side in [-1., 1.] {
            if z >= 32 && z % 32 == 0 {
                let P(x, y, k) = cam.at(s, side * 14., 0.);
                self.layer = k;
                if k < self.h * 0.28 && x > -9. * k && x < self.w + 9. * k {
                    if (z / 32 + cam.course.offset(s).1.round() as i32).rem_euclid(3) == 0 {
                        for (i, col) in [0x064161, 0x109c8a, 0xffae44, WHITE]
                            .into_iter()
                            .enumerate()
                        {
                            let a = 8. - i as f32;
                            self.rect(
                                x - a * k,
                                y - i as f32 * k * 0.35,
                                2. * a * k,
                                k * 0.53,
                                col,
                            )
                        }
                        self.palm(x, y - k, k * 8.)
                    } else {
                        let h = k * (7. + (s * 0.74).sin().abs() * 6.);
                        self.rect(x - 2. * k, y - h, 4. * k, h, INK);
                        self.rect(x - 2. * k, y - h, 4. * k, 0.28 * k, PINK);
                        for j in 1..8 {
                            for m in 0..3 {
                                self.rect(
                                    x + k * (m as f32 - 1.4),
                                    y - h * j as f32 / 8.,
                                    0.6 * k,
                                    0.36 * k,
                                    if j % 3 == 0 { GOLD } else { MINT },
                                )
                            }
                        }
                    }
                }
            }
            if z % 18 == 0 && z > 0 {
                let P(x, y, k) = cam.at(s, side * 8.8, 0.);
                self.layer = k;
                if x > -k * 5. && x < self.w + k * 5. && k < self.h * 0.21 {
                    self.palm(x, y, k * 8.)
                }
            }
        }
        if z % 240 == 72 && s - cam.s < 68. && s - cam.s > -12. {
            let e = &d[6]["specials"][z.to_string()];
            if txt(&e[0]) != "banana" {
                return;
            }
            let P(x, y, k) = cam.at(s, n(&e[2]) * 7.5, 0.);
            self.layer = k;
            let v = y - 3.7 * k;
            self.palm(x, y, 5. * k);
            for sign in [-1., 1.] {
                self.disk(x + sign * k, v, k * 0.49, 0x752451)
            }
            self.disk(x, v, k, INK);
            self.disk(x, v, k * 0.8, 0xfeb66a);
            self.rect(
                x - k,
                v - k * 0.8,
                k * 2.,
                k * 0.41,
                if z % 480 == 72 { PINK } else { MINT },
            );
            for sign in [-1., 1.] {
                self.disk(x + sign * k * 0.34, v, k * 0.14, INK)
            }
            self.rect(x - k * 0.25, v + k * 0.4, k * 0.5, k * 0.12, INK);
            let q = ((cam.s - s + 39.) / 27.).clamp(0., 1.);
            let P(a, b, _) = cam.at(s, n(&e[1]), 0.);
            if q < 1. {
                self.banana(
                    x + (a - x) * q,
                    v + (b - v) * q - 12. * q * (1. - q) * k,
                    k * 0.53,
                )
            }
        }
    }
    fn road(&mut self, cam: &Cam, z: i32, d: &Value) {
        let s = z as f32;
        let P(x, y, k) = cam.at(s, 0., 0.);
        if k > cam.f / 1.2 || x < -k * 9. || x > self.w + 9. * k || y > self.h + 6. * k {
            return;
        }
        let pt = |x, h| cam.at(s, x, h);
        let strip = |x: f32, w: f32| {
            [
                pt(x, 0.),
                pt(x + w, 0.),
                cam.at(s + 1., x + w, 0.),
                cam.at(s + 1., x, 0.),
            ]
        };
        let far = (s - cam.s).abs() > 115.;
        self.patch(
            strip(-6.5, 13.),
            if far {
                0x645279
            } else if z.rem_euclid(4) < 2 {
                0x40365c
            } else {
                0x4b4167
            },
        );
        for side in [-6.5, 5.5] {
            self.patch(
                strip(side, 1.),
                if z.rem_euclid(4) < 2 { PINK } else { WHITE },
            )
        }
        if [438, 875, 1313].contains(&z) {
            for i in 0..16 {
                self.patch(
                    strip(-5.5 + i as f32 * 0.6875, 0.69),
                    if i % 2 == 0 { MINT } else { WHITE },
                );
            }
        }
        if far {
            return;
        }
        for side in [-1., 1.] {
            self.patch(strip(if side < 0. { -5.5 } else { 5.32 }, 0.18), GOLD);
            if z % 4 == 0 {
                self.patch(strip(side * 2., 0.13), 0xb8accf)
            }
            if z % 16 == 0 {
                let P(x, y, k) = pt(side * 6.3, 0.);
                self.rect(x - k * 0.1, y - k, 0.2 * k, k, INK);
                self.rect(x - k * 0.15, y - k, k * 0.32, k * 0.34, GOLD)
            }
            if s > FINISH * 0.33 && s < FINISH * 0.66 && z % 24 == 0 && s > cam.s - 6. {
                let x = side * 6.4;
                let a = side * 3.6;
                let col = if side > 0. { MINT } else { PINK };
                self.patch(
                    [pt(x, 0.), pt(x, 4.5), pt(x + 0.2, 4.5), pt(x + 0.2, 0.)],
                    col,
                );
                self.patch([pt(x, 4.5), pt(a, 7.), pt(a, 7.28), pt(x, 4.78)], col);
            }
        }
        if [0, 1, 1750, 1751].contains(&z) {
            for i in 0..16 {
                self.patch(
                    strip(-5.5 + i as f32 * 0.6875, 0.69),
                    if (i + z) % 2 == 0 { WHITE } else { INK },
                )
            }
        }
        if s > 0. && s < FINISH {
            if z % 120 == 40 {
                for a in [-3., 0., 3.] {
                    self.patch(
                        [
                            pt(a - 1., 0.),
                            cam.at(s + 0.9, a, 0.),
                            pt(a + 1., 0.),
                            cam.at(s + 0.4, a, 0.),
                        ],
                        MINT,
                    )
                }
            }
            if z % 240 == 80 {
                self.patch(strip(-2., 4.), 0x923065);
                for i in 0..8 {
                    self.patch(strip(-2. + 0.5 * i as f32, 0.28), PINK)
                }
            }
            if z % 40 == 20 {
                let P(x, y, k) = pt(n(&d[3][(z / 40) as usize]), 0.);
                self.rect(x - k, y - k, k * 2., k, INK);
                self.rect(x - k * 0.9, y - k * 0.9, k * 1.8, k * 0.8, PINK);
                self.rect(x - k, y - k * 0.7, k * 2., k * 0.24, GOLD);
                self.rect(x - k * 0.7, y - k, k * 1.4, k * 0.19, WHITE);
            }
            if z % 240 == 72 || z % 240 == 168 || z % 96 == 48 {
                let event = &d[6]["specials"][z.to_string()];
                let lane = n(&event[1]);
                match txt(&event[0]) {
                    "coin" => {
                        let P(x, y, k) = pt(lane, 0.8);
                        let r = (k * 0.49).max(1.);
                        self.disk(x, y, r + 1., INK);
                        self.disk(x, y, r, GOLD);
                        self.disk(x, y, r * 0.70, 0xcc5c19);
                        self.disk(x, y, r * 0.53, GOLD);
                        self.rect(x - r * 0.2, y - r * 0.45, r * 0.33, r * 0.9, WHITE);
                    }
                    "banana" if cam.s >= s - 12. => {
                        let P(x, y, k) = pt(lane, 0.);
                        self.banana(x, y - k * 0.14, k * 0.8)
                    }
                    "jump" => {
                        for (a, b, col) in [(-2., 2., PINK), (-1.42, 1.42, MINT)] {
                            self.patch(
                                [
                                    pt(lane + a, 1.),
                                    pt(lane + b, 1.),
                                    cam.at(s - 2., lane + b, 0.),
                                    cam.at(s - 2., lane + a, 0.),
                                ],
                                col,
                            )
                        }
                    }
                    _ => (),
                }
            }
        }
        if (z == 12 || z == 1750 || z > 0 && z < 1712 && z % 300 == 0) && s > cam.s - 1. {
            for a in [-6., 6.] {
                self.patch(
                    [pt(a, 0.), pt(a + 0.33, 0.), pt(a + 0.33, 5.8), pt(a, 5.8)],
                    PINK,
                )
            }
            self.patch(
                [pt(-6., 4.7), pt(6.33, 4.7), pt(6.33, 6.), pt(-6., 6.)],
                INK,
            );
            for i in 0..24 {
                let a = -6. + i as f32 * 0.5;
                let h = 4.8 + (i % 2) as f32 * 0.5;
                self.patch(
                    [
                        pt(a, h),
                        pt(a + 0.5, h),
                        pt(a + 0.5, h + 0.5),
                        pt(a, h + 0.5),
                    ],
                    if z == 1750 { WHITE } else { MINT },
                )
            }
        }
    }
    fn glyph(&mut self, ch: char, x: f32, y: f32, size: f32, col: u32) {
        let rows = glyph_rows(ch);
        let px = (size / 5.).max(1.);
        let left = x - px * 1.5;
        let top = y - px * 2.5;
        for pass in 0..2 {
            let (col, shift) = if pass == 0 { (INK, px * 0.55) } else { (col, 0.) };
            for (j, bits) in rows.iter().enumerate() {
                for i in 0..3 {
                    if bits & (4 >> i) != 0 {
                        self.rect(
                            left + i as f32 * px + shift,
                            top + j as f32 * px + shift,
                            px.ceil(),
                            px.ceil(),
                            col,
                        );
                    }
                }
            }
        }
    }
    fn marble(&mut self, p: P, h: f32, color: usize, hit: bool, avatar: Option<Avatar>, spin: f32) {
        let P(x, y, k) = p;
        if k > self.h || x < -k || x > self.w + k || y > self.h + 5. * k {
            return;
        }
        let r = (k * 0.52).max(1.);
        let (dark, mid, lit) = [
            (0x522195, 0xaa70ff, 0xe8caff),
            (0x921441, 0xff355a, 0xffb377),
            (0x025456, 0x07ce92, 0xabff92),
            (0x8b3819, 0xff9436, 0xffef72),
            (0x113093, 0x3495ff, 0xb8edff),
        ][color % 5];
        self.rect(x - r, y - r * 0.2, r * 2., r * 0.44, INK);
        let y = y - r - h * k;
        self.disk(x, y, r + 1., INK);
        if let Some(av) = avatar {
            // Avatar mode: platform-coloured ring, a persistent pattern and the racer's initial.
            // The highlight, swirl and mark clusters orbit so every skin visibly spins.
            let (sc, ss) = (spin.cos(), spin.sin());
            let rot = |a: f32, b: f32| (x + r * (a * sc - b * ss), y + r * (a * ss + b * sc));
            self.disk(x, y, r, av.ring);
            self.disk(x, y, r * 0.82, dark);
            self.disk(x, y, r * 0.70, mid);
            let (hx, hy) = rot(-0.2, -0.3);
            self.disk(hx, hy, r * 0.33, lit);
            match av.skin % 6 {
                0 => {
                    for j in -1..=1 {
                        self.rect(
                            x - r * 0.62,
                            y + j as f32 * r * 0.34 - r * 0.08,
                            r * 1.24,
                            r * 0.16,
                            lit,
                        )
                    }
                }
                1 => {
                    self.rect(x - r * 0.66, y - r * 0.66, r * 0.62, r * 0.62, lit);
                    self.rect(x + r * 0.04, y + r * 0.04, r * 0.62, r * 0.62, lit);
                }
                2 => {
                    for (a, b) in [(-0.12, -0.58), (-0.58, -0.1), (0.36, -0.1), (-0.12, 0.36)] {
                        let (mx, my) = rot(a + 0.12, b + 0.12);
                        self.rect(mx - r * 0.12, my - r * 0.12, r * 0.24, r * 0.24, WHITE)
                    }
                }
                3 => {
                    for (a, b) in [(-0.5, -0.2), (-0.26, 0.04), (-0.02, -0.2)] {
                        let (mx, my) = rot(a + 0.12, b + 0.12);
                        self.rect(mx - r * 0.12, my - r * 0.12, r * 0.24, r * 0.24, lit)
                    }
                }
                4 => {
                    for j in -6i32..=6 {
                        let w = (6 - j.abs()) as f32 * r * 0.13;
                        self.rect(x - w, y + j as f32 * r * 0.13, w * 2., r * 0.14, lit)
                    }
                    self.disk(x, y, r * 0.32, dark);
                }
                _ => {
                    for (a, b) in [(-0.3, -0.28), (0.3, -0.28), (0., 0.34)] {
                        let (mx, my) = rot(a, b);
                        self.disk(mx, my, r * 0.2, WHITE);
                    }
                }
            }
            let (wx, wy) = rot(0.42, 0.12);
            self.disk(wx, wy, r * 0.15, dark);
            if r >= 5. {
                self.glyph(av.initial, x, y, r * 0.95, WHITE);
            }
        } else {
            // Rolling glass: the highlight cluster and a swirl mark orbit the
            // marble so its spin reads even on solid colours.
            let (sc, ss) = (spin.cos(), spin.sin());
            let rot = |a: f32, b: f32| (x + r * (a * sc - b * ss), y + r * (a * ss + b * sc));
            self.disk(x, y, r, dark);
            self.disk(x - r * 0.1, y - r * 0.17, r * 0.81, mid);
            let (lx, ly) = rot(-0.2, -0.36);
            self.disk(lx, ly, r * 0.5, lit);
            let (gx, gy) = rot(-0.46, -0.62);
            self.rect(gx, gy, r * 0.43, r * 0.26, WHITE);
            let (wx, wy) = rot(0.4, 0.12);
            self.disk(wx, wy, r * 0.17, dark);
        }
        if hit {
            for i in 0..10 {
                let a = i as f32 * 2.4;
                self.rect(
                    x + a.cos() * r * 1.75,
                    y + a.sin() * r * 1.75,
                    r * 0.2,
                    r * 0.2,
                    GOLD,
                )
            }
        }
    }
    fn draw(&mut self, cam: &Cam, d: &Value) {
        self.sky(cam, txt(&d[6]["show"]["theme"]));
        let avatars = d[6]["show"]["avatars"] == true;
        let lobby = txt(&d[0]) == "Lobby";
        let reach = if matches!(cam.mode, 2 | 5 | 6) {
            300
        } else {
            200
        };
        let center = cam.s.floor() as i32;
        let order = |i: i32| center + if cam.cy < 0. { i } else { -i };

        // All bridge walls go behind the asphalt, even on a reverse pan.
        for i in -115..=115 {
            let z = order(i) as f32;
            if cam.at(z, 0., 0.).2 > cam.f / 1.2 {
                continue;
            }
            for x in [-6.5, 6.5] {
                let pts = [
                    cam.at(z, x, 0.),
                    cam.at(z, x, -3.),
                    cam.at(z + 1., x, -3.),
                    cam.at(z + 1., x, 0.),
                ];
                if pts.iter().all(|p| p.2 < cam.f) {
                    self.patch(
                        pts,
                        if (z as i32) % 4 == 0 {
                            0x865485
                        } else {
                            0x433157
                        },
                    )
                }
            }
        }
        let mut bins = vec![Vec::new(); (2 * reach + 1) as usize];
        if let Some(rows) = d[5].as_array() {
            for (i, row) in rows.iter().enumerate() {
                let (x, z, h) = position(i, row, cam.mode == 0);
                let avatar = if avatars {
                    Some(Avatar {
                        skin: n(&row[12]) as usize,
                        initial: txt(&row[0]).chars().next().unwrap_or('?'),
                        ring: match txt(&row[1]) {
                            "Twitch" => TWITCH,
                            "YouTube" => YOUTUBE,
                            "Kick" => KICK,
                            _ => MINT,
                        },
                    })
                } else {
                    None
                };
                if d[6]["show"]["effects"] == true
                    && d[0] == "Racing"
                    && row[11].as_f64().is_some()
                    && n(&d[1]) - n(&row[11]) < 0.55
                {
                    for j in (1..=2).rev() {
                        let t = j as f32;
                        let back = z - t * 0.87;
                        if let Some(list) =
                            bins.get_mut((back.floor() as i32 - center + reach) as usize)
                        {
                            list.push((
                                cam.at(back, x - n(&row[5]) * t * 0.05, 0.),
                                h,
                                n(&row[8]) as usize / 72,
                                false,
                                j,
                                None,
                                back * 0.45,
                                ));
                        }
                    }
                }
                let bin = z.floor() as i32 - center + reach;
                if let Some(list) = bins.get_mut(bin as usize) {
                    list.push((
                        cam.at(z, x, 0.),
                        h,
                        n(&row[8]) as usize / 72,
                        d[6]["show"]["effects"] == true && n(&d[1]) - n(&row[9]) < 0.36,
                        0,
                        avatar,
                        z * 0.45,
                    ))
                }
            }
        }
        for i in -reach..=reach {
            let z = order(i);
            self.layer = cam.at(z as f32, 0., 0.).2;
            self.road(cam, z, d);
            for &(p, h, color, hit, ghost, avatar, spin) in &bins[(z - center + reach) as usize] {
                self.layer = p.2;
                if ghost == 0 {
                    self.marble(p, h, color, hit, avatar, spin)
                } else {
                    let P(x, y, k) = p;
                    if k > self.h || k < 1. {
                        continue;
                    }
                    let r = k * 0.52 * (1. - ghost as f32 * 0.22);
                    let cy = y - k * (h + 0.52);
                    let tint = [0xaa70ff, 0xff355a, 0x07ce92, 0xff9436, 0x3495ff][color % 5];
                    let alpha = 74 - ghost as u32 * 18;
                    let mix = |bg: u32, fg: u32| {
                        let channel = |shift: u32| {
                            (((bg >> shift) & 255) * (100 - alpha) + ((fg >> shift) & 255) * alpha)
                                / 100
                        };
                        (channel(16) << 16) | (channel(8) << 8) | channel(0)
                    };
                    let radius = r.ceil() as i32;
                    for dy in -radius..=radius {
                        for dx in -radius..=radius {
                            let (a, b) = (x.round() as i32 + dx, cy.round() as i32 + dy);
                            if a < 0 || b < 0 || a >= self.w as i32 || b >= self.h as i32 {
                                continue;
                            }
                            let (u, v) = (dx as f32 / r, dy as f32 / r);
                            if u * u + v * v > 1. {
                                continue;
                            }
                            let col = if (u + 0.28).hypot(v + 0.4) < 0.3 {
                                WHITE
                            } else if (u + 0.12).hypot(v + 0.16) < 0.82 {
                                tint
                            } else {
                                mix(INK, tint)
                            };
                            let px = &mut self.pixels[b as usize * self.w as usize + a as usize];
                            *px = mix(*px, col);
                        }
                    }
                }
            }
        }
        for bin in &bins {
            for &(P(x, y, k), alt, _, _, ghost, _, _) in bin {
                let cy = y - k * (alt + 0.52);
                if ghost == 0
                    && k > 0.8
                    && k < self.h
                    && x >= -k
                    && x < self.w + k
                    && cy >= -k
                    && cy < self.h + k
                {
                    self.racers.push(P(x, cy, k));
                }
            }
        }
        self.prop = true;
        for i in -reach..=reach {
            self.scenery(cam, order(i), d, lobby)
        }
        self.prop = false;
        self.layer = 0.;
    }
}
fn position(i: usize, row: &Value, lobby: bool) -> (f32, f32, f32) {
    if lobby {
        (
            (i % 6) as f32 * 1.68 - 4.2,
            if i < 24 {
                -((i / 6) as f32) * 1.65
            } else {
                2. + ((i - 24) / 6) as f32 * 1.4
            },
            0.,
        )
    } else {
        (n(&row[2]), n(&row[3]), n(&row[4]))
    }
}
struct RaceView(Feed, std::time::Instant, String, f32);
fn badge(s: String, x: f32, y: f32, sz: f32, col: u32) -> Div {
    div()
        .absolute()
        .left(px(x))
        .top(px(y))
        .bg(rgb(INK))
        .text_color(rgb(col))
        .text_size(px(sz))
        .px_2()
        .py_1()
        .whitespace_nowrap()
        .child(s)
}
impl Render for RaceView {
    fn render(&mut self, window: &mut Window, _cx: &mut Context<Self>) -> impl IntoElement {
        let frame = self.0.lock().unwrap().clone();
        let d = frame.as_ref();
        let size = window.viewport_size();
        let (w, h) = (
            f32::from(size.width).max(1.),
            f32::from(size.height).max(1.),
        );
        let cam = Cam::new(d, w, h);
        let scene = frame.clone();
        let now = self.1.elapsed().as_secs_f32();
        let leader = format!("{}:{}", txt(&d[0]), txt(&d[5][0][0]));
        if self.2 != leader {
            self.2 = leader;
            self.3 = now
        }
        let alert = txt(&d[6]["alert"]);
        // Between reactions Meanut cycles her idle actions: dance, wave, cheer, stretch.
        let idle = ["dance", "wave", "cheer", "stretch"];
        let idle_mood = idle[((now / 3.6) as usize) % idle.len()];
        let mood = match txt(&d[0]) {
            "Winner" => "win",
            "Racing" if !alert.is_empty() => "shock",
            "Racing" if n(&d[5][0][4]) > 0.8 || now - self.3 < 0.6 => "jump",
            "Racing" if n(&d[5][0][3]) - n(&d[5][1][3]) < 4. => "race",
            _ => idle_mood,
        };
        // Victory routine: 5 s orbiting the winner on track, then the podium
        // pops up and Meanut slides to centre over the next second.
        let victory = n(&d[6]["victory"]);
        let beat = if mood == "win" {
            ((now - self.3) * 10.) as usize
        } else {
            (now * 7.) as usize
        };
        let mut root = div()
            .relative()
            .size_full()
            .overflow_hidden()
            .bg(rgb(INK))
            .font_family("Consolas")
            .child(
                canvas(
                    |_, _, _| (),
                    move |bounds, _, win, _| {
                        let (w, h) = (f32::from(bounds.size.width), f32::from(bounds.size.height));
                        if w < 1. || h < 1. {
                            return;
                        }
                        let scale = (h / 270.).max(w / 640.).max(1.);
                        let (gw, gh) = ((w / scale).round().max(1.), (h / scale).round().max(1.));
                        let mut paint = Paint {
                            w: gw,
                            h: gh,
                            depth: vec![0.; (gw * gh) as usize],
                            layer: 0.,
                            prop: false,
                            racers: Vec::new(),
                            fade_tree: false,
                            pixels: vec![INK; (gw * gh) as usize],
                        };
                        let show_stage = mood == "win" && victory >= 5.;
                        if show_stage {
                            paint.stage(n(&scene[5][0][8]) as usize / 72, beat);
                        } else {
                            paint.draw(&Cam::new(&scene, gw, gh), &scene);
                        }
                        let travel = if show_stage {
                            1. - (1. - (victory - 5.).clamp(0., 1.)).powi(3)
                        } else {
                            0.
                        };
                        paint.mascot(mood, beat, travel);
                        paint.present(win, w, h);
                    },
                )
                .size_full(),
            );
        let u = (w / 900.).min(h / 500.).clamp(0.64, 2.);
        let phase = txt(&d[0]);
        let rows = d[5].as_array().map(Vec::as_slice).unwrap_or_default();
        let cfg = &d[6];
        let looping = cfg["show"]["loop"] == true;
        let label = match phase {
            "Lobby" if std::env::var_os("ORBIT_LOCAL_PORT").is_some() => {
                "DEMO  /  STARTING GRID".to_owned()
            }
            "Lobby" => format!("!play   /   {} on grid", rows.len()),
            "Winner" => "FINISH".into(),
            "Racing" if looping => format!(
                "LAP {}   /   {:.1} S",
                rows.first().map(|r| n(&r[13]) as usize + 1).unwrap_or(1),
                n(&d[1])
            ),
            "Racing" => format!("{:04.0} M   /   {:.1} S", cam.s, n(&d[1])),
            _ => "WAITING FOR LOCAL HOST".into(),
        };
        let edge = 49. * (h / 270.).max(w / 640.).max(1.);
        let title = txt(&cfg["show"]["trackName"]);
        if w > 570. && !title.is_empty() {
            root = root.child(badge(
                title.to_uppercase(),
                edge,
                12.,
                15. * u,
                GOLD,
            ));
        }
        root = root.child(badge(
            label,
            if w > 570. { edge } else { 6. },
            if w > 570. {
                if title.is_empty() { 14. } else { 17. + 23. * u }
            } else {
                edge + 7.
            },
            12. * u,
            WHITE,
        ));
        let sponsor = txt(&cfg["show"]["sponsor"]);
        if !sponsor.is_empty() {
            root = root.child(badge(
                format!("SPONSORED BY  {sponsor}"),
                12.,
                h - 38. * u,
                12. * u,
                MINT,
            ))
        }
        if phase == "Racing" {
            let mut marked: Vec<(f32, f32, f32)> = vec![];
            let visible: Vec<_> = rows
                .iter()
                .enumerate()
                .filter_map(|(i, row)| {
                    let P(x, y, k) = cam.at(n(&row[3]), n(&row[2]), 0.);
                    let y = y - k * (0.52 + n(&row[4]));
                    (k < cam.f / 1.2 && x >= -k && x <= w + k && y >= -k && y <= h + k).then_some(i)
                })
                .collect();
            let wide = matches!(cam.mode, 2 | 5);
            let tick = (n(&d[1]) / 3.65) as usize;
            let seed = txt(&cfg["round"])
                .bytes()
                .fold(tick, |v, b| v.wrapping_mul(31).wrapping_add(b as usize));
            let focus = if wide {
                visible.iter().copied().min_by_key(|&i| {
                    // Keep the spotlight on one racer through rank changes.
                    txt(&rows[i][0])
                        .bytes()
                        .fold(seed, |v, b| (v ^ b as usize).wrapping_mul(16777619))
                })
            } else {
                visible.first().copied()
            };
            let count = if wide {
                ((h * 0.66 / (28. * u)) as usize).clamp(4, 10)
            } else {
                3
            };
            let mut board: Vec<usize> = if wide {
                let start = ((n(&d[1]) / 1.35) as usize)
                    % rows.len().saturating_sub(count).saturating_add(1);
                (0..rows.len().min(1))
                    .chain((start + 1..rows.len()).take(count - 1))
                    .collect()
            } else {
                visible.iter().take(count).copied().collect()
            };
            if let Some(i) = focus {
                if !board.contains(&i) {
                    board.push(i);
                }
            }
            let board_h = 14. + board.len() as f32 * 28. * u;
            let board_x = w - 245. * u;
            for (slot, &i) in board.iter().enumerate() {
                let name = txt(&rows[i][0]).chars().take(13).collect::<String>();
                let col = if Some(i) == focus {
                    GOLD
                } else if i == 0 {
                    MINT
                } else {
                    WHITE
                };
                let line = if looping {
                    format!(
                        "{:>2} {:<13} LAP {}",
                        i + 1,
                        name,
                        n(&rows[i][13]) as usize + 1
                    )
                } else {
                    let gap = n(&cfg["gaps"][i]);
                    let sign = if i == 0 { "+" } else { "-" };
                    format!("{:>2} {:<13} {}{:.2}s", i + 1, name, sign, gap)
                };
                root = root.child(badge(
                    line,
                    board_x,
                    10. + slot as f32 * 28. * u,
                    13. * u,
                    col,
                ));
            }
            for i in visible
                .iter()
                .copied()
                .filter(|i| !wide || Some(*i) == focus)
                .take(3)
            {
                let row = &rows[i];
                let col = if Some(i) == focus { GOLD } else { MINT };
                let (x, z, alt) = position(i, row, false);
                let P(x, base, k) = cam.at(z, x, 0.);
                let y = base - k * (alt + 0.52);
                if k > cam.f / 1.2 || x < 0. || x > w || y < 0. || y > h {
                    continue;
                }
                let show = wide || visible.len() <= 3 || matches!(cam.mode, 1 | 6);
                let mut caption = if show {
                    format!(
                        "{} {}",
                        i + 1,
                        txt(&row[0]).chars().take(12).collect::<String>()
                    )
                } else {
                    format!("P{}", i + 1)
                };
                for _ in 0..2 {
                    let width = 20.
                        + caption
                            .chars()
                            .map(|c| if c.is_ascii() { 7.5 } else { 14. })
                            .sum::<f32>()
                            * u;
                    let dh = 30. * u.max(1.);
                    let radius = k * 0.52;
                    let gap = radius + 26. * u;
                    let mut placed = false;
                    for (dx, dy) in [
                        (1., 0.6),
                        (-1., 0.6),
                        (0., -1.),
                        (1., -0.65),
                        (-1., -0.65),
                        (0., 1.),
                    ] {
                        let left = x + dx * (gap + width / 2.) - width / 2.;
                        let top = y + dy * (gap + dh / 2.) - dh / 2.;
                        if (top < board_h && left + width > board_x - 5.)
                            || top < 42. * u
                            || top + dh > h - 45. * u
                            || left < 4.
                            || left + width > w - 4.
                            || (top < edge * 1.65
                                && (left < edge + 184. * u || left + width > w - 198. * u))
                            || marked.iter().any(|&(l, r, t)| {
                                l < left + width + 4. && r + 4. > left && (top - t).abs() < dh
                            })
                            || rows.iter().any(|other| {
                                let P(a, b, m) = cam.at(n(&other[3]), n(&other[2]), 0.);
                                let cy = b - m * (0.52 + n(&other[4]));
                                m < cam.f / 1.2
                                    && (a - a.clamp(left, left + width))
                                        .hypot(cy - cy.clamp(top, top + dh))
                                        < m * 0.54 + 5.
                            })
                        {
                            continue;
                        }
                        let ax = x + dx * gap;
                        let ay = top + dh / 2.;
                        let len = (ax - x).hypot(ay - y);
                        for j in 0..((len - radius - 6.).max(0.) / 2.) as usize {
                            let t = 2. * j as f32 / len;
                            let (px1, py1) = (ax + (x - ax) * t, ay + (y - ay) * t);
                            if rows.iter().any(|other| {
                                let P(a, b, m) = cam.at(n(&other[3]), n(&other[2]), 0.);
                                (a - px1).hypot(b - m * (0.52 + n(&other[4])) - py1) < m * 0.54 + 4.
                            }) {
                                break;
                            }
                            root = root.child(
                                div()
                                    .absolute()
                                    .left(px(px1))
                                    .top(px(py1))
                                    .size(px(2.5))
                                    .bg(rgb(col)),
                            );
                        }
                        marked.push((left, left + width, top));
                        root = root.child(badge(caption.clone(), left, top, 12. * u, col));
                        placed = true;
                        break;
                    }
                    if placed {
                        break;
                    }
                    caption = format!("P{}", i + 1);
                }
            }
            if looping {
                root = root.child(badge(
                    format!(
                        "LAP {}  /  LOOP",
                        rows.first().map(|r| n(&r[13]) as usize + 1).unwrap_or(1)
                    ),
                    w * 0.5 - 54. * u,
                    9.,
                    12. * u,
                    GOLD,
                ));
            } else {
                let quarter = (cam.s * 4. / FINISH).floor() as usize;
                root = root.child(badge(
                    format!("Q{} / 4", quarter + 1),
                    w * 0.5 - 34. * u,
                    9.,
                    12. * u,
                    MINT,
                ));
                for q in 1..4 {
                    root = root.child(
                        div()
                            .absolute()
                            .bottom_0()
                            .left(px(w * q as f32 / 4.))
                            .w(px(3.))
                            .h(px(11.))
                            .bg(rgb(WHITE)),
                    )
                }
            }
            let alert = txt(&cfg["alert"]);
            if !alert.is_empty() {
                root = root.child(badge(
                    alert.chars().take(35).collect(),
                    w * 0.29,
                    h * 0.8,
                    14. * u,
                    GOLD,
                ))
            }
            root = root.child(badge(
                format!(
                    "CAM {:02}  /  {}",
                    cam.mode,
                    [
                        "GRID",
                        "CHASE",
                        "AERIAL",
                        "SWEEP",
                        "FINISH",
                        "GRANDSTAND",
                        "OVERHEAD"
                    ][cam.mode]
                ),
                w - 188. * u,
                h - 38. * u,
                12. * u,
                MINT,
            ));
            root = root.child(
                div()
                    .absolute()
                    .bottom_0()
                    .left_0()
                    .h(px(5.))
                    .w(relative((cam.s / FINISH).min(1.)))
                    .bg(rgb(MINT)),
            );
        }
        let prize = txt(&cfg["prize"]);
        // The winner card waits out the 5 s victory orbit, then eases up over 1 s.
        let rise = 1. - (1. - (victory - 5.).clamp(0., 1.)).powi(3);
        if phase == "Winner" && !rows.is_empty() && victory >= 5. {
            let name = txt(&rows[0][0]);
            let platform = txt(&rows[0][1]);
            let sub = if prize.is_empty() {
                "★   RACE CHAMPION   ★"
            } else if cfg["claimed"] == true {
                "PRIZE CLAIMED"
            } else {
                "WINNER  /  TYPE !claim"
            };
            root = root.child(
                div()
                    .absolute()
                    .top(px(h * 0.63 + (1. - rise) * h * 0.18))
                    .left_0()
                    .w_full()
                    .flex()
                    .items_center()
                    .justify_center()
                    .child(
                        div()
                            .flex()
                            .flex_col()
                            .items_center()
                            .bg(rgb(INK))
                            .border_2()
                            .border_color(rgb(GOLD))
                            .p_2()
                            .text_color(rgb(GOLD))
                            .child(sub)
                            .child(
                                div()
                                    .text_size(px((32. * u)
                                        .min(w * 0.78 / name.chars().count().max(1) as f32)))
                                    .text_color(rgb(WHITE))
                                    .child(name.to_owned()),
                            )
                            .child(div().text_color(rgb(MINT)).child(platform.to_owned())),
                    ),
            );
        }
        if !prize.is_empty() {
            root = root.child(badge(
                format!("PRIZE  /  {}", prize.chars().take(42).collect::<String>()),
                w * 0.24,
                h * 0.89,
                13. * u,
                GOLD,
            ))
        }
        // Viewer chat clouds and donation shout-outs stay along the free screen edges.
        let epoch = std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .map(|v| v.as_secs_f32())
            .unwrap_or(0.);
        let text_width = |s: &str, sz: f32| -> f32 {
            16. + s
                .chars()
                .map(|c| if c.is_ascii() { sz * 0.62 } else { sz * 1.1 })
                .sum::<f32>()
        };
        if cfg["show"]["chat"] != false && (phase == "Racing" || phase == "Lobby") {
            let (mut left_slot, mut right_slot) = (0usize, 0usize);
            for (i, m) in cfg["chat"].as_array().into_iter().flatten().enumerate() {
                let until = n(&m["until"]);
                if until <= epoch {
                    continue;
                }
                let mut line = if m["emoji"] == true {
                    format!(
                        "{} {}: {}",
                        txt(&m["emojis"]),
                        txt(&m["name"]),
                        txt(&m["text"])
                    )
                } else {
                    format!("{}: {}", txt(&m["name"]), txt(&m["text"]))
                };
                let sz = 12. * u;
                while line.chars().count() > 6 && text_width(&line, sz) > 158. * u {
                    line.pop();
                }
                let (x, y) = if i % 2 == 0 {
                    let y = h * 0.27 + left_slot as f32 * 27. * u;
                    left_slot += 1;
                    (5. * u, y)
                } else {
                    let y = h - 74. * u - right_slot as f32 * 27. * u;
                    right_slot += 1;
                    ((w - 5. * u - text_width(&line, sz)).max(5. * u), y)
                };
                if y > h - 40. * u || y < h * 0.2 {
                    continue;
                }
                root = root.child(
                    div()
                        .absolute()
                        .left(px(x))
                        .top(px(y))
                        .bg(rgba(0x130c32e8))
                        .border_b_1()
                        .border_color(rgb(if m["emoji"] == true { 0xff62da } else { MINT }))
                        .text_color(rgb(WHITE))
                        .text_size(px(sz))
                        .px_2()
                        .py_1()
                        .whitespace_nowrap()
                        .opacity(((until - epoch) / 0.7).clamp(0., 1.))
                        .child(line),
                );
            }
            for (idx, s) in cfg["shouts"]
                .as_array()
                .into_iter()
                .flatten()
                .take(2)
                .enumerate()
            {
                let until = n(&s["until"]);
                if until <= epoch {
                    continue;
                }
                let mut line = format!("★ {}  ·  {}", txt(&s["label"]), txt(&s["name"]));
                let extra = txt(&s["extra"]);
                if !extra.is_empty() {
                    line.push_str("  ");
                    line.push_str(extra);
                }
                let sz = 13. * u;
                let bw = (text_width(&line, sz) + 8. * u).min(w - 16. * u);
                let x = ((w - bw) / 2.).max(8.);
                let y = h - 76. * u - idx as f32 * 30. * u;
                root = root.child(
                    div()
                        .absolute()
                        .left(px(x))
                        .top(px(y))
                        .border_1()
                        .border_color(rgb(GOLD))
                        .bg(rgba(0x2a1240f2))
                        .text_color(rgb(GOLD))
                        .text_size(px(sz))
                        .px_2()
                        .py_1()
                        .whitespace_nowrap()
                        .child(line),
                );
            }
        }
        root
    }
}
fn main() {
    // Windows schedules thread timers in 15.6 ms quanta by default, which
    // would cap the 16 ms repaint timer at ~30 Hz. Ask for 1 ms resolution.
    #[cfg(target_os = "windows")]
    {
        #[link(name = "winmm")]
        unsafe extern "system" {
            fn timeBeginPeriod(u: u32) -> u32;
        }
        unsafe {
            timeBeginPeriod(1);
        }
    }
    let feed = Arc::new(Mutex::new(Arc::new(Value::Null)));
    let shared = feed.clone();
    std::thread::spawn(move || receive(shared));
    Application::new().run(move |cx: &mut App| {
        cx.observe_keystrokes(|event, window, _| {
            if event.keystroke.key == "f11"
                || (event.keystroke.key == "escape" && window.is_fullscreen())
            {
                window.toggle_fullscreen();
            }
        })
        .detach();
        let bounds = Bounds::centered(None, size(px(1152.), px(648.)), cx);
        cx.open_window(
            WindowOptions {
                window_bounds: Some(WindowBounds::Windowed(bounds)),
                focus: false,
                ..Default::default()
            },
            move |window, cx| {
                window.set_window_title("Orbit Drop - Race Feed");
                window.on_next_frame(|window, _| {
                    if std::env::args().any(|a| a == "--fullscreen") {
                        window.toggle_fullscreen()
                    }
                });
                cx.new(|cx| {
                    cx.spawn(async move |this, cx| {
                        loop {
                            Timer::after(Duration::from_millis(16)).await;
                            if this.update(cx, |_, cx| cx.notify()).is_err() {
                                break;
                            }
                        }
                    })
                    .detach();
                    RaceView(feed, std::time::Instant::now(), String::new(), 0.)
                })
            },
        )
        .unwrap();
        cx.on_window_closed(|cx| {
            if cx.windows().is_empty() {
                cx.quit()
            }
        })
        .detach();
    });
}
