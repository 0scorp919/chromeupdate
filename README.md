# Chrome Portable Manager

Менеджер автооновлення, резервного копіювання та запуску Chrome Portable у Autonomous Capsule.

**Поточна версія:** `chrome_manager.py` v9.4.15

## Запуск

```
Win+R → chrome
```

Або напряму:

```
tags\chrome.bat
```

Або портативний лаунчер (GitHub-ready):

```
devops\chromeupdate\chrome_launcher.bat
```

## Портативність

`chrome_manager.py` v9.4.15 використовує `CAPSULE_ROOT` auto-detect — жодних хардкодованих шляхів:

```python
SCRIPT_DIR   = Path(__file__).resolve().parent
CAPSULE_ROOT = SCRIPT_DIR.parent.parent  # chromeupdate/ → devops/ → CAPSULE_ROOT/
USER_ROOT    = str(CAPSULE_ROOT)         # зворотна сумісність з Vaultwarden-стеком
```

Проект працює з будь-якого розташування capsule без змін коду.

## Портативний лаунчер (GitHub-ready)

`chrome_launcher.bat` — лаунчер для публікації проекту на GitHub:

- Auto-detect `CAPSULE_ROOT` від `%~dp0` (два рівні вгору: `chromeupdate\` → `devops\` → `CAPSULE_ROOT\`)
- Без хардкодованих шляхів — працює з будь-якого розташування capsule
- UAC elevation, перевірки безпеки (Python + скрипт), передача `%*` аргументів
- Виводить `Capsule: %CAPSULE_ROOT%` для підтвердження auto-detect

Відмінність від `tags/chrome.bat`: системний лаунчер (`tags/`) містить один рівень вгору і не публікується на GitHub; `chrome_launcher.bat` — GitHub-ready, лежить поруч з менеджером.

## Алгоритм роботи

1. **Перевірка системного PATH** — `apps/7zip/`, `apps/bin/` у HKLM PATH, UAC → `fix_path.ps1 -AutoClose`
2. **Пошук 7-Zip** — `apps/7zip/7za.exe` (потрібен для резервних копій)
3. **Визначення пароля** — `.env` або Vaultwarden (інтерактивний вхід з 2FA)
4. **Закриття Chrome** — м'яке (15 сек) → примусове
5. **Очищення логів** — видалення файлів старших за 7 днів; ротація активного лога (>50 MB → part-файл); поточний день НІКОЛИ не видаляється
6. **Очищення кешу** — Cache, Code Cache, GPUCache, Service Worker
7. **Резервна копія** — AES-256 шифрування через 7-Zip:
   - Виключення кеш-директорій
   - Прогрес-бар архівації
   - Статистика стиснення
   - Ротація: 7 щоденних + 4 тижневих (понеділки)
8. **Перевірка оновлення** — парсинг PortableApps.com
9. **Оновлення** (якщо знайдено нову версію):
   - Завантаження `.paf.exe` з прогрес-баром
   - Тихе встановлення NSIS `/S /D=<destination>` (без діалогів)
   - Архівування інсталятора
10. **Запуск Chrome** — відв'язка від консолі через `DETACHED_PROCESS`

## Структура файлів

```
devops/chromeupdate/
  chrome_manager.py    — головний менеджер (v9.4.15)
  chrome_launcher.bat  — портативний лаунчер (GitHub-ready)
  .env                 — конфігурація пароля (gitignored)
  .env.example         — шаблон змінних середовища
  .gitignore           — виключення для Git
  README.md            — ця документація

tags/
  chrome.bat           — системний лаунчер (UAC elevation → chrome_manager.py)

backups/chrome/
  Chrome_Backup_YYYY-MM-DD_HH-MM-SS.7z   — резервні копії (ротація)
  Installers_Archive/                     — архів інсталяторів

logs/chromelog/
  chrome_log_YYYY-MM-DD.log              — щоденні логи (ротація 7 днів)
```

## Режими пароля резервної копії

### Режим 1: Прямий пароль у .env

```env
CHROME_BACKUP_PASSWORD=your-strong-password-here
```

- Найпростіший варіант
- Пароль зберігається у файлі `.env` (gitignored)
- Підходить для локального використання

### Режим 2: Пароль через Vaultwarden

```env
BW_HOST=https://your-vaultwarden-instance.example.com
BW_EMAIL=your-email@example.com
BW_METHOD=1
BW_ITEM_NAME=CAPSULE_CHROME_BACKUP_PASSWORD
```

- Безпечний варіант (пароль не зберігається локально)
- Потребує `bw.exe` у `apps/bin/` (встановлюється через `Win+R → bin`)
- Інтерактивний процес автентифікації:
  1. Майстер-пароль (прихований ввід, Ctrl+V)
  2. Спроба розблокувати існуючу сесію
  3. Якщо не вдалось — повний логін з 2FA:
     - `BW_METHOD=1`: Email 2FA
     - `BW_METHOD=0`: Authenticator App (TOTP)
  4. Отримання пароля → блокування сесії

## ⚠️ Вставка пароля (Clipboard)

**Критично важливо:** при введенні майстер-пароля Vaultwarden використовуй **тільки Ctrl+V**.

- **Ctrl+V** → перехоплюється `_getpass_win()` → `_read_clipboard()` → PowerShell `Get-Clipboard` (WinRT/COM API, обходить UIPI) ✅
- **Права кнопка миші / Edit→Paste** → CMD вставляє символи напряму у буфер вводу **до** того, як Python їх читає → `_getpass_win()` не викликається → пароль обрізається ❌

**Технічна причина (UIPI — User Interface Privilege Isolation):**
- `chrome_manager.py` запускається з правами адміністратора (UAC elevation)
- Пароль скопійовано у браузері (без прав адміністратора)
- Win32 `OpenClipboard` в elevated-процесі читає з elevated desktop → отримує обрізані дані без жодної помилки
- PowerShell `Get-Clipboard` використовує WinRT/COM API → обходить UIPI → читає коректно

**Рішення реалізовано в `_read_clipboard()`:**
- Метод 1 (PRIMARY): PowerShell `Get-Clipboard` — завжди коректний результат
- Метод 2 (fallback): Win32 `GlobalSize + string_at + UTF-16LE`
- Метод 3 (last resort): `ctypes.wstring_at`

## Резервні копії

- **Шлях:** `backups/chrome/Chrome_Backup_YYYY-MM-DD_HH-MM-SS.7z`
- **Метод:** LZMA2, рівень `-mx3` (Fast)
- **Шифрування:** AES-256 + шифрування заголовків (`-mhe=on`)
- **Виключення:** Cache, Code Cache, GPUCache (не потрапляють в архів)
- **Ротація:**
  - Останні 7 днів: зберігається остання копія за кожен день
  - Понеділки за останні 4 тижні: зберігається остання копія за тиждень
  - Старше 4 тижнів або не-понеділки поза 7-денним вікном: видаляються

## Залежності

Python-бібліотеки (self-healing pip install):
- `psutil` — керування процесами Chrome
- `requests` — HTTP-запити до PortableApps.com
- `beautifulsoup4` — парсинг HTML сторінки
- `packaging` — порівняння версій

Системні (вже є в капсулі):
- `apps/7zip/7za.exe` — архівація та шифрування
- `apps/bin/bw.exe` — Bitwarden CLI (для Режиму 2)
- `devops/pathupdate/fix_path.ps1` — реєстрація PATH

## Логи

- Розташування: `logs/chromelog/chrome_log_YYYY-MM-DD.log`
- Ротація за датою: 7 днів (автоматично при кожному запуску)
- Ротація за розміром: активний лог >50 MB → перейменування у `_part2`, `_part3`...
- Поточний день НІКОЛИ не видаляється
- Формат: `YYYY-MM-DD HH:MM:SS [INFO] повідомлення`
- Дублювання: файл + stdout (ANSI кольори в консолі)

## Troubleshooting

**7-Zip не знайдено:**
- Перевір: `<CAPSULE_ROOT>/apps/7zip/7za.exe` або `7z.exe` існує
- Запусти `Win+R → 7zip` для встановлення

**bw.exe не знайдено (Режим 2):**
- Запусти `Win+R → bin` — менеджер автоматично встановить `bw.exe`

**Помилка автентифікації Vaultwarden:**
- Перевір правильність майстер-пароля
- Перевір доступність `BW_HOST` (мережа, VPN)
- Перевір правильність `BW_EMAIL` у `.env`

**Запис не знайдено у Vaultwarden:**
- Перевір що існує запис з назвою рівно `CAPSULE_CHROME_BACKUP_PASSWORD`
- Перевір що в записі заповнено поле "Password"

**Chrome не закривається:**
- Зменш кількість відкритих вкладок
- Збільш таймаут у `close_chrome_gentle()` (default: 15 сек)

**PATH не оновлюється:**
- Запусти `Win+R → chrome` з правами адміністратора (UAC)
- Або вручну: `<CAPSULE_ROOT>/devops/pathupdate/fix_path.ps1`

## CHANGELOG

- **v9.4.15** — Підготовка до публікації на GitHub:
  - `CAPSULE_ROOT` auto-detect від `SCRIPT_DIR` (замінено хардкод `USER_ROOT`)
  - `_rotate_log_if_needed()` — якщо активний лог > 50 MB → перейменування у `_part2`, `_part3`... (поточний день не видаляється)
  - `cleanup_old_logs()` — додано захист поточного дня (`today_str` перевірка), `max_size_mb` → 50.0
  - `USER_ROOT` збережено як `str(CAPSULE_ROOT)` для зворотної сумісності з Vaultwarden-стеком
  - `chrome_launcher.bat` — портативний GitHub-ready лаунчер
  - `.gitignore` — мінімальний стандарт капсули
- **v9.4.14** — Фікс: 7-Zip не міг розпакувати `_online.paf.exe` (RC=2). Рішення: NSIS `/S /D=<destination>`
- **v9.4.13** — Фікс: інсталятор показував діалог вибору мови. Рішення: 7-Zip extraction → copy
- **v9.4.12** — Фікс: авто-оновлення Chrome падало з 404. Нова схема: `/downloading/` → `/redir2/` → CDN
- **v9.4.11** — Фікс: `bw get item` повертав "Not found" при `lastSync: null`. Додано `bw sync`
- **v9.4.10** — Фікс: CMD native paste (ПКМ) обрізав пароль. Додано попередження `⚠️ тільки Ctrl+V`
- **v9.4.9** — Фікс: `_read_clipboard()` — PowerShell `Get-Clipboard` як PRIMARY метод (обходить UIPI)
- **v9.4.8** — Фікс: `_getpass_win()` Ctrl+V обрізав пароль у UAC-контексті. `_read_clipboard()` винесено
- **v9.4.7** — Фікс: `bw login` RC=1 при `unauthenticated`. Додано `_bw_clear_data()` у всі шляхи
- **v9.4.6** — Фікс: Ctrl+V обрізав пароль (28→24 символи). `GlobalSize + string_at + UTF-16LE`
- **v9.4.5** — Фікс: `bw login` RC=1 після crypto-помилки unlock. `_bw_clear_data()` helper
- **v9.4.4** — Фікс: TOTP не приймався через `msvcrt.getwch()`. Замінено на `input()`
- **v9.4.3** — Фікс: пароль зі спецсимволами. `--passwordenv BW_MASTER_PASS`
- **v9.4.2** — Фікс: TOTP протермінований при retry. TOTP запитується безпосередньо перед login
- **v9.4.1** — Фікс: crypto-помилка при `bw unlock`. `_bw_do_unlock()` → `needs_relogin`
- **v9.4.0** — Логіка Vaultwarden через `bw status` (JSON): unauthenticated/locked/unlocked
- **v9.3** — Порядок `main()` (PATH→ZIP→PASSWORD), ротація бекапів 7+4, `get_manager_hash()`
- **v9.2** — Vaultwarden: `BW_METHOD` (TOTP/Email), `_getpass_win()` з Ctrl+V
- **v9.1** — Рефакторинг Vaultwarden-режиму
- **v9.0** — Два режими пароля: прямий / Vaultwarden
