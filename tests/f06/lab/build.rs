// Keep the measured function identical to the standalone experiment.
fn main() {
    println!("cargo:rerun-if-changed=../budget.rs");
    let source = std::fs::read_to_string("../budget.rs")
        .unwrap()
        .replace("\r\n", "\n");
    let (_, body) = source.split_once("const FRAMES:").unwrap();
    let (definitions, _) = body
        .split_once("#[derive(Debug, PartialEq)]\nenum Rejection")
        .unwrap();
    let out = std::path::PathBuf::from(std::env::var_os("OUT_DIR").unwrap());
    std::fs::write(out.join("work.rs"), format!("const FRAMES:{definitions}")).unwrap();
}
