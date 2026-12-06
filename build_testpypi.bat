@echo off
setlocal
pushd "%~dp0"

if not "%~1"=="" if /i not "%~1"=="-SkipUpload" (
    echo Unknown option: %~1
    popd
    exit /b 2
)

python -m build --version >nul 2>&1
if errorlevel 1 (
    echo Build is not installed. Run: python -m pip install -U build twine
    popd
    exit /b 1
)

python -m twine --version >nul 2>&1
if errorlevel 1 (
    echo Twine is not installed. Run: python -m pip install -U build twine
    popd
    exit /b 1
)

if exist dist rmdir /s /q dist
if errorlevel 1 (
    echo Failed to remove dist.
    popd
    exit /b 1
)
if exist build rmdir /s /q build
if errorlevel 1 (
    echo Failed to remove build.
    popd
    exit /b 1
)
if exist src\qrcode_gen.egg-info rmdir /s /q src\qrcode_gen.egg-info
if errorlevel 1 (
    echo Failed to remove package metadata.
    popd
    exit /b 1
)

python -m build
if errorlevel 1 (
    echo Package build failed.
    popd
    exit /b 1
)

if not exist dist\*.whl (
    echo Build did not produce a wheel.
    popd
    exit /b 1
)
if not exist dist\*.tar.gz (
    echo Build did not produce a source distribution.
    popd
    exit /b 1
)

python -m twine check dist\*
if errorlevel 1 (
    echo Twine validation failed.
    popd
    exit /b 1
)

if /i "%~1"=="-SkipUpload" (
    echo Build and validation completed; upload skipped.
    popd
    exit /b 0
)

python -m twine upload --repository testpypi dist\*
if errorlevel 1 (
    echo TestPyPI upload failed.
    popd
    exit /b 1
)

popd
exit /b 0