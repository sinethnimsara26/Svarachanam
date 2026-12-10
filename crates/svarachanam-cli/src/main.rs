use std::{
    env,
    ffi::OsStr,
    fs, io,
    path::{Path, PathBuf},
    process::ExitCode,
};

use serde_json::{Value, json};
use svarachanam_core::{InvalidInput, LanguagePack, PackReport, inspect_index, inspect_pack};

fn input_error(error: InvalidInput, path: &Path) -> Value {
    json!({"source": path, "errors": error.errors})
}

fn file_error(code: &str, path: &Path, error: impl std::fmt::Display) -> Value {
    json!({"source": path, "errors": [{
        "stage": "filesystem", "code": code, "message": error.to_string()
    }]})
}

fn read(path: &Path) -> Result<String, Value> {
    fs::read_to_string(path).map_err(|error| file_error("cannot_read", path, error))
}

fn within(root: &Path, relative: &str) -> Result<PathBuf, Value> {
    let joined = root.join(relative);
    let resolved = joined
        .canonicalize()
        .map_err(|error| file_error("missing_reference", &joined, error))?;
    if !resolved.starts_with(root) || !resolved.is_file() {
        return Err(file_error(
            "invalid_reference",
            &joined,
            "Reference must resolve to a file inside the web root.",
        ));
    }
    Ok(resolved)
}

fn validate_pack(path: &Path, root: Option<&Path>) -> Result<(LanguagePack, PackReport), Value> {
    let (pack, report) = inspect_pack(&read(path)?).map_err(|error| input_error(error, path))?;
    if let Some(root) = root {
        for recording in pack.categories.iter().flat_map(|category| &category.items) {
            within(root, &recording.audio.normalized_path)?;
            if let Some(original) = &recording.audio.original_path {
                within(root, original)?;
            }
        }
    }
    Ok((pack, report))
}

fn web_root(path: &OsStr) -> Result<PathBuf, Value> {
    let path = Path::new(path);
    let root = path
        .canonicalize()
        .map_err(|error| file_error("invalid_web_root", path, error))?;
    if !root.is_dir() {
        return Err(file_error(
            "invalid_web_root",
            path,
            "Expected a directory.",
        ));
    }
    Ok(root)
}

fn run() -> Result<Value, Value> {
    let args: Vec<_> = env::args_os().skip(1).collect();
    match args.as_slice() {
        [command, manifest] if command == "pack" => {
            let (_, report) = validate_pack(Path::new(manifest), None)?;
            Ok(json!({ "pack": report }))
        }
        [command, manifest, root] if command == "pack" => {
            let (_, report) = validate_pack(Path::new(manifest), Some(&web_root(root)?))?;
            Ok(json!({ "pack": report }))
        }
        [command, index, root] if command == "index" => {
            let path = Path::new(index);
            let root = web_root(root)?;
            let index = inspect_index(&read(path)?).map_err(|error| input_error(error, path))?;
            let mut reports = Vec::new();
            for (position, entry) in index.packs.iter().enumerate() {
                let manifest = within(&root, &entry.manifest_path)?;
                let (pack, report) = validate_pack(&manifest, Some(&root))?;
                entry
                    .validate_reference(&pack, position)
                    .map_err(|error| input_error(error, path))?;
                reports.push(report);
            }
            Ok(json!({ "packs": reports }))
        }
        _ => Err(json!({"errors": [{
            "stage": "usage",
            "code": "invalid_arguments",
            "message": "Usage: svarachanam-cli pack <manifest> [web-root] | index <index> <web-root>"
        }]})),
    }
}

fn main() -> ExitCode {
    let (result, status) = match run() {
        Ok(result) => (result, ExitCode::SUCCESS),
        Err(error) => (error, ExitCode::FAILURE),
    };
    if serde_json::to_writer_pretty(io::stdout().lock(), &result).is_err() {
        return ExitCode::FAILURE;
    }
    status
}
