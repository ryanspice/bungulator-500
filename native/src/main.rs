use gpui::{
    App, Application, Bounds, Context, Window, WindowBounds, WindowOptions, div, prelude::*, px,
    rgb, size,
};
use serde_json::Value;
use std::{
    io::{Read, Write},
    net::TcpStream,
    sync::{Arc, Mutex},
    time::Duration,
};

fn fetch() -> Option<Value> {
    let timeout = Duration::from_millis(650);
    let mut socket = TcpStream::connect_timeout(&"127.0.0.1:8766".parse().ok()?, timeout).ok()?;
    socket.set_read_timeout(Some(timeout)).ok()?;
    socket
        .write_all(b"GET /standings HTTP/1.0\r\nHost: 127.0.0.1:8766\r\nConnection: close\r\n\r\n")
        .ok()?;
    let mut response = String::new();
    socket.take(65536).read_to_string(&mut response).ok()?;
    let (header, body) = response.split_once("\r\n\r\n")?;
    if !header.starts_with("HTTP/1.0 200") && !header.starts_with("HTTP/1.1 200") {
        return None;
    }
    serde_json::from_str(body).ok()
}
struct Tower(Arc<Mutex<Value>>);
impl Render for Tower {
    fn render(&mut self, _window: &mut Window, _cx: &mut Context<Self>) -> impl IntoElement {
        let data = self.0.lock().unwrap().clone();
        let mut ui = div()
            .flex()
            .flex_col()
            .size_full()
            .bg(rgb(0x160d29))
            .p_5()
            .gap_2()
            .text_color(rgb(0xfff4ca))
            .font_family("Consolas")
            .child(
                div()
                    .text_2xl()
                    .text_color(rgb(0xffc747))
                    .child("BUNGULATOR 500"),
            )
            .child(div().text_color(rgb(0x6dfbd5)).child(format!(
                "{}  /  {} RACERS  /  {:.1}s",
                data["phase"].as_str().unwrap_or("HOST OFFLINE"),
                data["count"].as_u64().unwrap_or(0),
                data["elapsed"].as_f64().unwrap_or(0.)
            )));
        if let Some(rows) = data["rows"].as_array() {
            for (i, row) in rows.iter().enumerate() {
                let d = row[2].as_f64().unwrap_or(0.);
                let color = [0xffcd4c, 0xc0e2ff, 0xff9057]
                    .get(i)
                    .copied()
                    .unwrap_or(0x8e72bf);
                ui = ui.child(
                    div()
                        .flex()
                        .flex_col()
                        .bg(rgb(0x2c1c49))
                        .p_2()
                        .child(
                            div()
                                .flex()
                                .justify_between()
                                .text_color(rgb(color))
                                .child(format!(
                                    "{:02}  {}",
                                    i + 1,
                                    row[0]
                                        .as_str()
                                        .unwrap_or("")
                                        .chars()
                                        .take(24)
                                        .collect::<String>()
                                ))
                                .child(format!("{:.0} m", d)),
                        )
                        .child(div().h(px(3.)).bg(rgb(color)).w(gpui::relative(
                            (d / data["finish"].as_f64().unwrap_or(1750.)).clamp(0., 1.) as f32,
                        ))),
                );
            }
        }
        ui.child(
            div()
                .text_color(rgb(0xff719e))
                .child(data["alert"].as_str().unwrap_or("").to_string()),
        )
    }
}
fn main() {
    let smoke = std::env::args().any(|s| s == "--smoke");
    let first = if smoke {
        fetch().expect("standings unavailable")
    } else {
        Value::Null
    };
    if smoke {
        assert_eq!(first["count"], 24);
    }
    let state = Arc::new(Mutex::new(first));
    let shared = state.clone();
    std::thread::spawn(move || {
        loop {
            let value = fetch().unwrap_or(Value::Null);
            *shared.lock().unwrap() = value;
            std::thread::sleep(Duration::from_millis(200));
        }
    });
    Application::new().run(move |cx: &mut App| {
        let bounds = Bounds::centered(None, size(px(450.), px(680.)), cx);
        cx.open_window(
            WindowOptions {
                focus: !smoke,
                show: !smoke,
                window_bounds: Some(WindowBounds::Windowed(bounds)),
                ..Default::default()
            },
            move |_, cx| {
                cx.new(|cx| {
                    cx.spawn(async move |this, cx| {
                        loop {
                            gpui::Timer::after(Duration::from_millis(200)).await;
                            if this.update(cx, |_, cx| cx.notify()).is_err() {
                                break;
                            }
                        }
                    })
                    .detach();
                    Tower(state)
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
        if smoke {
            println!("GPUI window opened with 24 racers");
            cx.quit();
        } else {
            cx.activate(true);
        }
    });
}
