#Requires -Version 5.1
param(
    [string]$OutputZip = "",
    [string]$WasmBindgen = "wasm-bindgen"
)
$ErrorActionPreference = "Stop"
$root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Push-Location $root
try {
    $metadata = cargo metadata --locked --format-version 1
    if ($LASTEXITCODE) { throw "Could not read locked Cargo metadata." }
    $cargo = $metadata | ConvertFrom-Json
    $expected = ($cargo.packages | Where-Object name -eq 'wasm-bindgen').version
    $actual = & $WasmBindgen --version
    if ($LASTEXITCODE -or $actual -ne "wasm-bindgen $expected") {
        throw "Use wasm-bindgen $expected from the matching official release."
    }
    cargo build --locked --release -p svarachanam-wasm --target wasm32-unknown-unknown
    if ($LASTEXITCODE) { throw "Locked WASM build failed." }
    $wasm = Join-Path $cargo.target_directory "wasm32-unknown-unknown/release/svarachanam_wasm.wasm"
    & $WasmBindgen --target web --no-typescript --out-dir web/wasm $wasm
    if ($LASTEXITCODE) { throw "Web binding generation failed." }

    if ($OutputZip) {
        $zip = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputZip)
        New-Item -ItemType Directory -Force (Split-Path $zip) | Out-Null
        $tempRoot = (Resolve-Path ([IO.Path]::GetTempPath())).Path
        $stage = New-Item -ItemType Directory (Join-Path $tempRoot ("Svarachanam-" + [guid]::NewGuid()))
        try {
            Copy-Item -LiteralPath web -Destination $stage.FullName -Recurse
            $runtime = New-Item -ItemType Directory (Join-Path $stage.FullName "scripts")
            Copy-Item -LiteralPath scripts/serve-prototype.py -Destination $runtime.FullName
            Copy-Item -LiteralPath Start-Svarachanam.cmd -Destination $stage.FullName
            Copy-Item -LiteralPath docs/PROTOTYPE_REVIEW.md -Destination (Join-Path $stage.FullName "READ-ME.md")
            $packagedDocs = New-Item -ItemType Directory (Join-Path $stage.FullName "docs")
            Copy-Item -LiteralPath docs/SOURCE_ATTRIBUTION.md -Destination $packagedDocs.FullName
            $licenses = New-Item -ItemType Directory (Join-Path $stage.FullName "LICENSES")
            foreach ($package in ($cargo.packages | Where-Object source)) {
                $packageDir = New-Item -ItemType Directory (Join-Path $licenses.FullName "$($package.name)-$($package.version)")
                Get-ChildItem -LiteralPath (Split-Path $package.manifest_path) -File |
                    Where-Object Name -match '^(LICENSE|COPYING|UNLICENSE|NOTICE)([.-]|$)' |
                    Copy-Item -Destination $packageDir.FullName
            }
            $rustDocs = Join-Path (rustc --print sysroot) "share/doc/rust"
            if (Test-Path (Join-Path $rustDocs "COPYRIGHT-library.html")) {
                Copy-Item -LiteralPath (Join-Path $rustDocs "COPYRIGHT-library.html") -Destination $licenses.FullName
            }
            if (Test-Path (Join-Path $rustDocs "licenses")) {
                Copy-Item -LiteralPath (Join-Path $rustDocs "licenses") -Destination (Join-Path $licenses.FullName "licenses") -Recurse
            }
            Compress-Archive -Path (Join-Path $stage.FullName "*") -DestinationPath $zip -Force
            Write-Output $zip
        } finally {
            $resolvedStage = (Resolve-Path -LiteralPath $stage.FullName).Path
            if ((Split-Path $resolvedStage) -eq $tempRoot.TrimEnd([IO.Path]::DirectorySeparatorChar) -and
                (Split-Path $resolvedStage -Leaf).StartsWith("Svarachanam-")) {
                Remove-Item -LiteralPath $resolvedStage -Recurse -Force
            }
        }
    }
} finally {
    Pop-Location
}
