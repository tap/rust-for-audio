use tauri::ipc::{InvokeBody, Request};
use tauri::{Builder, Runtime, Url, Webview};

fn allowed_page(label: &str, url: &Url) -> bool {
    label == "editor"
        && matches!(
            url.as_str(),
            "tauri://localhost/" | "tauri://localhost/index.html"
        )
}

// Pure compatibility check. No session access, jobs or resource handles.
// The transport has already allocated the body before this function runs.
#[tauri::command]
fn check_schema<R: Runtime>(
    view: Webview<R>,
    request: Request<'_>,
) -> Result<&'static str, &'static str> {
    if view.label() != "editor" {
        return Err("wrong webview");
    }
    match request.body() {
        InvokeBody::Raw(bytes) if bytes == b"schema1/registry1" => Ok("matched"),
        _ => Err("unsupported schema"),
    }
}

fn configure<R: Runtime>(builder: Builder<R>) -> Builder<R> {
    builder
        .plugin(
            tauri::plugin::Builder::<R>::new("local-only")
                .on_navigation(|view, url| allowed_page(view.label(), url))
                .build(),
        )
        .invoke_handler(tauri::generate_handler![check_schema])
}

fn main() {
    if std::env::args_os().nth(1).as_deref() == Some(std::ffi::OsStr::new("--verify-policy")) {
        policy::verify();
        println!("F07 installed policy checks passed (mock IPC, no live WebKit)");
        return;
    }
    configure(Builder::default())
        .run(tauri::generate_context!())
        .expect("run the local editor");
}

mod policy {
    use super::*;
    use tauri::WebviewWindowBuilder;
    use tauri::ipc::CallbackFn;
    use tauri::test::{INVOKE_KEY, get_ipc_response, mock_builder};
    use tauri::webview::InvokeRequest;

    use std::sync::atomic::{AtomicUsize, Ordering};
    use tauri::Manager;
    use tauri::utils::{acl::capability::PermissionEntry, config::CapabilityEntry};

    // Present only in the mock dispatcher. Count any unintended call without
    // reading a path, starting a recording or acquiring a device.
    #[derive(Default)]
    struct Attempts(AtomicUsize);

    #[tauri::command]
    fn open_file(attempts: tauri::State<'_, Attempts>) {
        attempts.0.fetch_add(1, Ordering::Relaxed);
    }

    #[tauri::command]
    fn record(attempts: tauri::State<'_, Attempts>) {
        attempts.0.fetch_add(1, Ordering::Relaxed);
    }

    pub(super) fn verify() {
        local_navigation_only();
        generated_acl_and_handler();
    }

    #[cfg_attr(test, test)]
    fn local_navigation_only() {
        let local = "tauri://localhost/index.html".parse().unwrap();
        assert!(allowed_page("editor", &local));
        assert!(!allowed_page("other", &local));
        for url in [
            "https://example.invalid/",
            "tauri://localhost/extra",
            "tauri://localhost.evil/",
            "tauri://localhost/?x=1",
        ] {
            assert!(!allowed_page("editor", &url.parse().unwrap()));
        }
    }

    #[cfg_attr(test, test)]
    fn generated_acl_and_handler() {
        let context = tauri::generate_context!();
        let mut assets: Vec<_> = context.assets().iter().map(|(name, _)| name).collect();
        assets.sort_unstable();
        assert_eq!(
            assets,
            [
                "/editor.js",
                "/index.html",
                "/model.js",
                "/probe.js",
                "/style.css"
            ]
        );

        let security = &context.config().app.security;
        let [CapabilityEntry::Inlined(cap)] = security.capabilities.as_slice() else {
            panic!("expected one inline capability");
        };
        assert!(cap.local && cap.remote.is_none() && cap.windows.is_empty());
        assert_eq!(cap.webviews, ["editor"]);
        assert!(matches!(cap.permissions.as_slice(),
            [PermissionEntry::PermissionRef(id)] if id.get() == "allow-check-schema"));

        // Use the exact desktop handler for the schema. Install the two
        // resource doubles on a separate dispatcher under the same policy.
        let app = configure(mock_builder()).build(context).unwrap();
        let resources = mock_builder()
            .manage(Attempts::default())
            .invoke_handler(tauri::generate_handler![open_file, record])
            .build(tauri::generate_context!())
            .unwrap();
        let probe = WebviewWindowBuilder::new(&resources, "editor", Default::default())
            .build()
            .unwrap();
        let editor = WebviewWindowBuilder::new(&app, "editor", Default::default())
            .build()
            .unwrap();
        let other = WebviewWindowBuilder::new(&app, "other", Default::default())
            .build()
            .unwrap();
        let invoke = |view: &tauri::WebviewWindow<tauri::test::MockRuntime>,
                      url: &str,
                      command: &str,
                      body: InvokeBody| {
            get_ipc_response(
                view,
                InvokeRequest {
                    cmd: command.into(),
                    callback: CallbackFn(0),
                    error: CallbackFn(1),
                    url: url.parse().unwrap(),
                    body,
                    headers: Default::default(),
                    invoke_key: INVOKE_KEY.to_string(),
                },
            )
            .map(|body| body.deserialize::<String>().unwrap())
        };
        let valid = || InvokeBody::Raw(b"schema1/registry1".to_vec());
        let here = "tauri://localhost/";
        let check = "check_schema";
        assert_eq!(invoke(&editor, here, check, valid()).unwrap(), "matched");
        for denied in [
            invoke(&other, here, check, valid()),
            invoke(&editor, "https://example.invalid/", check, valid()),
            invoke(&probe, here, "record", InvokeBody::default()),
            invoke(
                &probe,
                here,
                "open_file",
                InvokeBody::Raw(b"outside-session".to_vec()),
            ),
            invoke(&editor, here, "plugin:window|close", valid()),
        ] {
            let reason = denied.unwrap_err();
            assert!(reason.as_str().unwrap().contains("not allowed"), "{reason}");
        }
        assert_eq!(resources.state::<Attempts>().0.load(Ordering::Relaxed), 0);
        for bad in [
            InvokeBody::Raw(b"schema1/registry2".to_vec()),
            InvokeBody::Raw(vec![0; 18]),
            InvokeBody::Raw(vec![]),
            InvokeBody::default(),
        ] {
            assert_eq!(
                invoke(&editor, here, check, bad).unwrap_err(),
                "unsupported schema"
            );
        }
        assert_eq!(invoke(&editor, here, check, valid()).unwrap(), "matched");
    }
}
