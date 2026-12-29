#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use std::sync::atomic::{AtomicUsize, Ordering};

use tauri::webview::NewWindowResponse;
use tauri::{WebviewUrl, WebviewWindowBuilder};

fn main() {
    tauri::Builder::default()
        .setup(|app| {
            let handle = app.handle().clone();
            // Contador pra cada janela de live ter um rótulo único.
            let counter = AtomicUsize::new(0);

            WebviewWindowBuilder::new(
                app,
                "main",
                WebviewUrl::External(
                    "https://eueumoreira.github.io/equipe-eclipse/app.html"
                        .parse()
                        .expect("URL do app inválida"),
                ),
            )
            .title("Equipe Eclipse")
            .inner_size(1280.0, 800.0)
            .min_inner_size(900.0, 600.0)
            .center()
            // window.open / target="_blank": por padrão o Tauri nega janela
            // nova. Aqui a live do TikTok (que o app abre sozinho quando
            // chega a vez no rodízio) e o botão de reserva abrem numa
            // janela nova do próprio programa, sem precisar clicar em nada
            // no navegador. Só TikTok/YouTube: popup de player embutido
            // (anúncio etc.) continua bloqueado.
            .on_new_window(move |url, features| {
                let host = url.host_str().unwrap_or("");
                let permitido = url.scheme() == "https"
                    && (host == "tiktok.com"
                        || host.ends_with(".tiktok.com")
                        || host == "youtube.com"
                        || host.ends_with(".youtube.com"));
                if !permitido {
                    return NewWindowResponse::Deny;
                }
                let n = counter.fetch_add(1, Ordering::SeqCst) + 1;
                // about:blank de propósito: o WebView2 navega a janela
                // criada pra URL pedida no window.open.
                let builder = WebviewWindowBuilder::new(
                    &handle,
                    format!("live-{n}"),
                    WebviewUrl::External("about:blank".parse().unwrap()),
                )
                .window_features(features)
                .title("Live — Equipe Eclipse")
                .inner_size(1100.0, 750.0)
                .on_document_title_changed(|window, title| {
                    let _ = window.set_title(&title);
                });
                match builder.build() {
                    Ok(window) => NewWindowResponse::Create { window },
                    Err(_) => NewWindowResponse::Deny,
                }
            })
            .build()?;
            Ok(())
        })
        .run(tauri::generate_context!())
        .expect("erro ao abrir a Equipe Eclipse");
}
