param(
    [switch]$SkipUpload
)

$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $PSScriptRoot

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    throw "Python was not found on PATH."
}

$null = & python -m build --version
if ($LASTEXITCODE -ne 0) {
    throw "Build is not installed. Run 'python -m pip install -U build twine' first."
}

$null = & python -m twine --version
if ($LASTEXITCODE -ne 0) {
    throw "Twine is not installed. Run 'python -m pip install -U build twine' first."
}

$distPath = Join-Path $PSScriptRoot "dist"
$buildPath = Join-Path $PSScriptRoot "build"
$eggInfoPath = Join-Path $PSScriptRoot "src/qrcode_gen.egg-info"

foreach ($path in @($distPath, $buildPath, $eggInfoPath)) {
    if (Test-Path -LiteralPath $path) {
        Remove-Item -LiteralPath $path -Recurse -Force
    }
}

& python -m build
if ($LASTEXITCODE -ne 0) {
    throw "Package build failed with exit code $LASTEXITCODE."
}

$distributions = @(Get-ChildItem -LiteralPath $distPath -File)
if ($distributions.Count -lt 2 -or
    -not ($distributions.Name -like "*.whl") -or
    -not ($distributions.Name -like "*.tar.gz")) {
    throw "The build must create both a wheel and a source distribution."
}

& python -m twine check $distributions.FullName
if ($LASTEXITCODE -ne 0) {
    throw "Twine validation failed with exit code $LASTEXITCODE."
}

if ($SkipUpload) {
    Write-Host "Build and validation completed; upload skipped."
    exit 0
}

& python -m twine upload --repository testpypi $distributions.FullName
if ($LASTEXITCODE -ne 0) {
    throw "TestPyPI upload failed with exit code $LASTEXITCODE."
}
