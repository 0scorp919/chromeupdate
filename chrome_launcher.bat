@echo off
:: Chrome Portable Manager — portable launcher (GitHub-ready)
:: Auto-detects CAPSULE_ROOT from script location (two levels up).
:: Use this launcher when running from a cloned/copied repository.
:: UA: Портативний лаунчер — auto-detect CAPSULE_ROOT від розташування скрипта.
chcp 65001 >nul
setlocal

:: --- 1. AUTO-DETECT CAPSULE_ROOT ---
:: chromeupdate\ -> devops\ -> CAPSULE_ROOT\
set "SCRIPT_DIR=%~dp0"
for %%A in ("%SCRIPT_DIR%..\..") do set "CAPSULE_ROOT=%%~fA"
set "PYTHON_EXE=%CAPSULE_ROOT%\apps\python\current\python\python.exe"
set "SCRIPT_FILE=%CAPSULE_ROOT%\devops\chromeupdate\chrome_manager.py"

:: --- 2. ПЕРЕВІРКА ПРАВ АДМІНІСТРАТОРА ---
NET SESSION >nul 2>&1
if %errorLevel% neq 0 (
    echo [INFO] Запит прав адміністратора...
    powershell -Command "Start-Process '%~f0' -Verb RunAs"
    exit /b
)

:: --- 3. ВІЗУАЛІЗАЦІЯ ---
echo ========================================================
echo   CHROME PORTABLE MAINTENANCE (Admin Mode)
echo   Capsule: %CAPSULE_ROOT%
echo   (c) Oleksii Rovnianskyi System
echo ========================================================

:: --- 4. ПЕРЕВІРКИ БЕЗПЕКИ ---
if not exist "%PYTHON_EXE%" (
    echo [CRITICAL ERROR] Python not found at:
    echo "%PYTHON_EXE%"
    pause
    exit /b 1
)

if not exist "%SCRIPT_FILE%" (
    echo [CRITICAL ERROR] Script not found at:
    echo "%SCRIPT_FILE%"
    pause
    exit /b 1
)

:: --- 5. ЗАПУСК СКРИПТА ---
echo [INFO] Запуск Python скрипта...
"%PYTHON_EXE%" "%SCRIPT_FILE%" %*

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Скрипт завершився з помилкою %ERRORLEVEL%.
    echo Перевір лог-файл.
    pause
) else (
    echo.
    echo [OK] Успішно завершено.
)

endlocal
exit /b 0
