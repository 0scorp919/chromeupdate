# -*- coding: utf-8 -*-
"""
Діагностичний тест bw login з TOTP.
Запуск: python bw_test.py
"""
import os
import sys
import subprocess
import json
import msvcrt
import ctypes

USER_ROOT = r"C:\!Oleksii_Rovnianskyi"
BW_EXE = os.path.join(USER_ROOT, r"apps\bin\bw.exe")
BW_DATA = os.path.join(USER_ROOT, r"apps\bin\.bw_data")
BW_HOST = "https://pass.sysadmin.express"
BW_EMAIL = "oleksii.rovnianskyi@gmail.com"

env = os.environ.copy()
env["BITWARDENCLI_APPDATA_DIR"] = BW_DATA

print(f"[1] bw.exe: {BW_EXE}")
print(f"[2] BW_DATA: {BW_DATA}")
print()

# Налаштування сервера
print("[3] bw config server...")
r = subprocess.run([BW_EXE, "config", "server", BW_HOST],
                   capture_output=True, text=True, env=env, timeout=15)
print(f"    RC={r.returncode} OUT={r.stdout.strip()!r} ERR={r.stderr.strip()!r}")

# Статус
print("[4] bw status...")
r = subprocess.run([BW_EXE, "status"],
                   capture_output=True, text=True, env=env, timeout=10)
print(f"    RC={r.returncode} OUT={r.stdout.strip()!r}")
try:
    status_data = json.loads(r.stdout.strip())
    print(f"    STATUS={status_data.get('status')!r}")
except Exception as e:
    print(f"    JSON parse error: {e}")

# Logout (примусово очищаємо стан)
print("[5] bw logout (примусово)...")
r = subprocess.run([BW_EXE, "logout"],
                   capture_output=True, text=True, env=env, timeout=10)
print(f"    RC={r.returncode} OUT={r.stdout.strip()!r} ERR={r.stderr.strip()!r}")

# Видаляємо data.json для чистого стану
data_json = os.path.join(BW_DATA, "data.json")
if os.path.exists(data_json):
    os.remove(data_json)
    print(f"    data.json видалено")

# bw config server після очищення
subprocess.run([BW_EXE, "config", "server", BW_HOST],
               capture_output=True, env=env, timeout=15)

# Статус після logout
print("[6] bw status після logout...")
r = subprocess.run([BW_EXE, "status"],
                   capture_output=True, text=True, env=env, timeout=10)
print(f"    RC={r.returncode} OUT={r.stdout.strip()!r}")

# ─── ТЕСТ БУФЕРА ОБМІНУ ───────────────────────────────────────────────────────
print()
print("=" * 60)
print("ТЕСТ БУФЕРА ОБМІНУ (скопіюй пароль перед запуском)")
print("=" * 60)

def read_clipboard_raw() -> str:
    """Читає буфер обміну через GlobalSize + string_at + UTF-16LE (новий метод)."""
    try:
        ctypes.windll.user32.OpenClipboard(0)
        h = ctypes.windll.user32.GetClipboardData(13)  # CF_UNICODETEXT
        if not h:
            return ""
        ptr = ctypes.windll.kernel32.GlobalLock(h)
        if not ptr:
            return ""
        size = ctypes.windll.kernel32.GlobalSize(h)
        raw = ctypes.string_at(ptr, size)
        ctypes.windll.kernel32.GlobalUnlock(h)
        result = raw.decode('utf-16-le', errors='ignore').rstrip('\x00\r\n')
        return result
    except Exception as e:
        print(f"    CLIPBOARD ERROR: {e}")
        return ""
    finally:
        try:
            ctypes.windll.user32.CloseClipboard()
        except Exception:
            pass

def read_clipboard_old() -> str:
    """Старий метод через wstring_at (для порівняння)."""
    try:
        ctypes.windll.user32.OpenClipboard(0)
        h = ctypes.windll.user32.GetClipboardData(13)
        if not h:
            return ""
        ptr = ctypes.windll.kernel32.GlobalLock(h)
        if not ptr:
            return ""
        result = ctypes.wstring_at(ptr)
        ctypes.windll.kernel32.GlobalUnlock(h)
        return result
    except Exception as e:
        print(f"    CLIPBOARD OLD ERROR: {e}")
        return ""
    finally:
        try:
            ctypes.windll.user32.CloseClipboard()
        except Exception:
            pass

print()
print("Переконайся що пароль скопійовано в буфер обміну, потім натисни Enter...")
input()

new_val = read_clipboard_raw()
old_val = read_clipboard_old()

print(f"  [НОВИЙ GlobalSize] len={len(new_val)}  first3={new_val[:3]!r}  last3={new_val[-3:]!r}")
print(f"  [СТАРИЙ wstring_at] len={len(old_val)}  first3={old_val[:3]!r}  last3={old_val[-3:]!r}")

if new_val == old_val:
    print("  ✅ Обидва методи дають однаковий результат")
else:
    print("  ⚠️  РІЗНИЦЯ між методами!")
    print(f"  Новий: {new_val!r}")
    print(f"  Старий: {old_val!r}")

print()
print("=" * 60)

# ─── ВВІД ПАРОЛЯ ─────────────────────────────────────────────────────────────

def getpass_win(prompt):
    """Новий метод з GlobalSize."""
    sys.stdout.write(prompt)
    sys.stdout.flush()
    chars = []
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
        elif ch == '\x16':
            try:
                ctypes.windll.user32.OpenClipboard(0)
                h = ctypes.windll.user32.GetClipboardData(13)
                if h:
                    ptr = ctypes.windll.kernel32.GlobalLock(h)
                    if ptr:
                        size = ctypes.windll.kernel32.GlobalSize(h)
                        raw = ctypes.string_at(ptr, size)
                        ctypes.windll.kernel32.GlobalUnlock(h)
                        pasted = raw.decode('utf-16-le', errors='ignore').rstrip('\x00\r\n')
                        for pc in pasted:
                            if pc.isprintable():
                                chars.append(pc)
                                sys.stdout.write('*')
                        sys.stdout.flush()
            except Exception as e:
                sys.stdout.write(f'[ERR:{e}]')
                sys.stdout.flush()
            finally:
                try:
                    ctypes.windll.user32.CloseClipboard()
                except Exception:
                    pass
        elif ch == '\x03':
            sys.stdout.write('\n')
            return ''
        elif ch.isprintable():
            chars.append(ch)
            sys.stdout.write('*')
            sys.stdout.flush()
    return ''.join(chars)

master_pass = getpass_win("[7] Майстер-пароль (Ctrl+V для вставки): ")
print(f"    len={len(master_pass)}  first3={master_pass[:3]!r}  last3={master_pass[-3:]!r}")

# Читаємо TOTP через input()
sys.stdout.write("[8] TOTP код: ")
sys.stdout.flush()
totp = input().strip()
print(f"    TOTP: {totp!r} (len={len(totp)})")

# Виконуємо bw login
print()
print("[9] bw login...")
login_env = env.copy()
login_env["BW_MASTER_PASS"] = master_pass

cmd = [BW_EXE, "login", BW_EMAIL,
       "--passwordenv", "BW_MASTER_PASS",
       "--method", "0", "--code", totp, "--raw"]

r = subprocess.run(cmd, capture_output=True, text=True, env=login_env, timeout=30)
print(f"    RC={r.returncode}")
print(f"    STDOUT={r.stdout.strip()!r}")
print(f"    STDERR={r.stderr.strip()!r}")

if r.returncode == 0:
    print("    ✅ LOGIN OK!")
else:
    print("    ❌ LOGIN FAILED")
    print()
    print("[10] Спробуємо bw login БЕЗ --raw для повного виводу...")
    cmd2 = [BW_EXE, "login", BW_EMAIL,
            "--passwordenv", "BW_MASTER_PASS",
            "--method", "0", "--code", totp]
    r2 = subprocess.run(cmd2, capture_output=True, text=True, env=login_env, timeout=30)
    print(f"    RC={r2.returncode}")
    print(f"    STDOUT={r2.stdout.strip()!r}")
    print(f"    STDERR={r2.stderr.strip()!r}")

input("\nEnter для виходу...")
