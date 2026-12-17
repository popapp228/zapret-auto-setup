import os
import sys
import re
import ssl
import time
import shutil
import zipfile
import urllib.request
import json
import subprocess
import ctypes
import threading
import colorsys
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import ttk

TEST_MODE = False

API_HOST = "https://" + "api." + "github.com"
REPO_PATH = "/repos/" + "Flowseal/" + "zapret-discord-youtube"
RELEASE_ENDPOINT = "/releases/tags/1.10.2" if TEST_MODE else "/releases/latest"
REPO_API = API_HOST + REPO_PATH + RELEASE_ENDPOINT

INSTALL_DIR = Path(r"C:\zapret")
TEMP_ZIP = Path(os.environ["TEMP"]) / "zapret_release.zip"
SSL_CONTEXT = ssl._create_unverified_context()
LOG_FILE = INSTALL_DIR / "setup_log.txt"

BUNDLED_LISTS = ["list-general-user.txt", "list-exclude-user.txt"]

BG_DARK = "#0b0b10"
CARD_BG = "#13131a"
TEXT_MAIN = "#cdd6f4"
TEXT_MUTED = "#7f849c"
ACCENT = "#89b4fa"
ACCENT_HOVER = "#b4befe"
DISABLED_BG = "#23232f"
DISABLED_FG = "#585b70"

TG_CHANNEL = "popapp228"
TG_USER = "popapp228_steam"
URL_CHANNEL = f"https://t.me/{TG_CHANNEL}"
URL_USER = f"https://t.me/{TG_USER}"

loading_window = None
final_window = None
progress_bar = None
status_label = None
log_text = None
btn_continue = None
chk_run = None
chosen_bat = None

anim_hue = 0.0
anim_job = None
anim_canvas = None
anim_window = None
anim_sat = 0.58
anim_val = 0.46
anim_interval = 80


def resource_path(name: str) -> Path:
    base = getattr(sys, "_MEIPASS", None)
    if base:
        return Path(base) / name
    return Path(__file__).resolve().parent / name


def write_log(msg: str):
    line = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
    print(line)
    try:
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass
    if log_text is not None:
        try:
            log_text.insert("end", line + "\n")
            log_text.see("end")
        except Exception:
            pass


def gui_status(text: str):
    if status_label is not None:
        try:
            status_label.config(text=text)
        except Exception:
            pass


def gui_progress(value: int):
    if progress_bar is not None:
        try:
            progress_bar["value"] = value
        except Exception:
            pass


def build_exe_automatically():
    script_path = Path(__file__).resolve()
    work_dir = script_path.parent
    os.chdir(work_dir)
    exe_name = "ZapretAutoSetup"
    build_dir = work_dir / "build"

    print(f"[СБОРКА] Запущен исходный скрипт: {script_path.name}")
    print("[1/2] Проверяю и устанавливаю PyInstaller...")
    subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "pyinstaller"], check=True)

    add_data_args = []
    for fname in BUNDLED_LISTS:
        src = work_dir / fname
        if src.exists():
            add_data_args += ["--add-data", f"{src};."]
            print(f"[СБОРКА] Вшиваю файл: {fname}")
        else:
            print(f"[СБОРКА] ВНИМАНИЕ: файл {fname} не найден рядом со скриптом")

    print(f"[2/2] Компилирую автономный {exe_name}.exe (подожди 20-40 секунд)...")
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--noconsole",
        "--uac-admin",
        "--name", exe_name,
        "--distpath", str(work_dir),
        "--workpath", str(build_dir),
        "--specpath", str(build_dir),
    ] + add_data_args + [str(script_path)]
    subprocess.run(cmd, check=True)

    # НЕ удаляем build — оставляем для загрузки на GitHub
    readme = build_dir / "README_BUILD.txt"
    try:
        readme.write_text(
            "This folder contains PyInstaller build artifacts for ZapretAutoSetup.exe.\n"
            "You can safely commit this folder to GitHub if you want to keep build logs/spec.\n",
            encoding="utf-8"
        )
    except Exception:
        pass

    print(f"\n[ГОТОВО!] Файл собран: {work_dir / (exe_name + '.exe')}")
    print(f"[ИНФО] Папка сборки сохранена: {build_dir}")
    sys.exit(0)


def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception:
        return False


def download_file(url: str, dest: Path):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, context=SSL_CONTEXT, timeout=60) as resp, open(dest, 'wb') as out_file:
        shutil.copyfileobj(resp, out_file)


def download_text(url: str) -> str:
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, context=SSL_CONTEXT, timeout=30) as resp:
        return resp.read().decode("utf-8", errors="ignore")


def download_and_extract():
    write_log(f"[1/5] Запрашиваю последнюю версию: {REPO_API}")
    gui_status("Запрос версии...")
    req = urllib.request.Request(REPO_API, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, context=SSL_CONTEXT, timeout=15) as response:
        data = json.loads(response.read().decode())

    tag = data.get("tag_name", "unknown")
    assets = data.get("assets", [])
    zip_asset = next((a for a in assets if a["name"].lower().endswith(".zip")), None)

    if not zip_asset:
        raise RuntimeError(f"В релизе {tag} не найден .zip архив!")

    write_log(f"[2/5] Найдена версия {tag}. Скачиваю {zip_asset['name']}...")
    gui_status(f"Скачивание {zip_asset['name']}...")
    download_file(zip_asset["browser_download_url"], TEMP_ZIP)

    if INSTALL_DIR.exists():
        subprocess.run(["taskkill", "/F", "/IM", "winws.exe"],
                       stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                       creationflags=subprocess.CREATE_NO_WINDOW)
        subprocess.run(["sc", "stop", "WinDivert"],
                       stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                       creationflags=subprocess.CREATE_NO_WINDOW)
        time.sleep(1)
        shutil.rmtree(INSTALL_DIR, ignore_errors=True)

    INSTALL_DIR.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(TEMP_ZIP, 'r') as zip_ref:
        zip_ref.extractall(INSTALL_DIR)

    items = list(INSTALL_DIR.iterdir())
    if len(items) == 1 and items[0].is_dir():
        sub_dir = items[0]
        for f in sub_dir.iterdir():
            shutil.move(str(f), str(INSTALL_DIR))
        sub_dir.rmdir()

    subprocess.run(
        ["powershell", "-NoProfile", "-Command",
         f"Get-ChildItem -Path '{INSTALL_DIR}' -Recurse | Unblock-File"],
        check=False, creationflags=subprocess.CREATE_NO_WINDOW
    )
    write_log(f"[OK] Версия {tag} распакована в {INSTALL_DIR}")
    gui_progress(25)


def configure_settings_safely():
    write_log("[3/5] Применяю настройки...")
    gui_status("Применение настроек...")
    utils_dir = INSTALL_DIR / "utils"
    lists_dir = INSTALL_DIR / "lists"
    utils_dir.mkdir(exist_ok=True)
    lists_dir.mkdir(exist_ok=True)

    (utils_dir / "game_filter.enabled").write_text(
        "mode=all\ntcp=1024-65535\nudp=1024-65535\n", encoding="utf-8"
    )
    write_log("  -> game_filter.enabled записан")

    ipset_file = lists_dir / "ipset-all.txt"
    if ipset_file.exists():
        shutil.copy2(ipset_file, lists_dir / "ipset-all.txt.backup")
        ipset_file.write_text("", encoding="utf-8")
        write_log("  -> ipset-all.txt очищен")

    (utils_dir / "check_updates.enabled").write_text("ENABLED\n", encoding="utf-8")
    (utils_dir / "youtube_ws.enabled").write_text("mode=ws-disorder\n", encoding="utf-8")
    write_log("  -> check_updates.enabled и youtube_ws.enabled записаны")

    for fname in BUNDLED_LISTS:
        src = resource_path(fname)
        if src.exists():
            shutil.copy2(src, lists_dir / fname)
            write_log(f"  -> вшитый файл скопирован: {fname}")

    gui_status("Обновление IPSet списка...")
    write_log("[9] Обновляю ipset-all.txt...")
    try:
        ipset_url = "https://raw.githubusercontent.com/Flowseal/zapret-discord-youtube/refs/heads/main/.service/ipset-service.txt"
        ipset_content = download_text(ipset_url)
        ipset_file.write_text(ipset_content, encoding="utf-8")
        write_log(f"  -> ipset-all.txt обновлён ({len(ipset_content.splitlines())} строк)")
    except Exception as e:
        write_log(f"  -> [!] не удалось обновить ipset: {e}")

    gui_status("Обновление hosts...")
    write_log("[10] Обновляю hosts...")
    try:
        hosts_url = "https://raw.githubusercontent.com/Flowseal/zapret-discord-youtube/refs/heads/main/.service/hosts"
        hosts_content = download_text(hosts_url)
        hosts_path = Path(r"C:\Windows\System32\drivers\etc\hosts")
        if hosts_path.exists():
            existing = hosts_path.read_text(encoding="utf-8", errors="ignore")
            lines = hosts_content.splitlines()
            first = lines[0] if lines else ""
            last = lines[-1] if lines else ""
            if (first and first not in existing) or (last and last not in existing):
                with open(hosts_path, "a", encoding="utf-8") as f:
                    f.write("\n" + hosts_content + "\n")
                write_log("  -> hosts обновлён")
            else:
                write_log("  -> hosts уже актуален")
    except Exception as e:
        write_log(f"  -> [!] не удалось обновить hosts: {e}")

    write_log("[OK] Настройки успешно применены.")
    gui_progress(45)


def _fallback_bat() -> Path:
    for fallback in ["general (ALT11).bat", "general (FAKE TLS AUTO ALT4).bat", "general.bat"]:
        if (INSTALL_DIR / fallback).exists():
            write_log(f"[OK] Резервный выбор: {fallback}")
            return INSTALL_DIR / fallback
    raise FileNotFoundError("Не найден ни один батник!")


def run_tests_and_pick_best() -> Path:
    write_log("[4/5] Запускаю тест стратегий (utils\\test zapret.ps1)...")
    gui_status("Тестирование стратегий (1-2 минуты)...")

    ps_test = INSTALL_DIR / "utils" / "test zapret.ps1"
    if not ps_test.exists():
        write_log("[!] test zapret.ps1 не найден, использую резервный выбор")
        return _fallback_bat()

    stdin_input = "1\n1\n\n\n\n\n"
    proc = None
    out = ""
    try:
        proc = subprocess.Popen(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps_test)],
            cwd=str(INSTALL_DIR),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="ignore",
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        out, _ = proc.communicate(input=stdin_input, timeout=180)
    except subprocess.TimeoutExpired:
        if proc:
            proc.kill()
            out, _ = proc.communicate()
        write_log("[!] Тест превысил 180 секунд, принудительно остановлен")
    except Exception as e:
        write_log(f"[!] Ошибка запуска теста: {e}")
        return _fallback_bat()

    test_log = INSTALL_DIR / "test_output.txt"
    test_log.write_text(out, encoding="utf-8")
    write_log(f"  -> Полный вывод теста сохранён: {test_log}")

    best_bat_name = None
    lines = out.splitlines()

    for line in reversed(lines):
        if any(w in line.lower() for w in ["best", "лучш", "recommend", "рекоменд", "winner"]):
            match = re.search(r'([a-zA-Z0-9_\-\s\(\)]+\.bat)', line)
            if match:
                candidate = match.group(1).strip()
                if (INSTALL_DIR / candidate).exists():
                    best_bat_name = candidate
                    write_log(f"[OK] Победитель по итогам теста: {best_bat_name}")
                    break

    if not best_bat_name:
        best_score = -1
        for line in lines:
            match = re.search(r'([a-zA-Z0-9_\-\s\(\)]+\.bat)', line)
            if match:
                candidate = match.group(1).strip()
                if (INSTALL_DIR / candidate).exists() and candidate.lower() != "service.bat":
                    ok_count = len(re.findall(r'\b(ok|pass|success|200)\b', line, re.IGNORECASE))
                    if ok_count > best_score:
                        best_score = ok_count
                        best_bat_name = candidate
        if best_bat_name and best_score > 0:
            write_log(f"[OK] Выбран лучший батник по итогам теста ({best_score} успешных): {best_bat_name}")

    if not best_bat_name:
        write_log("[ИНФО] Тест не выявил лидера, использую резервный выбор")
        return _fallback_bat()

    gui_progress(80)
    return INSTALL_DIR / best_bat_name


def setup_shortcut(target_bat: Path):
    write_log("[5/5] Создаю ярлык на рабочем столе и добавляю в автозагрузку...")
    gui_status("Создание ярлыка и автозагрузки...")
    desktop = Path(os.environ["USERPROFILE"]) / "Desktop"
    shortcut_path = desktop / "Zapret.lnk"

    ps_cmd = (
        f"$ws = New-Object -ComObject WScript.Shell; "
        f"$s = $ws.CreateShortcut('{shortcut_path}'); "
        f"$s.TargetPath = '{target_bat}'; "
        f"$s.WorkingDirectory = '{INSTALL_DIR}'; "
        f"$s.Save()"
    )
    subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd],
                   check=True, creationflags=subprocess.CREATE_NO_WINDOW)
    write_log(f"  -> ярлык создан: {shortcut_path}")

    task_name = "Zapret_Autostart"
    subprocess.run(["schtasks", "/Delete", "/TN", task_name, "/F"],
                   stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                   creationflags=subprocess.CREATE_NO_WINDOW)
    subprocess.run([
        "schtasks", "/Create",
        "/TN", task_name,
        "/TR", f'"{target_bat}"',
        "/SC", "ONLOGON",
        "/RL", "HIGHEST",
        "/F"
    ], check=True, creationflags=subprocess.CREATE_NO_WINDOW)
    write_log(f"  -> задача автозагрузки создана: {task_name}")
    gui_progress(100)


def worker():
    global chosen_bat
    try:
        download_and_extract()
        configure_settings_safely()
        chosen_bat = run_tests_and_pick_best()
        setup_shortcut(chosen_bat)
        gui_status("Установка завершена!")
        gui_progress(100)
        if btn_continue is not None:
            btn_continue.set_enabled(True)
        write_log(f"\n=== ВСЕ ЭТАПЫ ЗАВЕРШЕНЫ. Лог: {LOG_FILE} ===")
    except Exception as e:
        write_log(f"\n[ОШИБКА] {e}")
        gui_status(f"Ошибка: {e}")
        if btn_continue is not None:
            btn_continue.set_enabled(True)


class RoundedButton:
    def __init__(self, parent, text, command, width=240, height=46, radius=20,
                 bg=ACCENT, fg=BG_DARK, hover_bg=ACCENT_HOVER, disabled_bg=DISABLED_BG):
        self.parent = parent
        self.command = command
        self.width = width
        self.height = height
        self.radius = radius
        self.bg = bg
        self.fg = fg
        self.hover_bg = hover_bg
        self.disabled_bg = disabled_bg
        self.enabled = False
        self.hover = False
        self.text = text

        self.canvas = tk.Canvas(parent, width=width, height=height,
                                bg=parent["bg"], highlightthickness=0, bd=0, cursor="hand2")
        self.canvas.pack(pady=(6, 12))
        self.canvas.bind("<Enter>", self._on_enter)
        self.canvas.bind("<Leave>", self._on_leave)
        self.canvas.bind("<Button-1>", self._on_click)
        self._draw()

    def _rounded_rect(self, x1, y1, x2, y2, r, **kwargs):
        pts = [
            x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
            x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
            x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
        ]
        return self.canvas.create_polygon(pts, smooth=True, **kwargs)

    def _draw(self):
        self.canvas.delete("all")
        if not self.enabled:
            fill = self.disabled_bg
            text_fill = DISABLED_FG
        elif self.hover:
            fill = self.hover_bg
            text_fill = self.fg
        else:
            fill = self.bg
            text_fill = self.fg

        if self.enabled:
            self._rounded_rect(4, 5, self.width - 4, self.height - 2, self.radius,
                               fill="#1f1f2e", outline="")
        self._rounded_rect(2, 2, self.width - 2, self.height - 4, self.radius,
                           fill=fill, outline="")
        self.canvas.create_text(self.width // 2, (self.height - 2) // 2,
                                text=self.text, font=("Segoe UI", 11, "bold"),
                                fill=text_fill)
        self.canvas.tag_raise("all")

    def _on_enter(self, _):
        self.hover = True
        self._draw()

    def _on_leave(self, _):
        self.hover = False
        self._draw()

    def _on_click(self, _):
        if self.enabled and self.command:
            self.command()

    def set_enabled(self, flag: bool):
        self.enabled = flag
        self._draw()


class LinkButton:
    def __init__(self, parent, text, command, width=170, height=38, radius=16,
                 bg="#1c1c28", fg=ACCENT, hover_bg="#26263a", hover_fg=ACCENT_HOVER):
        self.parent = parent
        self.command = command
        self.width = width
        self.height = height
        self.radius = radius
        self.bg = bg
        self.fg = fg
        self.hover_bg = hover_bg
        self.hover_fg = hover_fg
        self.hover = False
        self.text = text

        self.canvas = tk.Canvas(parent, width=width, height=height,
                                bg=parent["bg"], highlightthickness=0, bd=0, cursor="hand2")
        self.canvas.bind("<Enter>", self._on_enter)
        self.canvas.bind("<Leave>", self._on_leave)
        self.canvas.bind("<Button-1>", self._on_click)
        self._draw()

    def _rounded_rect(self, x1, y1, x2, y2, r, **kwargs):
        pts = [
            x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
            x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
            x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
        ]
        return self.canvas.create_polygon(pts, smooth=True, **kwargs)

    def _draw(self):
        self.canvas.delete("all")
        fill = self.hover_bg if self.hover else self.bg
        text_fill = self.hover_fg if self.hover else self.fg
        self._rounded_rect(2, 2, self.width - 2, self.height - 2, self.radius,
                           fill=fill, outline="")
        self.canvas.create_text(self.width // 2, self.height // 2, text=self.text,
                                font=("Segoe UI", 9, "bold"), fill=text_fill)
        self.canvas.tag_raise("all")

    def _on_enter(self, _):
        self.hover = True
        self._draw()

    def _on_leave(self, _):
        self.hover = False
        self._draw()

    def _on_click(self, _):
        if self.command:
            self.command()

    def pack(self, **kwargs):
        self.canvas.pack(**kwargs)


def is_telegram_running() -> bool:
    try:
        out = subprocess.check_output(["tasklist"], text=True, encoding="cp866", errors="ignore",
                                      creationflags=subprocess.CREATE_NO_WINDOW)
        return "telegram.exe" in out.lower()
    except Exception:
        return False


def open_telegram_or_web(domain: str, web_url: str):
    if is_telegram_running():
        try:
            os.startfile(f"tg://resolve?domain={domain}")
            return
        except Exception:
            pass
    try:
        os.startfile(web_url)
    except Exception:
        subprocess.Popen(["cmd.exe", "/c", "start", "", web_url],
                         creationflags=subprocess.CREATE_NO_WINDOW)


def start_rgb_animation(window, canvas, sat=0.58, val=0.46, interval=80):
    global anim_hue, anim_job, anim_canvas, anim_window, anim_sat, anim_val, anim_interval
    anim_canvas = canvas
    anim_window = window
    anim_sat = sat
    anim_val = val
    anim_interval = interval
    anim_hue = 0.0

    def tick():
        global anim_hue, anim_job
        try:
            anim_hue = (anim_hue + 0.006) % 1.0
            if anim_canvas is not None:
                w = anim_canvas.winfo_width()
                h = anim_canvas.winfo_height()
                if w > 10 and h > 10:
                    anim_canvas.delete("grad")
                    cells = 48
                    cw = w / cells
                    ch = h / cells
                    for iy in range(cells):
                        for ix in range(cells):
                            t_diag = 1.0 - (ix / cells * 0.5 + (1.0 - iy / cells) * 0.5)
                            hue = (anim_hue + t_diag * 0.35) % 1.0
                            r, g, b = colorsys.hsv_to_rgb(hue, anim_sat, anim_val)
                            color = f"#{int(r*255):02x}{int(g*255):02x}{int(b*255):02x}"
                            anim_canvas.create_rectangle(
                                ix * cw, iy * ch, (ix + 1) * cw + 1, (iy + 1) * ch + 1,
                                fill=color, outline="", tags="grad"
                            )
            if anim_window is not None:
                anim_job = anim_window.after(anim_interval, tick)
        except Exception:
            pass

    tick()


def stop_rgb_animation():
    global anim_job
    if anim_job and anim_window is not None:
        try:
            anim_window.after_cancel(anim_job)
        except Exception:
            pass
    anim_job = None


def on_continue():
    stop_rgb_animation()
    loading_window.destroy()
    show_final_window()


def show_final_window():
    global final_window, chk_run

    final_window = tk.Tk()
    final_window.title("Zapret Auto Setup")
    final_window.geometry("500x430")
    final_window.resizable(False, False)
    final_window.configure(bg=BG_DARK)

    card = tk.Frame(final_window, bg=CARD_BG, highlightthickness=0, bd=0)
    card.place(relx=0.5, rely=0.5, anchor="center", width=440, height=380)

    title = tk.Label(card, text="Установка завершена!", font=("Segoe UI", 16, "bold"),
                     bg=CARD_BG, fg=ACCENT)
    title.pack(pady=(20, 6))

    if chosen_bat:
        lbl2 = tk.Label(card, text=f"Стратегия: {chosen_bat.name}",
                        font=("Segoe UI", 10), bg=CARD_BG, fg=TEXT_MUTED)
        lbl2.pack(pady=(0, 14))

    chk_run = tk.BooleanVar(value=True)
    chk = tk.Checkbutton(card, text="Запустить Zapret", variable=chk_run,
                         font=("Segoe UI", 11), bg=CARD_BG, fg=TEXT_MAIN,
                         activebackground=CARD_BG, activeforeground=ACCENT,
                         selectcolor=CARD_BG, highlightthickness=0, bd=0,
                         cursor="hand2")
    chk.pack(pady=(0, 16))

    btn_done = RoundedButton(card, "Готово", on_done,
                             width=240, height=46, radius=20,
                             bg=ACCENT, fg=BG_DARK, hover_bg=ACCENT_HOVER)
    btn_done.set_enabled(True)

    links_frame = tk.Frame(card, bg=CARD_BG)
    links_frame.pack(pady=(14, 6))
    l1 = LinkButton(links_frame, "Telegram канал",
                    lambda: open_telegram_or_web(TG_CHANNEL, URL_CHANNEL))
    l1.pack(side="left", padx=18)
    l2 = LinkButton(links_frame, "мой юз!",
                    lambda: open_telegram_or_web(TG_USER, URL_USER))
    l2.pack(side="left", padx=18)

    by_lbl = tk.Label(card, text="by: popapp228", font=("Segoe UI", 9, "italic"),
                      bg=CARD_BG, fg=TEXT_MUTED)
    by_lbl.pack(pady=(10, 6))

    final_window.mainloop()


def on_done():
    run_flag = chk_run.get()
    final_window.destroy()
    if run_flag and chosen_bat and chosen_bat.exists():
        subprocess.Popen(["cmd.exe", "/c", "start", "", str(chosen_bat)],
                         cwd=str(INSTALL_DIR),
                         creationflags=subprocess.CREATE_NO_WINDOW)


def main():
    global loading_window, progress_bar, status_label, log_text, btn_continue

    if not getattr(sys, 'frozen', False):
        build_exe_automatically()

    if not is_admin():
        sys.exit(1)

    loading_window = tk.Tk()
    loading_window.title("Zapret Auto Setup")
    loading_window.geometry("720x540")
    loading_window.resizable(False, False)
    loading_window.configure(bg=BG_DARK)

    bg_canvas = tk.Canvas(loading_window, bg=BG_DARK, highlightthickness=0, bd=0)
    bg_canvas.place(x=0, y=0, relwidth=1, relheight=1)

    card = tk.Frame(loading_window, bg=CARD_BG, highlightthickness=0, bd=0)
    card.place(relx=0.5, rely=0.5, anchor="center", width=660, height=480)

    title = tk.Label(card, text="Zapret Auto Setup", font=("Segoe UI", 17, "bold"),
                     bg=CARD_BG, fg=ACCENT)
    title.pack(pady=(16, 4))

    status_label = tk.Label(card, text="Подготовка...", font=("Segoe UI", 10),
                            bg=CARD_BG, fg=TEXT_MUTED)
    status_label.pack(pady=(0, 10))

    style = ttk.Style()
    style.theme_use("default")
    style.configure("Custom.Horizontal.TProgressbar",
                    background=ACCENT, troughcolor="#1e1e28",
                    bordercolor=CARD_BG, lightcolor=ACCENT, darkcolor=ACCENT)
    progress_bar = ttk.Progressbar(card, orient="horizontal", length=600,
                                   mode="determinate", maximum=100,
                                   style="Custom.Horizontal.TProgressbar")
    progress_bar.pack(pady=(0, 12))

    log_frame = tk.Frame(card, bg="#0f0f16", highlightthickness=0, bd=0)
    log_frame.pack(fill="both", expand=True, padx=24, pady=(0, 10))

    log_text = tk.Text(log_frame, height=12, font=("Consolas", 9),
                       bg="#0f0f16", fg="#a6adc8",
                       insertbackground=ACCENT,
                       relief="flat", bd=0, highlightthickness=0,
                       padx=12, pady=10)
    log_text.pack(side="left", fill="both", expand=True)

    scrollbar = tk.Scrollbar(log_frame, command=log_text.yview,
                             bg=CARD_BG, troughcolor=CARD_BG, bd=0, highlightthickness=0)
    scrollbar.pack(side="right", fill="y")
    log_text.config(yscrollcommand=scrollbar.set)

    btn_continue = RoundedButton(card, "Продолжить", on_continue,
                                 width=240, height=46, radius=20,
                                 bg=ACCENT, fg=BG_DARK, hover_bg=ACCENT_HOVER)
    btn_continue.set_enabled(False)

    by_lbl = tk.Label(card, text="by: popapp228", font=("Segoe UI", 9, "italic"),
                      bg=CARD_BG, fg=TEXT_MUTED)
    by_lbl.pack(pady=(0, 8))

    start_rgb_animation(loading_window, bg_canvas, sat=0.58, val=0.46, interval=80)

    t = threading.Thread(target=worker, daemon=True)
    t.start()

    loading_window.mainloop()


if __name__ == "__main__":
    main()