use serde::Serialize;
use std::net::{TcpListener, TcpStream};
use std::path::PathBuf;
use std::sync::Mutex;
use std::time::{Duration, Instant};
use tauri::{AppHandle, Manager, RunEvent, State};
use tauri_plugin_opener::OpenerExt;
use tauri_plugin_shell::process::CommandChild;
use tauri_plugin_shell::ShellExt;
use tauri_plugin_updater::UpdaterExt;

struct SidecarState {
    child: Mutex<Option<CommandChild>>,
    data_dir: PathBuf,
    port: u16,
}

#[derive(Serialize)]
struct UpdateCheckResult {
    available: bool,
    version: Option<String>,
    notes: Option<String>,
}

fn pick_free_port() -> u16 {
    if let Ok(listener) = TcpListener::bind("127.0.0.1:8765") {
        return listener.local_addr().map(|a| a.port()).unwrap_or(8765);
    }
    if let Ok(listener) = TcpListener::bind("127.0.0.1:0") {
        return listener.local_addr().map(|a| a.port()).unwrap_or(18765);
    }
    18765
}

fn wait_for_server_ready(port: u16, timeout: Duration) -> bool {
    let deadline = Instant::now() + timeout;
    let addr = format!("127.0.0.1:{}", port);
    while Instant::now() < deadline {
        if let Ok(mut stream) = TcpStream::connect(&addr) {
            use std::io::{Read, Write};
            let _ = stream.set_read_timeout(Some(Duration::from_millis(800)));
            let req = format!(
                "GET /api/health HTTP/1.1\r\nHost: 127.0.0.1:{}\r\nConnection: close\r\n\r\n",
                port
            );
            if stream.write_all(req.as_bytes()).is_ok() {
                let mut buf = [0u8; 512];
                if let Ok(n) = stream.read(&mut buf) {
                    let s = String::from_utf8_lossy(&buf[..n]);
                    if s.contains("200 OK") && s.contains("\"ok\":true") {
                        return true;
                    }
                }
            }
        }
        std::thread::sleep(Duration::from_millis(250));
    }
    false
}

#[tauri::command]
fn open_user_data_dir(app: AppHandle, state: State<'_, SidecarState>) -> Result<(), String> {
    let path_str = state.data_dir.to_string_lossy().to_string();
    app.opener()
        .open_path(path_str, None::<&str>)
        .map_err(|e| format!("打开数据目录失败: {}", e))
}

#[tauri::command]
async fn check_app_update(app: AppHandle) -> Result<UpdateCheckResult, String> {
    let updater = app
        .updater()
        .map_err(|e| format!("初始化更新器失败: {}", e))?;
    match updater.check().await {
        Ok(Some(update)) => Ok(UpdateCheckResult {
            available: true,
            version: Some(update.version.clone()),
            notes: update.body.clone(),
        }),
        Ok(None) => Ok(UpdateCheckResult {
            available: false,
            version: None,
            notes: None,
        }),
        Err(e) => Err(format!("检查更新失败: {}", e)),
    }
}

#[tauri::command]
async fn install_app_update(app: AppHandle) -> Result<(), String> {
    let updater = app
        .updater()
        .map_err(|e| format!("初始化更新器失败: {}", e))?;
    if let Some(update) = updater.check().await.map_err(|e| e.to_string())? {
        update
            .download_and_install(|_, _| {}, || {})
            .await
            .map_err(|e| format!("下载或安装更新失败: {}", e))?;
        app.restart();
    }
    Ok(())
}

fn kill_sidecar(app: &AppHandle) {
    if let Some(state) = app.try_state::<SidecarState>() {
        if let Ok(mut guard) = state.child.lock() {
            if let Some(child) = guard.take() {
                let _ = child.kill();
            }
        }
    }
}

pub fn run() {
    let app = tauri::Builder::default()
        .plugin(tauri_plugin_shell::init())
        .plugin(tauri_plugin_updater::Builder::new().build())
        .plugin(tauri_plugin_process::init())
        .plugin(tauri_plugin_opener::init())
        .setup(|app| {
            let data_dir = app
                .path()
                .app_data_dir()
                .unwrap_or_else(|_| std::env::temp_dir().join("recording-analysis-assistant"));
            let _ = std::fs::create_dir_all(&data_dir);

            let port = pick_free_port();
            let sidecar_cmd = app
                .shell()
                .sidecar("workbench-server")
                .map_err(|e| format!("无法加载后端服务: {}", e))?
                .args(["--host", "127.0.0.1", "--port", &port.to_string()])
                .env("WORKBENCH_DATA_DIR", data_dir.to_string_lossy().as_ref());

            let (_rx, child) = sidecar_cmd
                .spawn()
                .map_err(|e| format!("启动后端服务失败: {}", e))?;

            app.manage(SidecarState {
                child: Mutex::new(Some(child)),
                data_dir,
                port,
            });

            let handle = app.handle().clone();
            std::thread::spawn(move || {
                let ready = wait_for_server_ready(port, Duration::from_secs(25));
                if let Some(win) = handle.get_webview_window("main") {
                    if ready {
                        let url_str = format!("http://127.0.0.1:{}/", port);
                        if let Ok(parsed) = url_str.parse() {
                            let _ = win.navigate(parsed);
                        }
                    } else {
                        let _ = win.eval(
                            "document.getElementById('boot-msg').textContent='本地服务启动超时，请退出后重试。';",
                        );
                    }
                }
            });

            Ok(())
        })
        .invoke_handler(tauri::generate_handler![
            open_user_data_dir,
            check_app_update,
            install_app_update
        ])
        .build(tauri::generate_context!())
        .expect("error while building tauri application");

    app.run(|app_handle, event| {
        if let RunEvent::Exit = event {
            kill_sidecar(app_handle);
        }
    });
}
