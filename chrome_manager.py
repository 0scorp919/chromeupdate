# -*- coding: utf-8 -*-
"""
Chrome Portable Manager (v9.4.15)
Author: Oleksii Rovnianskyi System

Changelog:
  v9.4.15 — Підготовка до публікації на GitHub:
             CAPSULE_ROOT auto-detect від SCRIPT_DIR (замінено хардкод USER_ROOT = r"C:\\!Oleksii_Rovnianskyi").
             Додано _rotate_log_if_needed() — якщо активний лог > 50 MB → перейменування у _part2, _part3...
             (поточний день ніколи не видаляється).
             cleanup_old_logs() — додано захист поточного дня (today_str перевірка перед видаленням),
             max_size_mb змінено з 10.0 на 50.0 (стандарт капсули).
             USER_ROOT збережено як str(CAPSULE_ROOT) для зворотної сумісності з Vaultwarden-стеком.
  v9.4.14 — Виправлено: 7-Zip не міг розпакувати _online.paf.exe (RC=2 "Cannot open the file as archive").
             Причина: GoogleChromePortable_*_online.paf.exe — це ОНЛАЙН-стаб (NSIS-інсталятор,
             що завантажує Chrome під час запуску). Він не є стандартним NSIS-архівом —
             7-Zip не може його розпакувати.
             Фікс: замість 7-Zip extraction — запускаємо .paf.exe з NSIS silent-прапором /S
             та /D=<destination> (абсолютний шлях без лапок). /S пригнічує ВСІ діалоги
             включно з вибором мови. /D= вказує папку встановлення напряму.
             Інсталятор сам завантажує Chrome і розпаковує у CHROME_DIR.
             Дані профілю (Data/) не зачіпаються — PortableApps оновлює лише App/.
  v9.4.13 — Виправлено: інсталятор .paf.exe показував діалог вибору мови.
             Причина: PortableApps NSIS-інсталятор ігнорує /LANGUAGE= прапор
             і завжди показує діалог вибору мови перед розпакуванням.
             Фікс: замість запуску інсталятора — розпаковуємо .paf.exe через
             7-Zip (NSIS-архів) у тимчасову папку, потім копіюємо вміст
             GoogleChromePortable/ у apps/chrome/. Повністю тихо, без діалогів.
             Дані профілю (Data/) не зачіпаються — оновлюється лише App/.
  v9.4.12 — Виправлено: авто-оновлення Chrome падало з 404.
             Причина: PortableApps.com прибрали старий URL /go/GoogleChromePortable
             (повертав 404). Нова схема завантаження:
               1. Парсимо сторінку застосунку → знаходимо href /downloading/?a=...&f=<filename>
               2. Парсимо /downloading/ → знаходимо href /redir2/?a=...&f=<filename>
               3. GET /redir2/ → 303 redirect → CDN download2.portableapps.com → файл
             DIRECT_DOWNLOAD_URL видалено (більше не використовується).
             Ім'я файлу тепер береться з href на сторінці (не конструюється вручну).
  v9.4.11 — Виправлено: bw get item повертав "Not found" при lastSync: null.
             Причина: після bw login/unlock локальний кеш .bw_data/data.json
             порожній (lastSync: null) → bw get item шукає лише в локальному кеші
             → "Not found" навіть якщо запис існує у Vaultwarden.
             Фікс: додано bw sync --session <token> після отримання session token,
             перед bw get item. Синхронізація заповнює локальний кеш з сервера.
  v9.4.10 — Виправлено: вставка пароля правою кнопкою миші (CMD native paste) давала
             обрізаний пароль (22 символи з 28) → RC=1 "Username or password is incorrect".
             Причина: CMD native paste (права кнопка / Edit→Paste) вставляє символи
             напряму через Win32 WM_PASTE, обходячи _getpass_win() і наш PowerShell-метод.
             Символи надходять через msvcrt.getwch() як звичайний ввід, але CMD читає
             clipboard через той самий UIPI-обмежений Win32 API → обрізання.
             Фікс: prompt тепер явно попереджає "тільки Ctrl+V" і забороняє ПКМ.
             Додано підказку-нагадування після prompt рядка.
  v9.4.9 — Виправлено: Ctrl+V обрізав пароль у всіх UAC-контекстах (22 символи з 28).
            Причина: Win32 clipboard API (OpenClipboard/GlobalSize/GlobalLock) в
            elevated процесі читає clipboard з elevated desktop — але пароль
            скопійований у non-elevated контексті (браузер/менеджер паролів).
            UIPI (User Interface Privilege Isolation) ізолює clipboard між
            elevated і non-elevated desktop → Win32 API повертає обрізані або
            некоректні дані незалежно від методу читання (GlobalSize/wstring_at).
            Фікс: PowerShell Get-Clipboard тепер ОСНОВНИЙ метод (метод 1).
            PowerShell використовує WinRT/COM clipboard API що обходить UIPI
            і коректно читає clipboard з будь-якого desktop-контексту.
            Win32 API (GlobalSize + string_at) залишається як fallback (метод 2).
            wstring_at — fallback метод 3. Порядок: PS → Win32 → wstring_at.
  v9.4.8 — Виправлено: Ctrl+V у _getpass_win() обрізав пароль у UAC-контексті.
            Причина: GlobalSize(h_data) у деяких UAC-середовищах повертає розмір
            буфера з padding (більший за реальний рядок) → decode UTF-16LE читав
            зайві байти → rstrip не завжди прибирав їх коректно.
            Фікс: винесено читання clipboard у окрему функцію _read_clipboard()
            з трьома методами (GlobalSize → wstring_at → PowerShell fallback).
            _getpass_win тепер викликає _read_clipboard() замість inline-коду.
  v9.4.7 — Виправлено: bw login RC=1 при статусі unauthenticated.
            Причина: у unauthenticated path виконувався лише bw logout без
            видалення data.json → залишковий пошкоджений стан у .bw_data/
            заважав bw login навіть після logout.
            Підтверджено: bw_test.py (з logout + rm data.json) → RC=0 ✅;
            chrome_manager (без rm data.json) → RC=1 ✗.
            Фікс: додано _bw_clear_data() у unauthenticated path після bw logout
            (аналогічно до locked/unlocked crypto-error path).
            Послідовність: bw logout → rm data.json → bw config server → bw login.
  v9.4.6 — Виправлено: Ctrl+V у _getpass_win() обрізав пароль (28→24 символи).
            Причина: ctypes.wstring_at(ptr) зупиняється на першому внутрішньому
            нульовому символі UTF-16LE (кожен символ = 2 байти, але wstring_at
            читає до першого \x00\x00 — що може бути всередині рядка).
            Фікс: GlobalSize(h_data) → ctypes.string_at(ptr, size) → decode UTF-16LE
            → rstrip('\x00\r\n'). Тепер пароль будь-якої довжини зі спецсимволами
            вставляється коректно. Видалено [DBG pw], [DBG unlock], [DBG] рядки.
  v9.4.5 — Виправлено: bw login RC=1 "Username or password is incorrect" після
            crypto-помилки unlock (locked → crypto error → bw logout → bw login).
            Причина: після bw logout з locked-стану .bw_data/data.json залишається
            з пошкодженим станом → bw login не може автентифікуватись.
            Фікс: після bw logout у crypto-error path видаляємо data.json,
            потім bw config server (відновлення конфігурації сервера),
            потім bw login з чистого стану. Те саме для unlocked fallback path.
  v9.4.4 — Виправлено: TOTP коди не приймались bw login при введенні через
            msvcrt.getwch(). Причина: msvcrt.getwch() може мати проблеми з
            кодуванням у деяких середовищах CMD/PowerShell (символи читаються
            некоректно або з затримкою). Фікс: TOTP та email 2FA коди тепер
            читаються через вбудований input() — простіше, надійніше, без
            залежності від msvcrt для видимого вводу цифр.
  v9.4.3 — Виправлено: пароль зі спецсимволами не приймається bw login.
            Причина: пароль передавався як аргумент CLI → bw міг некоректно
            обробляти спецсимволи (!@#$%^&* тощо) в деяких середовищах.
            Фікс: пароль передається через змінну середовища BW_MASTER_PASS
            + --passwordenv BW_MASTER_PASS (стандартна практика bw CLI).
            Пароль ніколи не з'являється в аргументах процесу.
  v9.4.2 — Виправлено: TOTP протермінований при retry в _bw_do_login.
            Причина: між спробою N і N+1 користувач вводить пароль → TOTP вже
            протермінований (30 сек вікно). Фікс: TOTP запитується безпосередньо
            перед bw login (пароль → TOTP → login без затримки між ними).
            Також: при needs_relogin передається порожній пароль → _bw_do_login
            перепитує його сам на першій ітерації.
  v9.4.1 — Виправлено: "The provided key is not the expected type" при unlock.
            Причина: bw lock очищає masterPasswordUnlockKey з диску, але залишає
            акаунт активним → bw status="locked" → bw unlock падає з crypto-помилкою.
            Фікс: _bw_do_unlock() детектує crypto-помилку ("key", "type", "decrypt") →
            автоматично bw logout → передає керування до _bw_do_login() з 2FA.
            Retry (до 3 спроб) залишається для справжніх помилок пароля.
  v9.4.0 — Виправлено: логіка Vaultwarden через bw status (JSON).
            Замість сліпого unlock→logout→login тепер:
              "unauthenticated" → login (email+password+TOTP, 3 спроби)
              "locked"          → unlock (тільки master password, 3 спроби, БЕЗ 2FA)
              "unlocked"        → unlock --raw (отримати новий session token)
            При помилці пароля або TOTP — повторний запит (до 3 спроб).
  v9.3.1 — Виправлено: "already logged in" → bw logout → повторний login з 2FA.
  v9.3 — Виправлено: порядок ініціалізації в main() (PATH → ZIP → PASSWORD),
          ротація бекапів (7 щоденних + 4 тижневих), DRY для читання коду 2FA,
          cleanup_old_logs() з ротацією за розміром >10 MB,
          __version__ + get_manager_hash(), очищено chrome.bat.
  v9.2 — Vaultwarden: BW_METHOD (TOTP/Email), _getpass_win() з Ctrl+V.
  v9.1 — Рефакторинг Vaultwarden-режиму.
  v9.0 — Підтримка двох режимів пароля (прямий / Vaultwarden).
"""
import os
import sys
import hashlib
import subprocess
import time
import datetime
import logging
import glob
import shutil
import configparser
import re
import json
import msvcrt
import ctypes
import getpass
from pathlib import Path
from urllib.parse import urljoin

__version__ = "9.4.15"


def get_manager_hash() -> str:
    """Return first 12 chars of SHA256 of this script file (self-integrity check).
    UA: Повертає перші 12 символів SHA256 власного файлу (self-check цілісності)."""
    try:
        with open(os.path.abspath(__file__), 'rb') as fh:
            return hashlib.sha256(fh.read()).hexdigest()[:12]
    except Exception:
        return "????????????"


# --- КОНФІГУРАЦІЯ ---
SCRIPT_DIR   = Path(__file__).resolve().parent
CAPSULE_ROOT = SCRIPT_DIR.parent.parent  # chromeupdate/ → devops/ → CAPSULE_ROOT/

# Зворотна сумісність (використовується у Vaultwarden-стеку як рядок)
USER_ROOT    = str(CAPSULE_ROOT)

CHROME_DIR    = str(CAPSULE_ROOT / "apps" / "chrome")
BACKUP_ROOT   = str(CAPSULE_ROOT / "backups" / "chrome")
LOG_DIR       = str(CAPSULE_ROOT / "logs" / "chromelog")
DOWNLOADS_DIR = str(CAPSULE_ROOT / "downloads")
SEVEN_ZIP_DIR = str(CAPSULE_ROOT / "apps" / "7zip")
ENV_FILE      = str(SCRIPT_DIR / ".env")

PORTABLEAPPS_URL = "https://portableapps.com/apps/internet/google_chrome_portable"
# DIRECT_DOWNLOAD_URL видалено в v9.4.12 — /go/ повертає 404.
# Нова схема: /downloading/ → /redir2/ → CDN download2.portableapps.com

PYTHON_EXE = sys.executable
START_TIME = time.time()

APP_INFO = os.path.join(CHROME_DIR, r"App\AppInfo\appinfo.ini")
CHROME_EXE = os.path.join(CHROME_DIR, "GoogleChromePortable.exe")

os.system('')
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def cprint(msg, color=Colors.RESET, end="\n"):
    sys.stdout.write(color + msg + Colors.RESET + end)
    sys.stdout.flush()

def ensure_dependencies():
    required = {'psutil', 'packaging', 'requests', 'bs4'}
    missing = []
    for lib in required:
        try: __import__(lib)
        except ImportError: missing.append(lib)
    if missing:
        cprint(f"[SETUP] Installing libraries: {', '.join(missing)}...", Colors.YELLOW)
        try:
            to_install = [m if m != 'bs4' else 'beautifulsoup4' for m in missing]
            subprocess.check_call([PYTHON_EXE, "-m", "pip", "install"] + to_install)
        except: pass

ensure_dependencies()
import psutil # type: ignore
from packaging import version # type: ignore
import requests # type: ignore
from bs4 import BeautifulSoup # type: ignore

if not os.path.exists(LOG_DIR): os.makedirs(LOG_DIR)
LOG_FILE = os.path.join(LOG_DIR, f"chrome_log_{datetime.date.today()}.log")

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[logging.FileHandler(LOG_FILE, encoding='utf-8')]
)

def log(msg, color=Colors.RESET, console=True):
    logging.info(msg)
    if console: cprint(msg, color)

# --- УТИЛІТИ ---

def get_clean_dir_size(path):
    """
    Рахує розмір папки, ІГНОРУЮЧИ папки кешу (так само, як це робить 7-Zip).
    Це потрібно для чесної статистики.
    """
    exclude_folders = {'Cache', 'Code Cache', 'GPUCache'}
    total = 0
    try:
        for root, dirs, files in os.walk(path):
            # Видаляємо виключені папки зі списку dirs, щоб os.walk не заходив у них
            dirs[:] = [d for d in dirs if d not in exclude_folders]

            for f in files:
                fp = os.path.join(root, f)
                if not os.path.islink(fp):
                    total += os.path.getsize(fp)
    except: return 0
    return total

def get_dir_size_mb(path):
    # Ця функція рахує все підряд (для очистки сміття)
    total = 0
    try:
        for dp, dn, fn in os.walk(path):
            for f in fn:
                fp = os.path.join(dp, f)
                if not os.path.islink(fp): total += os.path.getsize(fp)
    except: return 0
    return total / (1024 * 1024)

# --- ЗАВАНТАЖЕННЯ ПАРОЛЯ (два режими) ---

def _parse_env_file() -> dict:
    """Parse .env file into a key→value dict, skipping comments and blanks.
    UA: Парсить .env у словник, ігноруючи коментарі та порожні рядки."""
    result: dict = {}
    if not os.path.exists(ENV_FILE):
        return result
    try:
        with open(ENV_FILE, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                if '=' in line:
                    key, val = line.split('=', 1)
                    result[key.strip()] = val.strip()
    except Exception:
        pass
    return result

def _read_clipboard() -> str:
    """Read text from Windows clipboard. Three fallback methods (UAC-safe order):
    1. PowerShell Get-Clipboard — PRIMARY. Uses WinRT/COM API, bypasses UIPI.
       Works correctly in elevated (UAC) context reading non-elevated clipboard.
    2. Win32 GlobalSize + string_at + UTF-16LE — fallback if PowerShell unavailable.
    3. Win32 wstring_at — last resort fallback.
    UA: Читає текст з буфера обміну Windows. Три методи з fallback (UAC-безпечний порядок).
        Метод 1 (PowerShell) — основний: WinRT/COM API обходить UIPI між elevated/non-elevated.
        Повертає рядок без trailing null/CR/LF."""

    # Метод 1: PowerShell Get-Clipboard (ОСНОВНИЙ — обходить UIPI в UAC-контексті)
    # PowerShell використовує WinRT clipboard API, що коректно читає clipboard
    # незалежно від рівня привілеїв процесу (elevated vs non-elevated desktop).
    try:
        pwsh = os.path.join(USER_ROOT, r"apps\pwsh\pwsh.exe")
        if not os.path.exists(pwsh):
            pwsh = "powershell"
        ps_result = subprocess.run(
            [pwsh, "-NoProfile", "-NonInteractive", "-Command",
             "[Console]::OutputEncoding=[System.Text.Encoding]::UTF8; Get-Clipboard"],
            capture_output=True, timeout=5
        )
        if ps_result.returncode == 0 and ps_result.stdout:
            text = ps_result.stdout.decode('utf-8', errors='replace').rstrip('\r\n')
            if text:
                return text
    except Exception:
        pass

    # Метод 2: Win32 GlobalSize + string_at + UTF-16LE (fallback)
    # Може повертати обрізані дані в UAC elevated контексті через UIPI.
    try:
        if ctypes.windll.user32.OpenClipboard(0):  # type: ignore[attr-defined]
            try:
                h = ctypes.windll.user32.GetClipboardData(13)  # CF_UNICODETEXT
                if h:
                    ptr = ctypes.windll.kernel32.GlobalLock(h)  # type: ignore[attr-defined]
                    if ptr:
                        try:
                            size = ctypes.windll.kernel32.GlobalSize(h)  # type: ignore[attr-defined]
                            if size and size >= 2:
                                raw = ctypes.string_at(ptr, size)
                                text = raw.decode('utf-16-le', errors='ignore').rstrip('\x00\r\n')
                                if text:
                                    return text
                            # Метод 3: wstring_at як останній fallback
                            text = ctypes.wstring_at(ptr).rstrip('\r\n')
                            if text:
                                return text
                        finally:
                            ctypes.windll.kernel32.GlobalUnlock(h)  # type: ignore[attr-defined]
            finally:
                ctypes.windll.user32.CloseClipboard()  # type: ignore[attr-defined]
    except Exception:
        pass

    return ""


def _read_input_visible(prompt: str) -> str:
    """Read visible input char-by-char (for 2FA codes). Supports Backspace.
    UA: Читає видимий ввід посимвольно (для кодів 2FA). Підтримує Backspace."""
    sys.stdout.write(prompt)
    sys.stdout.flush()
    chars: list[str] = []
    while True:
        ch = msvcrt.getwch()
        if ch in ('\r', '\n'):
            sys.stdout.write('\n')
            sys.stdout.flush()
            break
        if ch == '\x08':
            if chars:
                chars.pop()
                sys.stdout.write('\b \b')
                sys.stdout.flush()
        elif ch == '\x03':
            sys.stdout.write('\n')
            sys.stdout.flush()
            return ''
        elif ch.isprintable():
            chars.append(ch)
            sys.stdout.write(ch)
            sys.stdout.flush()
    return ''.join(chars).strip()


def _getpass_win(prompt: str = "Password: ") -> str:
    """Secure password input with Ctrl+V (paste) support on Windows CMD.
    Shows '*' for each character. Supports Backspace and Ctrl+V.
    UA: Захищений ввід пароля з підтримкою Ctrl+V (вставка) у Windows CMD.
        Показує '*' для кожного символу. Підтримує Backspace та Ctrl+V."""
    sys.stdout.write(prompt)
    sys.stdout.flush()

    chars: list[str] = []
    while True:
        ch = msvcrt.getwch()

        # Enter — завершення вводу
        if ch in ('\r', '\n'):
            sys.stdout.write('\n')
            sys.stdout.flush()
            break

        # Backspace — видалення останнього символу
        if ch == '\x08':
            if chars:
                chars.pop()
                sys.stdout.write('\b \b')
                sys.stdout.flush()
            continue

        # Ctrl+V (0x16) — вставка з буфера обміну
        if ch == '\x16':
            pasted = _read_clipboard()
            if pasted:
                for pc in pasted:
                    if pc.isprintable():
                        chars.append(pc)
                        sys.stdout.write('*')
                sys.stdout.flush()
            continue

        # Ctrl+C — скасування
        if ch == '\x03':
            sys.stdout.write('\n')
            sys.stdout.flush()
            return ''

        # Звичайний друкований символ
        if ch.isprintable():
            chars.append(ch)
            sys.stdout.write('*')
            sys.stdout.flush()

    return ''.join(chars)

def _bw_clear_data(env: dict, bw_exe: str, bw_host: str) -> None:
    """Delete .bw_data/data.json to fully reset corrupted bw state, then re-configure server.
    Called after bw logout from a crypto-corrupted locked state before bw login.
    UA: Видаляє .bw_data/data.json для повного скидання пошкодженого стану bw.
        Викликається після bw logout з crypto-пошкодженого locked-стану перед bw login."""
    bw_data_dir = env.get("BITWARDENCLI_APPDATA_DIR", "")
    if bw_data_dir:
        data_json = os.path.join(bw_data_dir, "data.json")
        if os.path.exists(data_json):
            try:
                os.remove(data_json)
                log("   🗑️ .bw_data/data.json видалено (скидання пошкодженого стану)", Colors.YELLOW)
            except Exception as e:
                log(f"   ⚠️ Не вдалося видалити data.json: {e}", Colors.YELLOW)
    # Відновлюємо конфігурацію сервера після очищення
    subprocess.run(
        [bw_exe, "config", "server", bw_host],
        capture_output=True, env=env, timeout=15
    )


def _bw_get_status(bw_exe: str, env: dict) -> str:
    """Return bw vault status: 'unauthenticated' | 'locked' | 'unlocked'.
    UA: Повертає статус сховища через bw status (JSON).
        Fallback: 'unauthenticated' при будь-якій помилці."""
    try:
        result = subprocess.run(
            [bw_exe, "status"],
            capture_output=True, text=True, env=env, timeout=10
        )
        data = json.loads(result.stdout.strip())
        return data.get("status", "unauthenticated")
    except Exception:
        return "unauthenticated"


# Ключові слова crypto-помилки bw unlock (пошкоджений стан після bw lock)
_BW_CRYPTO_ERROR_KEYWORDS = ("key is not", "expected type", "decrypt", "mac failed", "invalid key")


def _is_crypto_error(err_text: str) -> bool:
    """Detect bw unlock crypto errors (corrupted state after bw lock).
    UA: Детектує crypto-помилки bw unlock — ознака пошкодженого стану після bw lock.
        Такі помилки НЕ є помилками пароля — потрібен logout → login з 2FA."""
    low = err_text.lower()
    return any(kw in low for kw in _BW_CRYPTO_ERROR_KEYWORDS)


def _bw_do_unlock(
    bw_exe: str, env: dict, master_password: str, max_attempts: int = 3
) -> tuple[str | None, bool]:
    """Unlock locked vault with master password. Up to max_attempts retries on wrong password.
    Returns: (session_token | None, needs_relogin: bool)
      needs_relogin=True  → crypto error detected, caller must do logout → login with 2FA
      needs_relogin=False → wrong password (retries exhausted) or success
    UA: Розблоковує заблокований vault майстер-паролем. До max_attempts спроб при помилці.
        Повертає (token, needs_relogin). needs_relogin=True якщо crypto-помилка."""
    for attempt in range(1, max_attempts + 1):
        if attempt > 1:
            cprint(f"   ⚠️ Невірний пароль. Спроба {attempt}/{max_attempts}:", Colors.YELLOW)
            master_password = _getpass_win("   Майстер-пароль Vaultwarden (Ctrl+V для вставки): ")
            if not master_password:
                log("⚠️ Майстер-пароль не введено. Пропускаємо Vaultwarden.", Colors.YELLOW)
                return None, False

        unlock_env = env.copy()
        unlock_env["BW_MASTER_PASS"] = master_password
        unlock_result = subprocess.run(
            [bw_exe, "unlock", "--passwordenv", "BW_MASTER_PASS", "--raw"],
            capture_output=True, text=True, env=unlock_env, timeout=15
        )
        if unlock_result.returncode == 0:
            token = unlock_result.stdout.strip()
            if token:
                log("   ✅ Vault розблоковано", Colors.GREEN)
                return token, False

        err = (unlock_result.stderr.strip() or unlock_result.stdout.strip())

        # Crypto-помилка — не помилка пароля, потрібен logout → login
        if _is_crypto_error(err):
            log(f"   ⚠️ Crypto-помилка unlock: {err}", Colors.YELLOW)
            log("   🔄 Стан vault пошкоджено після bw lock. Виконую logout → login...", Colors.CYAN)
            return None, True  # needs_relogin

        log(f"   ❌ Помилка unlock (спроба {attempt}): {err}", Colors.RED)

    log(f"❌ Vaultwarden: вичерпано {max_attempts} спроби unlock.", Colors.RED)
    return None, False


def _bw_do_login(
    bw_exe: str, env: dict,
    bw_email: str, master_password: str, bw_method: str,
    max_attempts: int = 3
) -> str | None:
    """Full login with email + master password + 2FA. Up to max_attempts retries.
    Critical: TOTP is requested immediately before bw login to avoid expiry (30s window).
    Order per attempt: [password if needed] → [email trigger if method=1] → TOTP → bw login.
    UA: Повний логін: email + майстер-пароль + 2FA. До max_attempts спроб при помилці.
        TOTP запитується безпосередньо перед bw login — мінімальна затримка між введенням і відправкою.
        Якщо master_password порожній — перепитується на першій ітерації."""
    method_name = "Authenticator App (TOTP)" if bw_method == "0" else "Email"
    cprint(f"   🔑 Автентифікація (2FA метод: {method_name})...", Colors.CYAN)

    for attempt in range(1, max_attempts + 1):
        if attempt > 1:
            cprint(f"   ⚠️ Невірний пароль або TOTP. Спроба {attempt}/{max_attempts}:", Colors.YELLOW)

        # Запитуємо пароль якщо: перша спроба і пароль порожній, або retry
        if not master_password or attempt > 1:
            master_password = _getpass_win("   Майстер-пароль Vaultwarden (Ctrl+V для вставки): ")
            if not master_password:
                log("⚠️ Майстер-пароль не введено. Пропускаємо Vaultwarden.", Colors.YELLOW)
                return None

        # Передаємо пароль через змінну середовища (безпечно, без проблем зі спецсимволами)
        login_env = env.copy()
        login_env["BW_MASTER_PASS"] = master_password

        # Email 2FA: тригер-запит → Vaultwarden надсилає код на email
        if bw_method == "1":
            cprint("   📧 Надсилання 2FA коду на email...", Colors.CYAN)
            subprocess.run(
                [bw_exe, "login", bw_email,
                 "--passwordenv", "BW_MASTER_PASS",
                 "--method", "1", "--code", "000000", "--raw"],
                capture_output=True, text=True, env=login_env, timeout=15
            )
            sys.stdout.write("   2FA код з email: ")
            sys.stdout.flush()
            totp_code = input().strip()
        else:
            # TOTP: запитуємо через input() — надійніше ніж msvcrt.getwch() для цифр
            sys.stdout.write("   TOTP код (Authenticator App): ")
            sys.stdout.flush()
            totp_code = input().strip()

        if not totp_code:
            log("⚠️ 2FA код не введено. Пропускаємо Vaultwarden.", Colors.YELLOW)
            return None

        # Одразу після введення TOTP — відправляємо login (без додаткових затримок)
        login_result = subprocess.run(
            [bw_exe, "login", bw_email,
             "--passwordenv", "BW_MASTER_PASS",
             "--method", bw_method, "--code", totp_code, "--raw"],
            capture_output=True, text=True, env=login_env, timeout=30
        )

        if login_result.returncode == 0:
            token = login_result.stdout.strip()
            if token:
                log("   ✅ Успішний вхід", Colors.GREEN)
                return token
            else:
                log("   ⚠️ RC=0 але токен порожній!", Colors.YELLOW)

        err = (login_result.stderr.strip() or login_result.stdout.strip())
        log(f"   ❌ Помилка login (спроба {attempt}): {err}", Colors.RED)

    log(f"❌ Vaultwarden: вичерпано {max_attempts} спроби login.", Colors.RED)
    return None


def _get_password_from_vaultwarden(
    bw_host: str, bw_email: str, bw_method: str, item_name: str
) -> str | None:
    """Fetch backup password from Vaultwarden via bw.exe.
    Flow (via bw status):
      unauthenticated → login (email + password + 2FA, 3 attempts)
      locked          → unlock (master password only, 3 attempts, NO 2FA)
      unlocked        → unlock --raw (get fresh session token)
    UA: Отримує пароль резервної копії з Vaultwarden через bw.exe.
        Рішення приймається на основі bw status (JSON), а не за виводом команд.
        При помилці пароля або TOTP — повторний запит (до 3 спроб)."""

    bw_exe = os.path.join(USER_ROOT, r"apps\bin\bw.exe")
    if not os.path.exists(bw_exe):
        log(f"❌ bw.exe не знайдено: {bw_exe}", Colors.RED)
        log("   Запусти Win+R → bin для встановлення Bitwarden CLI.", Colors.YELLOW)
        return None

    try:
        env = os.environ.copy()
        env["BITWARDENCLI_APPDATA_DIR"] = os.path.join(USER_ROOT, r"apps\bin\.bw_data")

        # 1. Налаштування сервера (ідемпотентно)
        log(f"🔧 Налаштування Vaultwarden: {bw_host}", Colors.CYAN)
        subprocess.run(
            [bw_exe, "config", "server", bw_host],
            capture_output=True, env=env, timeout=15
        )

        # 2. Визначаємо поточний стан vault
        vault_status = _bw_get_status(bw_exe, env)
        log(f"   ℹ️  Статус vault: {vault_status}", Colors.CYAN)

        session_token: str | None = None

        if vault_status == "unlocked":
            # Vault вже розблокований — отримуємо свіжий session token без пароля
            cprint("   🔓 Vault розблоковано. Отримую session token...", Colors.CYAN)
            unlock_result = subprocess.run(
                [bw_exe, "unlock", "--raw"],
                capture_output=True, text=True, env=env, timeout=15
            )
            if unlock_result.returncode == 0:
                session_token = unlock_result.stdout.strip() or None
            if not session_token:
                # Fallback: unlock з паролем (на випадок якщо --raw без пароля не спрацював)
                cprint(f"   Email: {bw_email}", Colors.CYAN)
                master_password = _getpass_win("   Майстер-пароль Vaultwarden (Ctrl+V для вставки): ")
                if master_password:
                    session_token, needs_relogin = _bw_do_unlock(bw_exe, env, master_password)
                    if needs_relogin:
                        subprocess.run([bw_exe, "logout"], capture_output=True, env=env, timeout=10)
                        _bw_clear_data(env, bw_exe, bw_host)
                        session_token = _bw_do_login(bw_exe, env, bw_email, master_password, bw_method)

        elif vault_status == "locked":
            # Vault заблокований — спробуємо unlock майстер-паролем (БЕЗ 2FA).
            # Якщо bw lock очистив crypto-ключі з диску → unlock поверне needs_relogin=True
            # → автоматично переходимо до повного login з 2FA.
            cprint("   🔒 Vault заблоковано. Розблокування майстер-паролем...", Colors.CYAN)
            cprint(f"   Email: {bw_email}", Colors.CYAN)
            cprint("   ⚠️  ВСТАВКА: тільки Ctrl+V ! Права кнопка миші обрізає пароль.", Colors.YELLOW)
            master_password = _getpass_win("   Майстер-пароль Vaultwarden (Ctrl+V): ")
            if not master_password:
                log("⚠️ Майстер-пароль не введено. Пропускаємо Vaultwarden.", Colors.YELLOW)
                return None
            session_token, needs_relogin = _bw_do_unlock(bw_exe, env, master_password)
            if needs_relogin:
                # Crypto-помилка: очищаємо стан і робимо повний login з 2FA.
                # Крок 1: bw logout (ігноруємо RC — може бути вже не залогінений)
                # Крок 2: видаляємо data.json — повне скидання пошкодженого стану
                # Крок 3: bw config server — відновлення конфігурації після очищення
                # Крок 4: bw login з чистого стану (пароль перепитається в _bw_do_login)
                subprocess.run([bw_exe, "logout"], capture_output=True, env=env, timeout=10)
                _bw_clear_data(env, bw_exe, bw_host)
                session_token = _bw_do_login(bw_exe, env, bw_email, "", bw_method)

        else:
            # unauthenticated — повний логін з 2FA
            # Примусовий logout + очищення data.json перед login
            # (bw може мати залишковий пошкоджений стан навіть при unauthenticated)
            subprocess.run([bw_exe, "logout"], capture_output=True, env=env, timeout=10)
            _bw_clear_data(env, bw_exe, bw_host)
            cprint(f"   Email: {bw_email}", Colors.CYAN)
            cprint("   ⚠️  ВСТАВКА: тільки Ctrl+V ! Права кнопка миші обрізає пароль.", Colors.YELLOW)
            master_password = _getpass_win("   Майстер-пароль Vaultwarden (Ctrl+V): ")
            if not master_password:
                log("⚠️ Майстер-пароль не введено. Пропускаємо Vaultwarden.", Colors.YELLOW)
                return None
            session_token = _bw_do_login(bw_exe, env, bw_email, master_password, bw_method)

        if not session_token:
            log("❌ Vaultwarden: не отримано session token.", Colors.RED)
            return None

        # 3. Синхронізація сховища — обов'язково після login/unlock
        #    без sync локальний кеш може бути порожнім (lastSync: null)
        #    → bw get item повертає "Not found" навіть якщо запис існує
        cprint("   🔄 Синхронізація сховища (bw sync)...", Colors.CYAN)
        sync_result = subprocess.run(
            [bw_exe, "sync", "--session", session_token],
            capture_output=True, text=True, env=env, timeout=30
        )
        if sync_result.returncode != 0:
            log(f"   ⚠️ bw sync попередження: {sync_result.stderr.strip()}", Colors.YELLOW)
        else:
            log("   ✅ Синхронізацію завершено", Colors.GREEN)

        # 4. Отримуємо запис за назвою
        cprint(f"   🔍 Пошук запису: {item_name}", Colors.CYAN)
        get_result = subprocess.run(
            [bw_exe, "get", "item", item_name, "--session", session_token],
            capture_output=True, text=True, env=env, timeout=15
        )

        if get_result.returncode != 0:
            log(f"❌ Vaultwarden: запис '{item_name}' не знайдено.", Colors.RED)
            log(f"   {get_result.stderr.strip()}", Colors.YELLOW)
            _bw_logout(bw_exe, env)
            return None

        item_data = json.loads(get_result.stdout)
        backup_password: str | None = item_data.get("login", {}).get("password")

        if not backup_password:
            log(f"❌ Vaultwarden: поле 'password' порожнє у записі '{item_name}'.", Colors.RED)
            _bw_logout(bw_exe, env)
            return None

        log(f"✅ Пароль отримано з Vaultwarden (запис: {item_name})", Colors.GREEN)
        _bw_logout(bw_exe, env)
        return backup_password

    except subprocess.TimeoutExpired:
        log("❌ Vaultwarden: timeout. Перевір доступність сервера.", Colors.RED)
        return None
    except json.JSONDecodeError as e:
        log(f"❌ Vaultwarden: помилка парсингу відповіді: {e}", Colors.RED)
        return None
    except Exception as e:
        log(f"❌ Vaultwarden: непередбачена помилка: {e}", Colors.RED)
        return None

def _bw_logout(bw_exe: str, env: dict) -> None:
    """Lock Bitwarden vault after use (does not log out, just locks session).
    UA: Блокує сховище після використання (не виходить, лише блокує сесію)."""
    try:
        subprocess.run([bw_exe, "lock"], capture_output=True, env=env, timeout=10)
    except Exception:
        pass

def load_password() -> str | None:
    """Determine password source from .env and return the backup password.
    Mode 1: CHROME_BACKUP_PASSWORD present → use directly.
    Mode 2: BW_HOST + BW_EMAIL + BW_ITEM_NAME present → fetch from Vaultwarden.
    UA: Визначає джерело пароля з .env і повертає пароль резервної копії.
        Режим 1: CHROME_BACKUP_PASSWORD є → використовує напряму.
        Режим 2: BW_HOST + BW_EMAIL + BW_ITEM_NAME є → отримує з Vaultwarden."""
    env_vars = _parse_env_file()

    # --- Режим 1: прямий пароль ---
    direct_pass = env_vars.get("CHROME_BACKUP_PASSWORD", "").strip()
    if direct_pass:
        log("🔑 Режим пароля: прямий (.env → CHROME_BACKUP_PASSWORD)", Colors.CYAN)
        return direct_pass

    # --- Режим 2: Vaultwarden (інтерактивний вхід + 2FA) ---
    bw_host = env_vars.get("BW_HOST", "").strip()
    bw_email = env_vars.get("BW_EMAIL", "").strip()
    bw_method = env_vars.get("BW_METHOD", "1").strip()
    bw_item = env_vars.get("BW_ITEM_NAME", "").strip()

    if bw_host and bw_email and bw_item:
        log("🔑 Режим пароля: Vaultwarden (bw.exe, інтерактивний вхід)", Colors.CYAN)
        return _get_password_from_vaultwarden(bw_host, bw_email, bw_method, bw_item)

    # --- Жоден режим не налаштовано ---
    if not os.path.exists(ENV_FILE):
        log("⚠️ .env не знайдено. Резервна копія буде БЕЗ шифрування!", Colors.RED)
    else:
        log("⚠️ .env: жоден режим пароля не налаштовано. Резервна копія БЕЗ шифрування!", Colors.RED)
        log("   Додай CHROME_BACKUP_PASSWORD або BW_HOST+BW_EMAIL+BW_METHOD+BW_ITEM_NAME у .env", Colors.YELLOW)
    return None

def find_7zip_exe():
    candidates = [
        os.path.join(SEVEN_ZIP_DIR, "7za.exe"),
        os.path.join(SEVEN_ZIP_DIR, "7z.exe"),
        os.path.join(SEVEN_ZIP_DIR, "bin", "7z.exe"),
        os.path.join(SEVEN_ZIP_DIR, "bin", "7za.exe"),
    ]
    for path in candidates:
        if os.path.exists(path): return path
    files = glob.glob(os.path.join(SEVEN_ZIP_DIR, "**", "7z*.exe"), recursive=True)
    if files:
        files.sort(key=len)
        return files[0]
    return None

ZIP_EXE = None
BACKUP_PASS = None

# --- ФУНКЦІОНАЛ ---

def ensure_in_system_path() -> None:
    """Check if capsule paths are in system PATH; run _fix_path.ps1 via UAC if not.
    UA: Перевіряє наявність capsule-шляхів у системному PATH.
        Якщо apps/7zip/ відсутній — запускає _fix_path.ps1 з правами адміністратора.
    """
    cprint("-" * 50, Colors.BLUE)
    log("🔧 ПЕРЕВІРКА СИСТЕМНОГО PATH", Colors.HEADER)

    ps_script = os.path.join(USER_ROOT, r"devops\pathupdate\fix_path.ps1")
    if not os.path.exists(ps_script):
        log("   ⚠️ fix_path.ps1 не знайдено, пропускаємо.", Colors.YELLOW)
        return

    try:
        import winreg  # type: ignore[import]
        key = winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment",
            0, winreg.KEY_READ
        )
        current_path, _ = winreg.QueryValueEx(key, "Path")
        winreg.CloseKey(key)
        entries = [e.rstrip('\\').strip() for e in current_path.split(';') if e.strip()]
        sevenzip_norm = os.path.join(USER_ROOT, r"apps\7zip").rstrip('\\')
        if sevenzip_norm in entries:
            log("   ✅ Capsule PATH вже зареєстровано в системі.", Colors.GREEN)
            return
    except Exception:
        pass

    log("   ℹ️  Capsule PATH відсутній. Запускаю реєстрацію (UAC)...", Colors.YELLOW)
    pwsh = os.path.join(USER_ROOT, r"apps\pwsh\pwsh.exe")
    if not os.path.exists(pwsh):
        pwsh = "pwsh"
    try:
        subprocess.run(
            [pwsh, "-NoProfile", "-Command",
             f"Start-Process '{pwsh}' -Verb RunAs -Wait "
             f"-ArgumentList '-NoProfile -ExecutionPolicy Bypass -File \"{ps_script}\" -AutoClose'"],
            timeout=60
        )
        log("   ✅ PATH оновлено. Перезапусти термінал для застосування.", Colors.GREEN)
    except Exception as e:
        log(f"   ⚠️ Не вдалося оновити PATH: {e}", Colors.YELLOW)
        log(f"   ℹ️  Запусти вручну: {ps_script}", Colors.CYAN)

def _rotate_log_if_needed() -> None:
    """If active log > 50 MB → rename to _part2, _part3... (never delete current day).
    UA: Якщо активний лог > 50 MB → перейменовує у _part2, _part3... Поточний день не видаляється."""
    max_bytes = 50 * 1024 * 1024  # 50 MB
    try:
        if not os.path.exists(LOG_FILE):
            return
        if os.path.getsize(LOG_FILE) < max_bytes:
            return
        base = LOG_FILE[:-4]  # strip .log
        part = 2
        while os.path.exists(f"{base}_part{part}.log"):
            part += 1
        os.rename(LOG_FILE, f"{base}_part{part}.log")
        cprint(f"   ♻️ Лог ротовано: {os.path.basename(base)}_part{part}.log", Colors.YELLOW)
    except Exception:
        pass


def cleanup_old_logs(days: int = 7, max_size_mb: float = 50.0) -> None:
    """Remove log files older than `days` days. Never deletes today's log.
    Active log >50 MB is rotated to _part file by _rotate_log_if_needed().
    UA: Видаляє лог-файли старші за `days` днів. Поточний день НІКОЛИ не видаляється.
        Стандарт капсули: 7 днів. Ротація за розміром — через _rotate_log_if_needed()."""
    log("🧹 Перевірка старих логів...", Colors.CYAN)
    _rotate_log_if_needed()
    today_str = datetime.date.today().strftime("%Y-%m-%d")
    now = time.time()
    cutoff = now - (days * 86400)
    log_files = glob.glob(os.path.join(LOG_DIR, "*.log"))
    deleted = 0
    for f in log_files:
        try:
            # Захист поточного дня — ніколи не видаляємо
            if today_str in os.path.basename(f):
                continue
            stat = os.stat(f)
            if stat.st_mtime < cutoff:
                os.remove(f)
                deleted += 1
                log(f"   🗑️ Видалено лог (застарілий): {os.path.basename(f)}", Colors.YELLOW)
        except Exception:
            pass
    if deleted > 0:
        log(f"✅ Очищено логів: {deleted}", Colors.GREEN)
    else:
        log("✨ Старих логів немає.", Colors.GREEN)

def close_chrome_gentle():
    log("⏳ Прошу Chrome закритися...", Colors.CYAN)
    subprocess.run("taskkill /IM chrome.exe", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run("taskkill /IM GoogleChromePortable.exe", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for i in range(15):
        running = False
        for proc in psutil.process_iter(['name']):
            try:
                if proc.info['name'].lower() in ['chrome.exe', 'googlechromeportable.exe']:
                    running = True
                    break
            except: pass
        if not running:
            log("✅ Chrome успішно закрився.", Colors.GREEN)
            time.sleep(1)
            return
        time.sleep(1)
    log("⚠️ Завершую Chrome примусово.", Colors.YELLOW)
    subprocess.run("taskkill /F /IM chrome.exe", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run("taskkill /F /IM GoogleChromePortable.exe", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(2)

def clean_garbage():
    profile_path = os.path.join(CHROME_DIR, r"Data\profile")
    if not os.path.exists(profile_path): return
    targets = [
        r"Default\Cache", r"Default\Code Cache", r"Default\GPUCache",
        r"Default\ShaderCache", r"Default\Service Worker\CacheStorage",
        r"Default\Service Worker\ScriptCache"
    ]
    log("🧹 Аналіз сміття...", Colors.CYAN)
    size_before = 0
    for t in targets: size_before += get_dir_size_mb(os.path.join(profile_path, t))
    if size_before == 0:
        log("✨ Система чиста.", Colors.GREEN)
        return
    for target in targets:
        try: shutil.rmtree(os.path.join(profile_path, target), ignore_errors=True)
        except: pass
    size_after = 0
    for t in targets: size_after += get_dir_size_mb(os.path.join(profile_path, t))
    log(f"♻️ Видалено сміття: {size_before - size_after:.1f} MB", Colors.GREEN)

def manage_backups():
    if not ZIP_EXE: raise FileNotFoundError("7-Zip not found")
    if not os.path.exists(BACKUP_ROOT): os.makedirs(BACKUP_ROOT)

    # Рахуємо розмір ДО архівації (без кешу)
    cprint("📊 Підрахунок розміру файлів...", Colors.CYAN)
    original_bytes = get_clean_dir_size(CHROME_DIR)

    timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    backup_name = f"Chrome_Backup_{timestamp}.7z"
    backup_path = os.path.join(BACKUP_ROOT, backup_name)

    log(f"💾 Створення бекапу: {backup_name}", Colors.BLUE)

    # ЗМІНЕНО: -mx3 (Fast) замість -mx5
    cmd = [ZIP_EXE, "a", backup_path, CHROME_DIR, "-mx3", "-mmt=on"]
    cmd.extend(["-xr!Cache", "-xr!Code Cache", "-xr!GPUCache", "-bsp1"])
    if BACKUP_PASS:
        log("🔒 Шифрування (AES-256)", Colors.CYAN)
        cmd.extend([f"-p{BACKUP_PASS}", "-mhe=on"])
    else:
        log("⚠️ БЕЗ ПАРОЛЯ!", Colors.RED)

    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True, encoding='utf-8', errors='ignore')
    if process.stdout is None:
        log("❌ Не вдалося отримати вивід 7-Zip.", Colors.RED)
        return

    last_percent = -1
    while True:
        try:
            line = process.stdout.readline()
            if not line and process.poll() is not None:
                break
            if line:
                match = re.search(r"\s(\d+)%", line)
                if match:
                    percent = int(match.group(1))
                    if percent != last_percent:
                        bars = int(percent / 5)
                        bar_viz = '=' * bars + '.' * (20 - bars)
                        sys.stdout.write(f"\r{Colors.YELLOW}Архівація: [{bar_viz}] {percent}%{Colors.RESET}")
                        sys.stdout.flush()
                        last_percent = percent
        except Exception as e:
            log(f"❌ Помилка читання виводу 7-Zip: {e}", Colors.RED)
            break
    print("")

    if process.returncode == 0:
        log("✅ Бекап готовий!", Colors.GREEN)

        # СТАТИСТИКА
        try:
            compressed_bytes = os.path.getsize(backup_path)
            orig_mb = original_bytes / (1024*1024)
            comp_mb = compressed_bytes / (1024*1024)
            # Якщо раптом розміри криві, уникнути ділення на нуль
            if original_bytes > 0:
                saved_percent = 100 - (compressed_bytes / original_bytes * 100)
            else:
                saved_percent = 0

            cprint(f"\n📊 ЗВІТ БЕКАПУ:", Colors.HEADER)
            cprint(f"📂 Оригінал (без кешу): {orig_mb:.2f} MB", Colors.CYAN)
            cprint(f"📦 Архів (.7z):        {comp_mb:.2f} MB", Colors.CYAN)
            cprint(f"📉 Ефективність:       {saved_percent:.1f}% (зекономлено місця)", Colors.GREEN)
            cprint("-" * 30, Colors.BLUE)

        except Exception as e:
            log(f"⚠️ Не вдалося порахувати статистику: {e}", Colors.YELLOW)

    else:
        log("❌ Помилка бекапу.", Colors.RED)

    _rotate_backups()


def _rotate_backups() -> None:
    """Rotate backups: 7 daily + 4 weekly (best per ISO-week). Standard capsule policy.

    UA: Алгоритм:
        1. Групуємо файли по даті (YYYY-MM-DD з імені файлу).
        2. Для кожної дати залишаємо лише ОСТАННІЙ файл (дублікати за день → видалити).
        3. Daily window  (останні 7 днів включно з сьогодні): зберігаємо всі унікальні дні.
        4. Weekly window (від 8-го до 28-го дня): для кожного ISO-тижня зберігаємо
           НАЙНОВІШИЙ файл того тижня (не тільки понеділки — бекап міг не потрапити на пн).
        5. Все що старше 28 днів — видаляємо.
        6. Сьогоднішній файл НІКОЛИ не видаляємо (захист від race condition).
    """
    log("🧹 Ротація резервних копій (7 щоденних + 4 тижневих)...", Colors.CYAN)
    files = sorted(glob.glob(os.path.join(BACKUP_ROOT, "Chrome_Backup_*.7z")))
    today = datetime.date.today()

    # --- Крок 1: групуємо по даті, залишаємо лише останній файл за кожен день ---
    backups_by_date: dict[datetime.date, str] = {}
    for f in files:
        m = re.search(r"(\d{4}-\d{2}-\d{2})", os.path.basename(f))
        if m:
            d = datetime.datetime.strptime(m.group(1), "%Y-%m-%d").date()
            if d not in backups_by_date or f > backups_by_date[d]:
                backups_by_date[d] = f

    # Дублікати за той самий день (старіші) — видаляємо одразу
    deleted = 0
    all_files_set = set(files)
    kept_best = set(backups_by_date.values())
    for f in all_files_set - kept_best:
        try:
            os.remove(f)
            deleted += 1
            log(f"      🗑️ {os.path.basename(f)}", Colors.YELLOW)
        except Exception:
            pass

    # --- Крок 2: визначаємо вікна ---
    daily_cutoff  = today - datetime.timedelta(days=7)   # включно: today-7 .. today
    weekly_cutoff = today - datetime.timedelta(days=28)  # включно: today-28 .. today-8

    # Для weekly: знаходимо найновіший файл кожного ISO-тижня у вікні
    week_best: dict[tuple[int, int], tuple[datetime.date, str]] = {}
    for date_obj, fpath in backups_by_date.items():
        if weekly_cutoff <= date_obj < daily_cutoff:
            iso_year, iso_week, _ = date_obj.isocalendar()
            key = (iso_year, iso_week)
            if key not in week_best or date_obj > week_best[key][0]:
                week_best[key] = (date_obj, fpath)
    weekly_keep: set[str] = {fpath for _, (_, fpath) in week_best.items()}

    # --- Крок 3: фінальне рішення по кожному файлу ---
    for date_obj, fpath in backups_by_date.items():
        if date_obj == today:
            continue  # сьогоднішній — недоторканний
        if date_obj >= daily_cutoff:
            continue  # daily window — зберігаємо
        if fpath in weekly_keep:
            continue  # кращий за свій тиждень — зберігаємо
        try:
            os.remove(fpath)
            deleted += 1
            log(f"      🗑️ {os.path.basename(fpath)}", Colors.YELLOW)
        except Exception:
            pass

    if deleted:
        log(f"   🗑️ Видалено застарілих резервних копій: {deleted}", Colors.YELLOW)
    else:
        log("   ✨ Зайвих резервних копій немає.", Colors.GREEN)

def get_installed_version():
    if not os.path.exists(APP_INFO): return "0.0.0.0"
    config = configparser.ConfigParser()
    try:
        config.read(APP_INFO, encoding='utf-8')
        if 'Version' in config and 'PackageVersion' in config['Version']:
            return config['Version']['PackageVersion']
    except: pass
    return "0.0.0.0"

def check_online_version_and_download(current_ver):
    cprint("-" * 30, Colors.BLUE)
    log("🌍 ПЕРЕВІРКА ОНЛАЙН (PortableApps.com)", Colors.HEADER)
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        resp = requests.get(PORTABLEAPPS_URL, headers=headers, timeout=10)
        resp.raise_for_status()

        soup = BeautifulSoup(resp.text, 'html.parser')
        version_pattern = re.compile(r"Version\s+([\d\.]+)\s+for\s+Windows")
        online_ver_str = "0.0.0.0"
        text_match = version_pattern.search(soup.get_text())
        if text_match: online_ver_str = text_match.group(1)
        else:
            log("⚠️ Не вдалося знайти номер версії на сторінці.", Colors.RED)
            return

        log(f"ℹ️  Встановлена: {current_ver}", Colors.CYAN)
        log(f"ℹ️  На сайті:    {online_ver_str}", Colors.CYAN)

        v_curr = version.parse(current_ver)
        v_online = version.parse(online_ver_str)

        if v_online <= v_curr:
            log("✅ У вас остання версія.", Colors.GREEN)
            return

        log(f"🚀 Знайдено нову версію! Починаю завантаження...", Colors.HEADER)

        # Крок 1: знаходимо href /downloading/?a=...&f=<filename> на сторінці застосунку
        downloading_href: str = ""
        for a in soup.find_all('a', href=True):
            href = str(a.get('href', ''))
            if href.startswith('/downloading/') and 'GoogleChromePortable' in href:
                downloading_href = href
                break

        if not downloading_href:
            log("❌ Не знайдено посилання /downloading/ на сторінці PortableApps.", Colors.RED)
            return

        downloading_url = urljoin("https://portableapps.com", downloading_href)

        # Ім'я файлу беремо з параметра f= у href
        file_name_match = re.search(r'[?&]f=([^&]+)', downloading_href)
        file_name = file_name_match.group(1) if file_name_match else f"GoogleChromePortable_{online_ver_str}_online.paf.exe"

        # Крок 2: завантажуємо /downloading/ → парсимо href /redir2/?a=...&f=<filename>
        log(f"   🔍 Отримую redirect URL з: {downloading_url}", Colors.CYAN)
        dl_page = requests.get(downloading_url, headers=headers, timeout=10)
        dl_page.raise_for_status()
        dl_soup = BeautifulSoup(dl_page.text, 'html.parser')

        redir2_href: str = ""
        for a in dl_soup.find_all('a', href=True):
            href = str(a.get('href', ''))
            if href.startswith('/redir2/') and 'GoogleChromePortable' in href:
                redir2_href = href
                break

        if not redir2_href:
            # Fallback: шукаємо в JS (window.location = "/redir2/...")
            js_match = re.search(r'window\.location\s*=\s*["\'](/redir2/[^"\']+)["\']', dl_page.text)
            if js_match:
                redir2_href = js_match.group(1)

        if not redir2_href:
            log("❌ Не знайдено /redir2/ URL на сторінці /downloading/.", Colors.RED)
            return

        download_link = urljoin("https://portableapps.com", redir2_href)
        save_path = os.path.join(DOWNLOADS_DIR, file_name)
        log(f"⬇️  Завантаження з: {download_link}", Colors.BLUE)

        with requests.get(download_link, stream=True, headers=headers, allow_redirects=True) as r:
            r.raise_for_status()
            total_size = int(r.headers.get('content-length', 0))
            downloaded = 0
            with open(save_path, 'wb') as f:
                for chunk in r.iter_content(chunk_size=8192):
                    f.write(chunk)
                    downloaded += len(chunk)
                    if total_size > 0:
                        percent = int(downloaded * 100 / total_size)
                        bars = int(percent / 5)
                        bar_viz = '=' * bars + '.' * (20 - bars)
                        sys.stdout.write(f"\r{Colors.YELLOW}Download: [{bar_viz}] {percent}%{Colors.RESET}")
                        sys.stdout.flush()
        print("")
        log(f"✅ Файл збережено: {file_name}", Colors.GREEN)

        log(f"⚙️ Встановлення оновлення (NSIS /S silent mode)...", Colors.HEADER)
        # _online.paf.exe — це ОНЛАЙН-стаб NSIS-інсталятора.
        # Він НЕ є стандартним NSIS-архівом → 7-Zip не може його розпакувати (RC=2).
        # Рішення: запускаємо з NSIS-прапором /S (suppress all dialogs, включно з мовою)
        # та /D=<destination> (абсолютний шлях без лапок — NSIS вимога).
        # Інсталятор сам завантажує Chrome і розпаковує у CHROME_DIR.
        # Data/ не зачіпається — PortableApps оновлює лише App/ та бінарники.
        log(f"   📂 Destination: {CHROME_DIR}", Colors.CYAN)
        log(f"   ⏳ Завантаження Chrome (онлайн-інсталятор)... це може зайняти кілька хвилин.", Colors.YELLOW)
        install_result = subprocess.run(
            [save_path, "/S", f"/D={CHROME_DIR}"],
            capture_output=True, text=True, encoding='utf-8', errors='ignore',
            timeout=600  # 10 хвилин — онлайн-інсталятор завантажує Chrome (~100 MB)
        )
        if install_result.returncode != 0:
            err_msg = (install_result.stderr.strip() or install_result.stdout.strip() or
                       f"RC={install_result.returncode}")
            log(f"❌ Помилка встановлення (RC={install_result.returncode}): {err_msg}", Colors.RED)
            raise RuntimeError(f"NSIS install failed RC={install_result.returncode}")

        log("✅ Оновлення успішно встановлено (без діалогів)!", Colors.GREEN)

        try:
            dest = os.path.join(BACKUP_ROOT, "Installers_Archive", file_name)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            if os.path.exists(dest): os.remove(dest)
            shutil.move(save_path, dest)
            log("📦 Інсталятор переміщено в архів.", Colors.YELLOW)
        except: pass

    except Exception as e:
        log(f"❌ Помилка авто-оновлення: {e}", Colors.RED)

def main():
    global ZIP_EXE, BACKUP_PASS
    os.system('cls' if os.name == 'nt' else 'clear')
    print("\n")
    cprint("="*50, Colors.HEADER)
    cprint(f"🚀 MNT: CHROME PORTABLE (AUTO-PILOT v{__version__})", Colors.HEADER)
    cprint(f"   Hash: {get_manager_hash()}", Colors.BLUE)
    cprint("="*50 + "\n", Colors.HEADER)

    # Крок 1: PATH — щоб bw.exe та інші інструменти були доступні
    ensure_in_system_path()

    # Крок 2: 7-Zip — потрібен для резервних копій
    ZIP_EXE = find_7zip_exe()
    if not ZIP_EXE:
        log("❌ 7-Zip не знайдено! Запусти Win+R → 7zip", Colors.RED)
        input("Enter to exit...")
        sys.exit(1)

    # Крок 3: Пароль — bw.exe вже в PATH після кроку 1
    BACKUP_PASS = load_password()

    try:
        close_chrome_gentle()
        cleanup_old_logs(7)
        clean_garbage()
        manage_backups()

        current_ver = get_installed_version()
        check_online_version_and_download(current_ver)

    except Exception as e:
        log(f"❌ ERROR: {e}", Colors.RED)
        input("Enter...")

    cprint("-" * 30, Colors.BLUE)
    log("🌐 Запуск Chrome...", Colors.GREEN)
    subprocess.Popen([CHROME_EXE], creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP, close_fds=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    elapsed = time.time() - START_TIME
    cprint(f"\n⏱️  Час виконання: {elapsed:.1f} сек", Colors.BLUE)

    print("\n")
    for i in range(30, 0, -1):
        sys.stdout.write(f"\r{Colors.CYAN}Автозакриття через {i} с... {Colors.RESET}")
        sys.stdout.flush()
        time.sleep(1)
    sys.stdout.write(f"\r{Colors.CYAN}Автозакриття через 0 с...  {Colors.RESET}   \n")
    sys.stdout.flush()
    sys.exit(0)

if __name__ == "__main__":
    main()
