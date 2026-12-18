import sys
import os

# --- แก้ปัญหา Selenium / Subprocess แครชในโหมด No Console (pythonw / pyinstaller --noconsole) ---
if sys.platform == "win32":
    if sys.stdout is None:
        sys.stdout = open(os.devnull, 'w')
    if sys.stderr is None:
        sys.stderr = open(os.devnull, 'w')
    if sys.stdin is None:
        sys.stdin = open(os.devnull, 'r')
# ------------------------------------------------------------------------------------------------

import tkinter as tk
from tkinter import ttk, messagebox
import json
import hashlib
import html
import base64
import webbrowser
import urllib.request
import urllib.parse
import urllib.error
import http.cookiejar
import ssl
import threading
import re
import difflib
import socket
import time
import subprocess
import ctypes
from datetime import datetime

try:
    import pystray
    from pystray import MenuItem as item
    from PIL import Image, ImageDraw
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
except ImportError as e:
    err_msg = f"กรุณาติดตั้ง Library ที่จำเป็นก่อนรันโปรแกรม:\npip install pystray Pillow selenium\n\n({e})"
    print(err_msg)
    try:
        _r = tk.Tk()
        _r.withdraw()
        messagebox.showerror("ไม่พบ Library ที่จำเป็น", err_msg)
        _r.destroy()
    except Exception:
        pass
    sys.exit(1)

# ตารางรหัสจังหวัดสำหรับ TPSO CMI API (และใช้กับ ปตท.)
DEFAULT_PROVINCES = {
  "กรุงเทพมหานคร": "10",
  "กระบี่": "81",
  "กาญจนบุรี": "71",
  "กาฬสินธุ์": "46",
  "กำแพงเพชร": "62",
  "ขอนแก่น": "40",
  "จันทบุรี": "22",
  "ฉะเชิงเทรา": "24",
  "ชลบุรี": "20",
  "ชัยนาท": "18",
  "ชัยภูมิ": "36",
  "ชุมพร": "86",
  "เชียงราย": "57",
  "เชียงใหม่": "50",
  "ตรัง": "92",
  "ตราด": "23",
  "ตาก": "63",
  "นครนายก": "26",
  "นครปฐม": "73",
  "นครพนม": "48",
  "นครราชสีมา": "30",
  "นครศรีธรรมราช": "80",
  "นครสวรรค์": "60",
  "นนทบุรี": "10",
  "นราธิวาส": "96",
  "น่าน": "55",
  "บึงกาฬ": "38",
  "บุรีรัมย์": "31",
  "ปทุมธานี": "10",
  "ประจวบคีรีขันธ์": "77",
  "ปราจีนบุรี": "25",
  "ปัตตานี": "94",
  "พระนครศรีอยุธยา": "14",
  "พะเยา": "56",
  "พังงา": "82",
  "พัทลุง": "93",
  "พิจิตร": "66",
  "พิษณุโลก": "65",
  "เพชรบุรี": "76",
  "เพชรบูรณ์": "67",
  "แพร่": "54",
  "ภูเก็ต": "83",
  "มหาสารคาม": "44",
  "มุกดาหาร": "49",
  "แม่ฮ่องสอน": "58",
  "ยโสธร": "35",
  "ยะลา": "95",
  "ร้อยเอ็ด": "45",
  "ระนอง": "85",
  "ระยอง": "21",
  "ราชบุรี": "70",
  "ลพบุรี": "16",
  "ลำปาง": "52",
  "ลำพูน": "51",
  "เลย": "42",
  "ศรีสะเกษ": "33",
  "สกลนคร": "47",
  "สงขลา": "90",
  "สตูล": "91",
  "สมุทรปราการ": "10",
  "สมุทรสงคราม": "75",
  "สมุทรสาคร": "74",
  "สระแก้ว": "27",
  "สระบุรี": "19",
  "สิงห์บุรี": "17",
  "สุโขทัย": "64",
  "สุพรรณบุรี": "72",
  "สุราษฎร์ธานี": "84",
  "สุรินทร์": "32",
  "หนองคาย": "43",
  "หนองบัวลำภู": "39",
  "อ่างทอง": "15",
  "อำนาจเจริญ": "37",
  "อุดรธานี": "41",
  "อุตรดิตถ์": "53",
  "อุทัยธานี": "61",
  "อุบลราชธานี": "34"
}

# รายชื่อจังหวัดแบ่งตามภูมิภาคของประเทศไทย
REGIONS = {
    "ทั้งหมด": None,
    "ภาคกลาง": [
        "กรุงเทพมหานคร", "นนทบุรี", "ปทุมธานี", "สมุทรปราการ", "นครปฐม",
        "สมุทรสาคร", "สมุทรสงคราม", "พระนครศรีอยุธยา", "อ่างทอง", "ลพบุรี",
        "สิงห์บุรี", "ชัยนาท", "สระบุรี", "นครนายก", "สุพรรณบุรี", "กำแพงเพชร",
        "นครสวรรค์", "พิจิตร", "พิษณุโลก", "เพชรบูรณ์", "สุโขทัย", "อุทัยธานี"
    ],
    "ภาคเหนือ": [
        "เชียงใหม่", "เชียงราย", "ลำปาง", "ลำพูน", "แม่ฮ่องสอน", "น่าน",
        "พะเยา", "แพร่", "อุตรดิตถ์"
    ],
    "ภาคตะวันออกเฉียงเหนือ": [
        "ขอนแก่น", "นครราชสีมา", "อุดรธานี", "อุบลราชธานี", "กาฬสินธุ์",
        "ชัยภูมิ", "นครพนม", "บึงกาฬ", "บุรีรัมย์", "มหาสารคาม", "มุกดาหาร",
        "ยโสธร", "ร้อยเอ็ด", "เลย", "สกลนคร", "สุรินทร์", "ศรีสะเกษ",
        "หนองคาย", "หนองบัวลำภู", "อำนาจเจริญ"
    ],
    "ภาคตะวันออก": [
        "ชลบุรี", "ระยอง", "จันทบุรี", "ตราด", "ฉะเชิงเทรา", "ปราจีนบุรี", "สระแก้ว"
    ],
    "ภาคตะวันตก": [
        "กาญจนบุรี", "ตาก", "ประจวบคีรีขันธ์", "เพชรบุรี", "ราชบุรี"
    ],
    "ภาคใต้": [
        "กระบี่", "ชุมพร", "ตรัง", "นครศรีธรรมราช", "นราธิวาส", "ปัตตานี",
        "พังงา", "พัทลุง", "ภูเก็ต", "ยะลา", "ระนอง", "สงขลา", "สตูล", "สุราษฎร์ธานี"
    ]
}

APP_VERSION = "2.1.1"
GITHUB_REPO = "Manit-Ch/Sati_Material"
WIDGET_W = 215
WIDGET_H = 260


def get_user_data_dir():
    """คืนค่าโฟลเดอร์เก็บข้อมูลผู้ใช้ (AppData เมื่อเป็น .exe เพื่อไม่ให้หายตอนอัปเดต)"""
    if getattr(sys, "frozen", False):
        base = os.environ.get("APPDATA") or os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
        path = os.path.join(base, "Sati_Material")
        os.makedirs(path, exist_ok=True)
        return path
    return os.path.dirname(os.path.abspath(__file__))


def get_resource_path(filename):
    """คืนค่า path ของ resource โดยรองรับทั้งการรัน .py ปกติและ PyInstaller (.exe)"""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        meipass_path = os.path.join(sys._MEIPASS, filename)
        if os.path.exists(meipass_path):
            return meipass_path
        return os.path.join(os.path.dirname(os.path.abspath(sys.executable)), filename)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)


class SmartDashboardWidget:
    def __init__(self, root):
        self.root = root
        self.root.overrideredirect(True)
        self.root.configure(bg='#000001')
        self.root.attributes("-transparentcolor", '#000001')
        # ไม่ใช้ always-on-top และไม่ใช้ lower() เพื่อให้เป็นหน้าต่างปกติ
        self.root.lift()

        try:
            ico_path = get_resource_path("price.ico")
            if os.path.exists(ico_path):
                self.root.iconbitmap(ico_path)
            from PIL import ImageTk
            self._app_icon_photo = ImageTk.PhotoImage(self.create_icon_image())
            self.root.iconphoto(True, self._app_icon_photo)
        except Exception:
            pass
        
        self.widget_w = WIDGET_W
        self.widget_h = WIDGET_H
        user_data_dir = get_user_data_dir()
        self.pos_file = os.path.join(user_data_dir, "smart_widget_pos.json")
        self.data_file = os.path.join(user_data_dir, "last_data.json")
        self._updating_app = False
        self._lock_mutex = None
        self._closing = False
        
        # จัดการข้อมูลและการตั้งค่า
        self.config = self.load_json_file(self.pos_file, {})
        self.current_province = self.config.get("province", "สระบุรี")
        self.interest_rate = self.config.get("interest_rate", "6%")
        self.provinces_map = DEFAULT_PROVINCES.copy()
        
        self.last_data = self.load_json_file(self.data_file, {})
        self.current_data = {}
        self.current_asphalt_meta = None
        self.pending_downloads = {}
        self.data_lock = threading.Lock()
        
        # การควบคุมงานและ Selenium Driver
        self.pending_tasks = 0
        self.tasks_lock = threading.Lock()
        self.fetch_generation = 0
        self.last_checked_gen = 0
        self.timeout_timer_id = None
        self.refresh_timer_id = None
        self.active_drivers = set()
        self.drivers_lock = threading.Lock()
        self.active_download_threads = set()
        self.switching_province = False
        self.switching_province_pending_keys = set()
        
        self.tray_icon = None
        self.update_popup = None
        self.download_status_label = None
        self.prov_dialog = None
        self.printing_oil_pdf = False
        self.oil_pdf_lock = threading.Lock()
        
        # กำหนดขนาด Canvas เป็น 215x260 ให้รองรับชื่อจังหวัดยาวได้ครบทุกจังหวัด
        self.canvas = tk.Canvas(self.root, bg='#000001', highlightthickness=0, width=self.widget_w, height=self.widget_h)
        self.canvas.pack()

        self.load_position()
        if not self.ensure_disclaimer_accepted():
            self.root.destroy()
            sys.exit(0)

        self.ensure_autostart()
        self.draw_ui()
        self.refresh_all_data()
        self.root.after(5000, lambda: threading.Thread(target=self.check_app_update, args=(False,), daemon=True).start())

        # Mouse Events สำหรับเคลื่อนย้ายและควบคุม
        self.canvas.bind("<Button-1>", self.start_move)
        self.canvas.bind("<B1-Motion>", self.do_move)
        self.canvas.bind("<ButtonRelease-1>", self.stop_move)
        self.canvas.bind("<Double-Button-1>", lambda e: self.hide_window())
        self.canvas.bind("<Button-3>", self.show_context_menu)

        threading.Thread(target=self.setup_tray, daemon=True).start()

    def ensure_disclaimer_accepted(self):
        """แสดงข้อตกลงการใช้งานครั้งแรก (อ้างอิง disclaimer.txt) จนกว่าผู้ใช้จะกดยอมรับ"""
        if self.config.get("disclaimer_accepted", False):
            return True

        disclaimer_path = get_resource_path("disclaimer.txt")
        if os.path.exists(disclaimer_path):
            try:
                with open(disclaimer_path, "r", encoding="utf-8") as f:
                    disclaimer_text = f.read().strip()
            except Exception:
                disclaimer_text = ""
        else:
            disclaimer_text = ""

        if not disclaimer_text:
            disclaimer_text = (
                'โปรแกรม "Smart Dashboard (ราคากลางวัสดุก่อสร้าง)" พัฒนาขึ้นเพื่ออำนวยความสะดวกในการติดตามข้อมูลเท่านั้น '
                'ผู้ใช้งานควรตรวจสอบความถูกต้องของข้อมูลจากแหล่งที่มาอย่างเป็นทางการอีกครั้งก่อนนำไปใช้อ้างอิง'
            )

        accepted = False
        self.root.withdraw()

        dlg = tk.Toplevel(self.root)
        dlg.title("ข้อตกลงและเงื่อนไขการใช้งาน (Disclaimer)")
        dlg.configure(bg="#2C3E50")
        dlg.resizable(False, False)

        dlg_w, dlg_h = 460, 320
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        dlg_x = max(20, (screen_w - dlg_w) // 2)
        dlg_y = max(20, (screen_h - dlg_h) // 2)
        dlg.geometry(f"{dlg_w}x{dlg_h}+{dlg_x}+{dlg_y}")

        tk.Label(
            dlg,
            text="⚠️ ข้อตกลงและเงื่อนไขการใช้งาน",
            font=("Tahoma", 11, "bold"),
            bg="#2C3E50",
            fg="#F1C40F",
            pady=10,
        ).pack()

        text_box = tk.Text(
            dlg,
            wrap="word",
            font=("Tahoma", 9),
            bg="#1C2833",
            fg="white",
            relief="flat",
            padx=12,
            pady=10,
            height=11,
        )
        text_box.insert("1.0", disclaimer_text)
        text_box.config(state="disabled")
        text_box.pack(fill="both", expand=True, padx=16, pady=(0, 10))

        btn_frame = tk.Frame(dlg, bg="#2C3E50")
        btn_frame.pack(pady=(0, 14))

        def on_accept():
            nonlocal accepted
            accepted = True
            self.config["disclaimer_accepted"] = True
            self.save_json_file(self.pos_file, self.config)
            dlg.destroy()

        def on_decline():
            nonlocal accepted
            accepted = False
            dlg.destroy()

        tk.Button(
            btn_frame, text="ยอมรับ (I Accept)", font=("Tahoma", 9, "bold"),
            bg="#27AE60", fg="white", relief="flat", padx=14, pady=5, command=on_accept
        ).pack(side="left", padx=6)
        tk.Button(
            btn_frame, text="ไม่ยอมรับ / ปิด", font=("Tahoma", 9),
            bg="#7F8C8D", fg="white", relief="flat", padx=14, pady=5, command=on_decline
        ).pack(side="left", padx=6)

        dlg.protocol("WM_DELETE_WINDOW", on_decline)
        dlg.lift()
        dlg.focus_force()
        self.root.wait_window(dlg)

        if accepted:
            self.root.deiconify()
            self.root.lift()
        return accepted

    # --- ฟังก์ชันช่วยเหลือเกี่ยวกับไฟล์และการเชื่อมต่อ ---
    def check_internet(self):
        for host, port in (("8.8.8.8", 53), ("1.1.1.1", 443), ("www.google.com", 443)):
            try:
                with socket.create_connection((host, port), timeout=1.5):
                    return True
            except OSError:
                continue
        return False

    def get_data_dir(self):
        return get_user_data_dir()

    def load_json_file(self, filename, default_val):
        candidate_paths = [
            os.path.join(self.get_data_dir(), filename),
            get_resource_path(filename),
        ]
        if getattr(sys, "frozen", False):
            candidate_paths.append(os.path.join(os.path.dirname(os.path.abspath(sys.executable)), filename))
        for path in candidate_paths:
            if os.path.exists(path):
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        return json.load(f)
                except Exception:
                    pass
        return default_val

    def save_json_file(self, filename, data):
        path = os.path.join(self.get_data_dir(), filename)
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def save_position(self):
        self.config["x"] = self.root.winfo_x()
        self.config["y"] = self.root.winfo_y()
        self.config["province"] = self.current_province
        self.config["interest_rate"] = self.interest_rate
        self.save_json_file(self.pos_file, self.config)

    def load_position(self):
        w, h = self.widget_w, self.widget_h
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        if "x" in self.config and "y" in self.config:
            x = max(0, min(int(self.config["x"]), max(0, screen_w - w - 5)))
            y = max(0, min(int(self.config["y"]), max(0, screen_h - h - 40)))
            self.root.geometry(f"{w}x{h}+{x}+{y}")
        else:
            x = max(0, screen_w - w - 20)
            y = max(0, screen_h - h - 60)
            self.root.geometry(f"{w}x{h}+{x}+{y}")

    # --- Selenium WebDriver (ปิดรูปภาพเมื่อสแครป, เปิดรูปภาพเมื่อสร้าง PDF พร้อมพิมพ์) ---
    def get_webdriver(self, load_images=False):
        driver = None
        try:
            from selenium.webdriver.chrome.service import Service as ChromeService
            options = webdriver.ChromeOptions()
            options.add_argument('--headless=new')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-gpu')
            if not load_images:
                options.add_argument('--blink-settings=imagesEnabled=false')
                options.page_load_strategy = 'eager'
            options.add_argument('--disable-extensions')
            options.add_argument('--log-level=3')
            
            service = ChromeService()
            service.creation_flags = subprocess.CREATE_NO_WINDOW 
            driver = webdriver.Chrome(options=options, service=service)
        except Exception:
            try:
                from selenium.webdriver.edge.service import Service as EdgeService
                options = webdriver.EdgeOptions()
                options.add_argument('--headless=new')
                options.add_argument('--no-sandbox')
                options.add_argument('--disable-dev-shm-usage')
                options.add_argument('--disable-gpu')
                if not load_images:
                    options.add_argument('--blink-settings=imagesEnabled=false')
                    options.page_load_strategy = 'eager'
                options.add_argument('--disable-extensions')
                options.add_argument('--log-level=3')
                
                service = EdgeService()
                service.creation_flags = subprocess.CREATE_NO_WINDOW
                driver = webdriver.Edge(options=options, service=service)
            except Exception:
                pass

        if driver:
            if getattr(self, "_closing", False):
                try:
                    driver.quit()
                except Exception:
                    pass
                return None
            with self.drivers_lock:
                self.active_drivers.add(driver)
        return driver

    # --- การนับและจัดการสถานะการดึงข้อมูล ---
    def cancel_timers(self):
        for attr in ("timeout_timer_id", "refresh_timer_id"):
            timer_id = getattr(self, attr, None)
            if timer_id:
                try:
                    self.root.after_cancel(timer_id)
                except Exception:
                    pass
                setattr(self, attr, None)

    def is_stale_gen(self, gen):
        return gen != self.fetch_generation

    def task_done(self, gen):
        with self.tasks_lock:
            if gen != self.fetch_generation:
                return
            self.pending_tasks -= 1
            if self.pending_tasks == 0:
                self.root.after(300, lambda g=gen: self.check_for_updates(g))

    def refresh_all_data(self):
        self.cancel_timers()
        self.fetch_generation += 1
        gen = self.fetch_generation
        prov = self.current_province.strip()

        self._update_oil_display("⏳ โหลด...", "#E67E22")
        self.canvas.itemconfig(self.oil_date_id, text="กำลังตรวจสอบเชื่อมต่อ...", fill="#BDC3C7")
        self.canvas.itemconfig(self.tpso_central_id, text="📍 กลาง: ⏳ โหลด... 🔗", fill="#E67E22")
        self.update_prov_ui_text("⏳ โหลด... 🔗", "#E67E22")
        self.canvas.itemconfig(self.drr_srb_id, text="📍 ล่าสุด: ⏳ โหลด... 🔗", fill="#E67E22")
        self.canvas.itemconfig(self.drr_asphalt_id, text="📍 ล่าสุด: ⏳ โหลด... 🔗", fill="#E67E22")
        self.canvas.itemconfig(self.tpso_k_id, text="📍 ล่าสุด: ⏳ โหลด... 🔗", fill="#E67E22")

        def _start_if_online():
            online = self.check_internet()
            if self.is_stale_gen(gen):
                return
            if not online:
                def _show_offline():
                    if self.is_stale_gen(gen):
                        return
                    msg = "🌐 รอเน็ต..."
                    color = "#F39C12"
                    self._update_oil_display(msg, color)
                    self.canvas.itemconfig(self.oil_date_id, text="ไม่มีการเชื่อมต่อ", fill="#BDC3C7")
                    self.canvas.itemconfig(self.tpso_central_id, text=f"📍 กลาง: {msg}", fill=color)
                    self.update_prov_ui_text(msg, color)
                    self.canvas.itemconfig(self.drr_srb_id, text=f"📍 ล่าสุด: {msg}", fill=color)
                    self.canvas.itemconfig(self.drr_asphalt_id, text=f"📍 ล่าสุด: {msg}", fill=color)
                    self.canvas.itemconfig(self.tpso_k_id, text=f"📍 ล่าสุด: {msg}", fill=color)
                    self.refresh_timer_id = self.root.after(60000, self.refresh_all_data)
                self.root.after(0, _show_offline)
                return

            with self.data_lock:
                self.current_data = {}
                self.current_asphalt_meta = None
                self.pending_downloads = {}

            with self.tasks_lock:
                self.pending_tasks = 5

            def _arm_ui_and_timeout():
                if self.is_stale_gen(gen):
                    return
                self.canvas.itemconfig(self.oil_date_id, text="กำลังเตรียมข้อมูล...", fill="#BDC3C7")
                self.timeout_timer_id = self.root.after(90000, lambda g=gen: self.check_for_updates(g))
            self.root.after(0, _arm_ui_and_timeout)

            threading.Thread(target=self.fetch_ptt_oil_data, args=(gen, prov), daemon=True).start()
            threading.Thread(target=self.fetch_tpso_cmi_data, args=(gen, prov), daemon=True).start()
            threading.Thread(target=self.fetch_drr_srb_gdrive, args=(gen, prov), daemon=True).start()
            threading.Thread(target=self.fetch_drr_asphalt_data, args=(gen,), daemon=True).start()
            threading.Thread(target=self.fetch_tpso_k_data, args=(gen,), daemon=True).start()

        threading.Thread(target=_start_if_online, daemon=True).start()

    def check_for_updates(self, gen=None):
        with self.tasks_lock:
            if gen is not None:
                if gen != self.fetch_generation or gen <= self.last_checked_gen:
                    return
                self.last_checked_gen = gen
            elif self.fetch_generation <= self.last_checked_gen:
                return
            else:
                self.last_checked_gen = self.fetch_generation
        self.cancel_timers()

        expected_keys = {"oil", "cmi_c", "cmi_prov", "drr_srb", "asphalt", "k"}
        with self.data_lock:
            current_snapshot = self.current_data.copy()
            download_snapshot = self.pending_downloads.copy()
            asphalt_meta_snapshot = self.current_asphalt_meta.copy() if isinstance(self.current_asphalt_meta, dict) else None

        if expected_keys.issubset(current_snapshot.keys()):
            self.refresh_timer_id = self.root.after(10800000, self.refresh_all_data)  # 3 ชั่วโมง
        else:
            self.refresh_timer_id = self.root.after(600000, self.refresh_all_data)    # 10 นาทีหากยังไม่ครบ

        if not self.last_data:
            self.switching_province = False
            with self.data_lock:
                for k, v in current_snapshot.items():
                    self.last_data[k] = v
                if asphalt_meta_snapshot is not None:
                    self.last_data["asphalt_meta"] = asphalt_meta_snapshot
                self.save_json_file(self.data_file, self.last_data)
            return

        province_only_keys = {"oil", "cmi_prov", "drr_srb"}
        if self.switching_province:
            self.switching_province = False
            self.switching_province_pending_keys.update(province_only_keys)

        suppressed_keys = set()
        if self.switching_province_pending_keys:
            with self.data_lock:
                for k in list(self.switching_province_pending_keys):
                    if k in current_snapshot:
                        self.last_data[k] = current_snapshot[k]
                        self.switching_province_pending_keys.discard(k)
                        suppressed_keys.add(k)
                self.save_json_file(self.data_file, self.last_data)

        changes = []
        downloads_to_run = []
        drr_provinces = ["สระบุรี", "ลพบุรี", "ชัยนาท", "สิงห์บุรี"]
        drr_label = f"ราคาวัสดุ ทช {self.current_province}" if self.current_province in drr_provinces else "ราคาวัสดุ ทช สระบุรี"
        labels = {
            "oil": f"ดีเซล ({self.current_province})",
            "cmi_c": "วัสดุก่อสร้าง (ส่วนกลาง)",
            "cmi_prov": f"วัสดุก่อสร้าง ({self.current_province})",
            "drr_srb": drr_label,
            "asphalt": "ราคาแอสฟัลต์",
            "k": "ดัชนีค่า K"
        }

        for key, new_val in current_snapshot.items():
            if key in suppressed_keys:
                continue
            old_val = self.last_data.get(key, "")
            if not old_val and key == "cmi_prov":
                old_val = self.last_data.get("cmi_s", "")
            if old_val and old_val != new_val:
                changes.append(f"• {labels.get(key, key)}:\n  เดิม: {old_val}\n  ใหม่: {new_val}")
                if key in download_snapshot:
                    downloads_to_run.append((key, download_snapshot[key]))
            elif key == "asphalt" and old_val == new_val:
                dl_info = download_snapshot.get("asphalt") or {}
                if dl_info.get("is_file_updated"):
                    if dl_info.get("has_existing_file", True):
                        changes.append(
                            f"• {labels['asphalt']} (อัปเดตไฟล์ใหม่ในเดือนเดิม):\n"
                            f"  เดิม: {old_val} (ไฟล์เดิม)\n"
                            f"  ใหม่: {new_val} (ไฟล์ใหม่ - บันทึกทับไฟล์เดิม)"
                        )
                    else:
                        changes.append(
                            f"• {labels['asphalt']} (ยังไม่พบไฟล์ในเครื่อง):\n"
                            f"  เดือน: {new_val} (กำลังดาวน์โหลดไฟล์)"
                        )
                    downloads_to_run.append((key, dl_info))

        if changes:
            commit_state = {
                "data": current_snapshot,
                "asphalt_meta": asphalt_meta_snapshot,
                "pending_download_keys": {k for k, _ in downloads_to_run},
                "failed_keys": set(),
                "acknowledged": False,
                "lock": threading.Lock(),
            }
            self.show_popup(changes, has_downloads=bool(downloads_to_run), commit_state=commit_state)
            if downloads_to_run:
                t = threading.Thread(
                    target=self._download_new_files,
                    args=(downloads_to_run, commit_state),
                    daemon=True,
                )
                with self.data_lock:
                    self.active_download_threads.add(t)
                t.start()
        else:
            with self.data_lock:
                for k, v in current_snapshot.items():
                    self.last_data[k] = v
                if asphalt_meta_snapshot is not None:
                    self.last_data["asphalt_meta"] = asphalt_meta_snapshot
                self.save_json_file(self.data_file, self.last_data)

    # --- 1. ราคาน้ำมันดีเซล (รายจังหวัด: ปตท. -> โยธาไทย; ส่วนกลาง: เพิ่ม สนพ./บางจาก/chnwt) ---
    CENTRAL_OIL_PROVINCES = {"ส่วนกลาง", "กรุงเทพมหานคร", "กรุงเทพฯ"}
    PTTOR_NEWS_URL = "https://www.pttor.com/news/oil-price"

    @staticmethod
    def _format_thai_short_date(day, month, be_year_full):
        months_th = ['', 'ม.ค.', 'ก.พ.', 'มี.ค.', 'เม.ย.', 'พ.ค.', 'มิ.ย.', 'ก.ค.', 'ส.ค.', 'ก.ย.', 'ต.ค.', 'พ.ย.', 'ธ.ค.']
        return f"{day} {months_th[month]} {be_year_full % 100}"

    def _fetch_oil_from_pttor(self, prov):
        """แหล่งหลัก: PTT OR SOAP API (รองรับราคาแยกรายจังหวัด พร้อม User-Agent และ Retry)"""
        url_ptt = "https://orapiweb.pttor.com/oilservice/OilPrice.asmx"
        is_central = prov in self.CENTRAL_OIL_PROVINCES
        if is_central:
            soap = """<?xml version="1.0" encoding="utf-8"?>
<soap:Envelope xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsd="http://www.w3.org/2001/XMLSchema" xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
  <soap:Body>
    <CurrentOilPrice xmlns="http://www.pttor.com">
      <Language>thai</Language>
    </CurrentOilPrice>
  </soap:Body>
</soap:Envelope>"""
            action = '"http://www.pttor.com/CurrentOilPrice"'
        else:
            soap = f"""<?xml version="1.0" encoding="utf-8"?>
<soap:Envelope xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsd="http://www.w3.org/2001/XMLSchema" xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
  <soap:Body>
    <CurrentOilPriceProvincial xmlns="http://www.pttor.com">
      <Language>thai</Language>
      <Province>{prov}</Province>
    </CurrentOilPriceProvincial>
  </soap:Body>
</soap:Envelope>"""
            action = '"http://www.pttor.com/CurrentOilPriceProvincial"'

        headers = {
            'Content-Type': 'text/xml; charset=utf-8',
            'SOAPAction': action,
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
        }
        xml_raw = None
        last_err = None
        for attempt in range(2):
            try:
                req = urllib.request.Request(url_ptt, data=soap.encode('utf-8'), headers=headers)
                with urllib.request.urlopen(req, timeout=10) as resp:
                    xml_raw = html.unescape(resp.read().decode('utf-8'))
                break
            except Exception as e:
                last_err = e
                if attempt == 0:
                    time.sleep(1.5)
        if xml_raw is None:
            raise last_err

        price_val = None
        raw_date = None
        if not is_central:
            blocks = re.findall(r'<FUEL_PROVINCIAL>(.*?)</FUEL_PROVINCIAL>', xml_raw, re.S)
            candidates = []
            for blk in blocks:
                if re.search(r'<PRODUCT>\s*ดีเซล\s*</PRODUCT>', blk):
                    m_loc = re.search(r'<LOCATION>\s*([^<]+)\s*</LOCATION>', blk)
                    m_pr = re.search(r'<PRICE>\s*([\d\.]+)\s*</PRICE>', blk)
                    m_dt = re.search(r'<PRICE_DATE>\s*([^<]+)\s*</PRICE_DATE>', blk)
                    if m_pr:
                        loc = m_loc.group(1).strip() if m_loc else ""
                        dt_s = m_dt.group(1).strip() if m_dt else ""
                        candidates.append((loc, float(m_pr.group(1)), dt_s))
            if candidates:
                preferred = [c for c in candidates if "เมือง" in c[0] or c[0] == prov]
                chosen = preferred[0] if preferred else candidates[0]
                price_val, raw_date = chosen[1], chosen[2]

        if price_val is None:
            m_price = re.search(r'<PRODUCT>\s*ดีเซล\s*</PRODUCT>\s*<PRICE>\s*([\d\.]+)\s*</PRICE>', xml_raw)
            if not m_price:
                raise ValueError("ไม่พบข้อมูลราคาดีเซลจาก PTT OR")
            price_val = float(m_price.group(1))
            m_date = re.search(r'<PRICE_DATE>\s*([^<]+)\s*</PRICE_DATE>', xml_raw)
            raw_date = m_date.group(1).strip() if m_date else ""

        date_display = "มีผล: ล่าสุด"
        if raw_date:
            try:
                dt = datetime.fromisoformat(raw_date)
                date_display = f"มีผล: {self._format_thai_short_date(dt.day, dt.month, dt.year + 543)}"
            except Exception:
                pass
        return price_val, date_display, "https://www.pttor.com/th/oil_price"

    def _fetch_oil_from_yotathai(self, prov):
        """แหล่งสำรองรายจังหวัด: Yotathai (ดึงราคาขายปลีก ปตท. แยกรายจังหวัดโดยตรง)"""
        target_prov = "กรุงเทพมหานคร" if prov in self.CENTRAL_OIL_PROVINCES else prov
        page_url = "https://www.yotathai.com/oil/" + urllib.parse.quote(target_prov)
        req = urllib.request.Request(
            page_url,
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            body = resp.read().decode('utf-8', errors='ignore')

        trs = re.findall(r'<tr[^>]*>(.*?)</tr>', body, re.S)
        diesel_col = 1
        rows = []
        for tr in trs:
            cells = [re.sub(r'<[^>]+>', '', c).strip() for c in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', tr, re.S)]
            if any("ดีเซล" in c for c in cells):
                for idx, c in enumerate(cells):
                    if "ดีเซล" in c:
                        diesel_col = idx
                        break
                continue
            if len(cells) > diesel_col and re.match(r'^\d+\.\d{2}$', cells[diesel_col]):
                rows.append((cells[0], float(cells[diesel_col])))
        if not rows:
            raise ValueError(f"ไม่พบข้อมูลราคาดีเซลรายจังหวัดจาก Yotathai ({target_prov})")

        preferred = [r for r in rows if "เมือง" in r[0] or "กรุงเทพ" in r[0] or r[0] == target_prov]
        chosen = preferred[0] if preferred else rows[0]
        price_val = chosen[1]

        date_str = "ล่าสุด"
        m_date = re.search(r'ราคาขายปลีก\s*ปตท\.\s*ประจำวันที่\s*<[^>]+>\s*(\d{1,2})\s+([ก-๙]+)\s+(25\d{2})', body)
        if m_date:
            try:
                day_num = int(m_date.group(1))
                month_name = m_date.group(2).strip()
                year_be = int(m_date.group(3))
                if month_name in self.THAI_FULL_MONTHS:
                    month_num = self.THAI_FULL_MONTHS.index(month_name) + 1
                    date_str = self._format_thai_short_date(day_num, month_num, year_be)
            except Exception:
                pass

        return price_val, f"มีผล: {date_str} (โยธาไทย)", page_url

    def _fetch_oil_from_eppo(self, prov):
        """แหล่งสำรองอันดับ 1: สนพ. (EPPO Official JSON API - ดึงราคา ปตท. ทางการ)"""
        url_eppo = "https://www.eppo.go.th/wp-json/oil-api/v1/oil-prices"
        req = urllib.request.Request(url_eppo, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode('utf-8'))

        ptt_data = data.get("data", {}).get("ptt", {})
        raw_price = ptt_data.get("oil_ptt_ds")
        if not raw_price or raw_price == "-":
            raise ValueError("ไม่พบราคาดีเซลจาก EPPO")
        price_val = float(raw_price)

        date_str = "ล่าสุด"
        raw_date = ptt_data.get("oil_ptt_date", "")
        if raw_date and "-" in raw_date:
            try:
                dt = datetime.strptime(raw_date.strip(), "%Y-%m-%d")
                date_str = self._format_thai_short_date(dt.day, dt.month, dt.year + 543)
            except Exception:
                pass

        suffix = " (สนพ.)" if prov in ["ส่วนกลาง", "กรุงเทพมหานคร", "กรุงเทพฯ"] else " (กลาง/สนพ.)"
        return price_val, f"มีผล: {date_str}{suffix}", "https://www.eppo.go.th/index.php/th/petroleum/price/oil-price"

    def _fetch_oil_from_bangchak(self, prov):
        """แหล่งสำรองอันดับ 1: Bangchak Official JSON API (เร็ว ~0.23s, เป็นราคากลาง/กทม.)"""
        url_bcp = "https://oil-price.bangchak.co.th/ApiOilPrice2/th"
        req = urllib.request.Request(url_bcp, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode('utf-8'))

        if not isinstance(data, list) or not data:
            raise ValueError("รูปแบบข้อมูล Bangchak ไม่ถูกต้อง")

        oil_list = json.loads(data[0].get("OilList", "[]"))
        price_val = None
        for item in oil_list:
            name = str(item.get("OilName", "")).strip()
            if name in ("ไฮดีเซล S", "ดีเซล"):
                price_val = float(item["PriceToday"])
                break
        if price_val is None:
            raise ValueError("ไม่พบราคาดีเซลจาก Bangchak")

        date_str = "ล่าสุด"
        raw_date = data[0].get("OilPriceDate", "")
        if raw_date and "/" in raw_date:
            try:
                dd, mm, yyyy_be = map(int, raw_date.split("/"))
                date_str = self._format_thai_short_date(dd, mm, yyyy_be)
            except Exception:
                pass

        suffix = " (บางจาก)" if prov in ["ส่วนกลาง", "กรุงเทพมหานคร", "กรุงเทพฯ"] else " (กลาง/บางจาก)"
        return price_val, f"มีผล: {date_str}{suffix}", "https://www.bangchak.co.th/th/oilprice"

    def _fetch_oil_from_chnwt(self, prov):
        """แหล่งสำรองอันดับ 2: Community REST API (api.chnwt.dev, ใช้เมื่อเว็บทางการล่มทั้งคู่)"""
        url_chnwt = "https://api.chnwt.dev/thai-oil-api/latest"
        req = urllib.request.Request(url_chnwt, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode('utf-8'))

        resp_obj = data.get("response", {})
        stations = resp_obj.get("stations", {})
        price_val = None
        for st_key in ("ptt", "bcp"):
            st = stations.get(st_key, {})
            for fuel_key in ("diesel", "diesel_b7", "hi_diesel_s"):
                fuel = st.get(fuel_key)
                if isinstance(fuel, dict) and fuel.get("price"):
                    price_val = float(fuel["price"])
                    break
            if price_val is not None:
                break

        if price_val is None:
            raise ValueError("ไม่พบราคาดีเซลจาก api.chnwt.dev")

        date_raw = resp_obj.get("date", "ล่าสุด")
        suffix = " (สำรอง)" if prov in ["ส่วนกลาง", "กรุงเทพมหานคร", "กรุงเทพฯ"] else " (กลาง/สำรอง)"
        return price_val, f"มีผล: {date_raw}{suffix}", "https://www.pttor.com/th/oil_price"

    def fetch_ptt_oil_data(self, gen=None, prov=None):
        if prov is None:
            prov = self.current_province.strip()
        if gen is None:
            gen = self.fetch_generation

        if prov in self.CENTRAL_OIL_PROVINCES:
            sources = (
                self._fetch_oil_from_pttor,
                self._fetch_oil_from_yotathai,
                self._fetch_oil_from_eppo,
                self._fetch_oil_from_bangchak,
                self._fetch_oil_from_chnwt,
            )
        else:
            # สำหรับต่างจังหวัด ห้ามตกไปใช้แหล่งราคากลาง กทม. (EPPO/บางจาก/chnwt) เด็ดขาด
            sources = (
                self._fetch_oil_from_pttor,
                self._fetch_oil_from_yotathai,
            )

        result = None
        for fetcher in sources:
            if self.is_stale_gen(gen):
                self.task_done(gen)
                return
            try:
                result = fetcher(prov)
                break
            except Exception:
                continue

        try:
            if self.is_stale_gen(gen):
                return
            if result is not None:
                price_val, date_display, link_url = result
                price_str = f"{price_val:.2f} บ./ลิตร"
                with self.data_lock:
                    self.current_data["oil"] = price_str

                self.root.after(0, lambda g=gen, p=price_str: None if self.is_stale_gen(g) else self._update_oil_display(p, "#2ECC71"))
                self.root.after(0, lambda g=gen, d=date_display: None if self.is_stale_gen(g) else self.canvas.itemconfig(self.oil_date_id, text=d, fill="#BDC3C7"))
                # ลิงก์ที่ตัวเลขราคาน้ำมันและ 🔗 ให้เข้าเว็บ ปตท. (pttor.com/news/oil-price) เสมอ ส่วน 🖨️ ใช้สั่งสร้าง PDF พร้อมพิมพ์
                self.root.after(0, lambda g=gen: None if self.is_stale_gen(g) else self.setup_oil_actions())
            else:
                fail_msg = "ไม่พบราคารายจังหวัด" if prov not in self.CENTRAL_OIL_PROVINCES else "ไม่สามารถดึงข้อมูลได้"
                self.root.after(0, lambda g=gen: None if self.is_stale_gen(g) else self._update_oil_display("❌ ล้มเหลว", "#E74C3C"))
                self.root.after(0, lambda g=gen, m=fail_msg: None if self.is_stale_gen(g) else self.canvas.itemconfig(self.oil_date_id, text=m, fill="#BDC3C7"))
        finally:
            self.task_done(gen)

    def _update_oil_display(self, price_text, color="#2ECC71"):
        self.canvas.itemconfig(self.oil_price_id, text=price_text, fill=color)
        self.canvas.itemconfig(self.oil_link_icon_id, fill=color)
        bbox = self.canvas.bbox(self.oil_price_id)
        if bbox:
            mid_y = (bbox[1] + bbox[3]) // 2
            link_x = bbox[2] + 4
            self.canvas.coords(self.oil_link_icon_id, link_x, mid_y)
            link_bbox = self.canvas.bbox(self.oil_link_icon_id)
            print_x = (link_bbox[2] + 3) if link_bbox else (link_x + 18)
            self.canvas.coords(self.oil_print_icon_id, print_x, mid_y)

    def setup_oil_actions(self):
        self.setup_link("oil_web_link", self.PTTOR_NEWS_URL)
        self.canvas.tag_bind("oil_print_btn", "<Button-1>", lambda e: self.open_pttor_printable_pdf())
        self.canvas.tag_bind("oil_print_btn", "<Enter>", lambda e: self.canvas.config(cursor="hand2"))
        self.canvas.tag_bind("oil_print_btn", "<Leave>", lambda e: self.canvas.config(cursor=""))

    def open_pttor_printable_pdf(self, icon=None, item=None):
        """สร้างและเปิด PDF หน้าเว็บราคาน้ำมัน ปตท. (pttor.com/news/oil-price) โดยตั้งค่าจังหวัด/อำเภอเมืองให้อัตโนมัติ"""
        with self.oil_pdf_lock:
            if self.printing_oil_pdf:
                return
            self.printing_oil_pdf = True

        prov = self.current_province.strip()
        try:
            prev_text = self.canvas.itemcget(self.oil_date_id, "text")
            prev_fill = self.canvas.itemcget(self.oil_date_id, "fill")
        except Exception:
            prev_text, prev_fill = "มีผล: ล่าสุด", "#BDC3C7"

        self.root.after(0, lambda: self.canvas.itemconfig(self.oil_date_id, text="⏳ กำลังเตรียม PDF ปตท....", fill="#F39C12"))
        threading.Thread(target=self._generate_pttor_pdf_worker, args=(prov, prev_text, prev_fill), daemon=True).start()

    def _build_pttor_printable_pdf(self, prov, dest_dir=None):
        """ใช้ Headless Chrome/Edge เปิด pttor.com/news/oil-price เลือกจังหวัด/อำเภอเมือง แล้วสร้างไฟล์ PDF พร้อมพิมพ์"""
        driver = self.get_webdriver(load_images=True)
        if not driver:
            raise RuntimeError("ไม่พบเบราว์เซอร์ Chrome หรือ Edge")

        try:
            driver.set_page_load_timeout(25)
            driver.set_window_size(1440, 1000)
            driver.get(self.PTTOR_NEWS_URL)

            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.ID, "province_history_regional"))
            )
            time.sleep(1.5)

            target_prov = "กรุงเทพมหานคร" if prov in self.CENTRAL_OIL_PROVINCES else prov
            reg_options = driver.execute_script(
                "return Array.from(document.querySelectorAll('#province_history_regional option')).map(o => o.value);"
            )

            def _wait_table_and_fallback_prev_month(prov_sel, month_sel, year_sel, table_sel):
                def _wait_ajax_done():
                    time.sleep(0.6)
                    WebDriverWait(driver, 15).until(
                        lambda drv: drv.execute_script(
                            "var tbl = arguments[0];"
                            "var t = jQuery(tbl + ' tbody').text();"
                            "return (typeof jQuery !== 'undefined') && jQuery.active === 0 "
                            "&& jQuery(tbl).is(':visible') "
                            "&& !jQuery(tbl).closest('.jet-tabs__content-item, .elementor-widget-container').find('[id*=\"loading\"]:visible').length "
                            "&& (/\\d+\\.\\d{2}/.test(t) || t.indexOf('ไม่พบข้อมูล') !== -1);",
                            table_sel,
                        )
                    )
                    return driver.execute_script(
                        "return /\\d+\\.\\d{2}/.test(jQuery(arguments[0] + ' tbody').text());",
                        table_sel,
                    )

                if _wait_ajax_done():
                    return True

                # หากต้นเดือนใหม่ยังไม่มีประกาศปรับราคา ให้ถอยไปเดือนก่อนหน้าอัตโนมัติ (สูงสุด 3 เดือน)
                cur_m_str, cur_y_str, avail_years = driver.execute_script(
                    "return [jQuery(arguments[0]).val(), jQuery(arguments[1]).val(), "
                    "Array.from(document.querySelectorAll(arguments[1] + ' option')).map(o => o.value)];",
                    month_sel, year_sel,
                )
                if not str(cur_m_str).isdigit() or not str(cur_y_str).isdigit():
                    return False
                cur_m, cur_y = int(cur_m_str), int(cur_y_str)
                for _ in range(3):
                    cur_m -= 1
                    if cur_m < 1:
                        cur_m = 12
                        cur_y -= 1
                    if str(cur_y) not in avail_years:
                        break
                    driver.execute_script(
                        "jQuery(arguments[0]).val(arguments[2]).trigger('change');"
                        "jQuery(arguments[1]).val(arguments[3]).trigger('change');"
                        "var btn = jQuery(arguments[4]).closest('.elementor-widget-container, .jet-tabs__content').find('button:contains(\"ค้นหา\")').first();"
                        "if (btn.length) btn.click();",
                        month_sel, year_sel, str(cur_m), str(cur_y), prov_sel,
                    )
                    if _wait_ajax_done():
                        return True
                return False

            if target_prov in reg_options:
                # ใช้งานแท็บ ภูมิภาค -> เลือกจังหวัด -> อำเภอเมือง -> ค้นหา
                driver.execute_script("""
                    var tabs = document.querySelectorAll('.jet-tabs__control');
                    for (var i = 0; i < tabs.length; i++) {
                        var txt = tabs[i].innerText.trim();
                        if (txt === 'ราคาน้ำมันขายปลีกภูมิภาค' || txt === 'ภูมิภาค') {
                            tabs[i].click();
                        }
                    }
                """)
                time.sleep(0.5)
                initial_dists = driver.execute_script(
                    "return Array.from(document.querySelectorAll('#district_history_regional option')).map(o => o.value);"
                )
                driver.execute_script(
                    "jQuery('#province_history_regional').val(arguments[0]).trigger('change');",
                    target_prov,
                )

                # รอให้รายการอำเภอโหลดตามจังหวัดที่เลือก
                if target_prov != (reg_options[0] if reg_options else ""):
                    try:
                        WebDriverWait(driver, 8).until(
                            lambda drv: drv.execute_script(
                                "var opts = Array.from(document.querySelectorAll('#district_history_regional option')).map(o => o.value);"
                                "return opts.length > 0 && JSON.stringify(opts) !== arguments[0];",
                                json.dumps(initial_dists),
                            )
                        )
                    except Exception:
                        time.sleep(2)
                else:
                    time.sleep(1)

                driver.execute_script("""
                    var $d = jQuery('#district_history_regional');
                    var opts = Array.from($d[0].options).map(o => o.value);
                    var provName = arguments[0];
                    var target = opts.find(v => v.indexOf('เมือง') !== -1) || opts.find(v => v === provName) || opts[0];
                    if (target) $d.val(target).trigger('change');
                    var btn = jQuery('#province_history_regional').closest('.elementor-widget-container, .jet-tabs__content').find('button:contains("ค้นหา")').first();
                    if (btn.length) btn.click();
                """, target_prov)
                _wait_table_and_fallback_prev_month(
                    "#province_history_regional", "#month_history_regional", "#year_history_regional", "#historical_regional_table"
                )
            else:
                # กรณี กทม. (แท็บ กทม. และปริมณฑล)
                driver.execute_script("""
                    var tabs = document.querySelectorAll('.jet-tabs__control');
                    for (var i = 0; i < tabs.length; i++) {
                        var txt = tabs[i].innerText.trim();
                        if (txt === 'ราคาขายปลีก กทม. และปริมณฑล' || txt === 'กทม. และปริมณฑล') {
                            tabs[i].click();
                        }
                    }
                """)
                time.sleep(0.5)
                driver.execute_script("""
                    var $p = jQuery('#province_history');
                    $p.val(arguments[0]).trigger('change');
                    var btn = $p.closest('.elementor-widget-container, .jet-tabs__content').find('button:contains("ค้นหา")').first();
                    if (btn.length) btn.click();
                """, target_prov)
                _wait_table_and_fallback_prev_month(
                    "#province_history", "#month_history", "#year_history", "#historical_table"
                )

            # จัดรูปแบบหน้าพิมพ์ให้ขยายเต็มความกว้าง A4 แนวนอน และไฮไลต์เฉพาะราคาน้ำมันดีเซลล่าสุด
            driver.execute_script("""
                jQuery('.cli-bar-btn_container a, #cookie_action_close_header, .pum-close, .dialog-close-button').click();
                var style = document.createElement('style');
                style.innerHTML = `
                    @page { size: A4 landscape; margin: 11mm 8mm; }
                    @media print {
                        .elementor-location-header, .elementor-location-footer,
                        .cli-modal-backdrop, #cookie-law-info-bar, #scroll-to-top, .scroll-to-top {
                            display: none !important;
                        }
                        .e-con-inner, .e-con, .elementor-container, .container,
                        .jet-tabs, .jet-tabs__content-wrapper, .jet-tabs__content {
                            max-width: 100% !important;
                            width: 100% !important;
                            padding-left: 4px !important;
                            padding-right: 4px !important;
                            margin-left: 0 !important;
                            margin-right: 0 !important;
                        }
                        .jet-tabs__control-wrapper {
                            width: 170px !important;
                            min-width: 170px !important;
                            flex: 0 0 170px !important;
                        }
                        .dataTables_scrollBody, .dataTables_scrollHead, .table-responsive, div[style*="overflow"] {
                            overflow: visible !important;
                            width: 100% !important;
                        }
                        #historical_regional_table, #historical_table, table.dataTable {
                            width: 100% !important;
                            max-width: 100% !important;
                            table-layout: fixed !important;
                            border-collapse: collapse !important;
                        }
                        #historical_regional_table th, #historical_regional_table td,
                        #historical_table th, #historical_table td {
                            padding: 7px 4px !important;
                            white-space: normal !important;
                            word-break: break-word !important;
                            text-align: center !important;
                            vertical-align: middle !important;
                        }
                        #historical_regional_table th:first-child, #historical_regional_table td:first-child,
                        #historical_table th:first-child, #historical_table td:first-child {
                            width: 13% !important;
                            font-size: 13.5px !important;
                            font-weight: normal !important;
                            color: #1B2631 !important;
                        }
                        #historical_regional_table td:not(:first-child),
                        #historical_table td:not(:first-child) {
                            font-size: 18px !important;
                            font-weight: normal !important;
                            color: #000000 !important;
                        }
                        #historical_regional_table tbody tr:first-child td:nth-child(3),
                        #historical_table tbody tr:first-child td:nth-child(3) {
                            background-color: #EBF5FB !important;
                            font-size: 20px !important;
                            font-weight: normal !important;
                            color: #0B5345 !important;
                        }
                        #historical_regional_table th img, #historical_table th img {
                            width: 100% !important;
                            max-width: 82px !important;
                            height: auto !important;
                        }
                    }
                `;
                document.head.appendChild(style);
                jQuery('.elementor-location-header, .elementor-location-footer, .cli-modal-backdrop, #cookie-law-info-bar').hide();
                jQuery('.e-con-inner, .container').css({'max-width': '100%', 'width': '100%'});
                jQuery('#historical_regional_table, #historical_table').css('width', '100%');
            """)
            time.sleep(0.8)

            # Chrome CDP: paperWidth/paperHeight ต้องใส่ขนาดแนวตั้ง (8.27x11.69) เมื่อใช้ landscape=True จึงจะได้กระดาษแนวนอนจริง
            pdf_res = driver.execute_cdp_cmd("Page.printToPDF", {
                "printBackground": True,
                "landscape": True,
                "displayHeaderFooter": True,
                "paperWidth": 8.27,
                "paperHeight": 11.69,
                "scale": 1.0,
                "marginTop": 0.45,
                "marginBottom": 0.45,
                "marginLeft": 0.3,
                "marginRight": 0.3,
            })
            pdf_bytes = base64.b64decode(pdf_res["data"])
            if not pdf_bytes.startswith(b"%PDF"):
                raise ValueError("Generated output is not a valid PDF")

            out_dir = self._get_download_dest_dir(dest_dir)
            safe_prov = re.sub(r'[\\/:*?"<>|\s]+', "_", target_prov).strip("_") or "oil"
            now_dt = datetime.now()
            stamp = f"{now_dt.year + 543}{now_dt.month:02d}{now_dt.day:02d}"
            pdf_path = os.path.join(out_dir, f"PTTOR_Oil_{safe_prov}_{stamp}.pdf")
            tmp_path = pdf_path + ".tmp"
            with open(tmp_path, "wb") as f:
                f.write(pdf_bytes)
            os.replace(tmp_path, pdf_path)
            return pdf_path
        finally:
            with self.drivers_lock:
                self.active_drivers.discard(driver)
            try:
                driver.quit()
            except Exception:
                pass

    def _generate_pttor_pdf_worker(self, prov, prev_text, prev_fill):
        try:
            pdf_path = self._build_pttor_printable_pdf(prov)
            try:
                os.startfile(pdf_path)
            except Exception:
                webbrowser.open(pdf_path)
        except Exception:
            webbrowser.open(self.PTTOR_NEWS_URL)
        finally:
            with self.oil_pdf_lock:
                self.printing_oil_pdf = False
            def _restore_date(t=prev_text, c=prev_fill):
                try:
                    if self.canvas.itemcget(self.oil_date_id, "text") == "⏳ กำลังเตรียม PDF ปตท....":
                        self.canvas.itemconfig(self.oil_date_id, text=t, fill=c)
                except Exception:
                    pass
            self.root.after(0, _restore_date)

    # --- 2. ดัชนีราคาวัสดุก่อสร้าง TPSO (ส่วนกลาง & จังหวัดที่เลือก) ---
    def update_prov_ui_text(self, text, color="#2ECC71", prov=None):
        prov_name = prov if prov is not None else self.current_province
        self.canvas.itemconfig(self.tpso_prov_title_id, text=f"📍 {prov_name}:")
        bbox = self.canvas.bbox(self.tpso_prov_title_id)
        val_x = (bbox[2] + 4) if bbox else 75
        self.canvas.coords(self.tpso_prov_val_id, val_x, 112)
        self.canvas.itemconfig(self.tpso_prov_val_id, text=text, fill=color)

    def fetch_tpso_cmi_data(self, gen=None, prov=None):
        if prov is None:
            prov = self.current_province.strip()
        if gen is None:
            gen = self.fetch_generation
        url_master = "https://index-api.tpso.go.th/OpenApi/CmiPrice/Month/MasterData"
        url_data = "https://index-api.tpso.go.th/OpenApi/CmiPrice/Month"
        try:
            req = urllib.request.Request(url_master, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=10) as resp:
                raw_master = resp.read().decode('utf-8')
                latest_m = latest_y = None
                try:
                    master_json = json.loads(raw_master)
                    periods = master_json.get("dataAvailablePeriods", [])
                    if periods:
                        latest_m = int(periods[0]["endPeriod"])
                        latest_y = int(periods[0]["endYear"])
                except Exception:
                    pass
                if not latest_m or not latest_y:
                    m = re.search(r'"endPeriod"\s*:\s*(\d+).*?"endYear"\s*:\s*(\d+)', raw_master)
                    if not m:
                        raise ValueError("Master data invalid")
                    latest_m = int(m.group(1))
                    latest_y = int(m.group(2))
                if not (1 <= latest_m <= 12):
                    raise ValueError(f"Invalid month from TPSO MasterData: {latest_m}")

                if self.is_stale_gen(gen):
                    return

                months = ["", "ม.ค.", "ก.พ.", "มี.ค.", "เม.ย.", "พ.ค.", "มิ.ย.", "ก.ค.", "ส.ค.", "ก.ย.", "ต.ค.", "พ.ย.", "ธ.ค."]
                
                # 1. ข้อมูลส่วนกลาง
                central_str = f"{months[latest_m]} {latest_y}"
                with self.data_lock:
                    self.current_data["cmi_c"] = central_str
                self.root.after(0, lambda g=gen, s=central_str: None if self.is_stale_gen(g) else self.canvas.itemconfig(self.tpso_central_id, text=f"📍 กลาง: {s} 🔗", fill="#2ECC71"))

                # 2. ข้อมูลจังหวัดที่เลือก (ตรวจสอบจริงสูงสุด 3 เดือนย้อนหลังหากเดือนล่าสุดยังไม่ออก)
                prov_code = int(self.provinces_map.get(prov, "19"))
                found_m, found_y = None, None
                chk_m, chk_y = latest_m, latest_y

                for _ in range(4):
                    if self.is_stale_gen(gen):
                        return
                    payload = json.dumps({"year": chk_y, "month": chk_m, "type": prov_code}).encode('utf-8')
                    req_post = urllib.request.Request(url_data, data=payload, headers={'User-Agent': 'Mozilla/5.0', 'Content-Type': 'application/json'})
                    try:
                        with urllib.request.urlopen(req_post, timeout=10) as resp_post:
                            raw_post = resp_post.read().decode('utf-8')
                            if len(raw_post) > 50 and raw_post.strip() != "[]":
                                found_m, found_y = chk_m, chk_y
                                break
                    except Exception:
                        pass
                    chk_m -= 1
                    if chk_m < 1:
                        chk_m = 12
                        chk_y -= 1

                if found_m and found_y and 1 <= found_m <= 12:
                    prov_str = f"{months[found_m]} {found_y}"
                    if self.is_stale_gen(gen):
                        return
                    with self.data_lock:
                        self.current_data["cmi_prov"] = prov_str
                    display_val = f"{prov_str} 🔗"
                    self.root.after(0, lambda g=gen, v=display_val, p=prov: None if self.is_stale_gen(g) else self.update_prov_ui_text(v, "#2ECC71", p))
                else:
                    if not self.is_stale_gen(gen):
                        self.root.after(0, lambda g=gen, p=prov: None if self.is_stale_gen(g) else self.update_prov_ui_text("❌ ล้มเหลว 🔗", "#E74C3C", p))
        except Exception:
            if not self.is_stale_gen(gen):
                self.root.after(0, lambda g=gen: None if self.is_stale_gen(g) else self.canvas.itemconfig(self.tpso_central_id, text="📍 กลาง: ❌ ล้มเหลว 🔗", fill="#E74C3C"))
                self.root.after(0, lambda g=gen, p=prov: None if self.is_stale_gen(g) else self.update_prov_ui_text("❌ ล้มเหลว 🔗", "#E74C3C", p))
        finally:
            self.task_done(gen)

    # --- 3. ราคาวัสดุ ทช. (ดึงตรงจาก Google Drive รองรับ 4 จังหวัด และลิงก์ตรงเข้าไฟล์ PDF) ---
    DRR_MATERIAL_DIR = r"G:\My Drive\Shared\ประมาณราคาและกำหนดราคากลาง\ราคา วัสดุ ทช สระบุรี"
    DRR_ASPHALT_DIR = r"G:\My Drive\Shared\ประมาณราคาและกำหนดราคากลาง\ราคา ผลิตภัณฑ์แอสฟัลต์ กรมทางหลวงชนบท"

    @staticmethod
    def _get_download_dest_dir(preferred_dir):
        if preferred_dir and os.path.isdir(preferred_dir):
            return preferred_dir
        downloads_dir = os.path.join(os.path.expanduser("~"), "Downloads")
        os.makedirs(downloads_dir, exist_ok=True)
        return downloads_dir

    @staticmethod
    def _sanitize_prefixed_pdf_name(orig_name, be_year, month, max_len=120):
        clean_name = html.unescape(str(orig_name or "")).strip()
        # Google Drive aria-label มักมีคำต่อท้าย เช่น "...pdf PDF Shared"
        clean_name = re.sub(r'(\.pdf)\b.*$', r'\1', clean_name, flags=re.IGNORECASE)
        clean_name = re.sub(r'[\\/:*?"<>|\r\n\t]+', "_", clean_name).strip(" .")
        if not clean_name:
            clean_name = "document.pdf"
        if not clean_name.lower().endswith(".pdf"):
            clean_name += ".pdf"
        prefix_code = f"{int(be_year)}{int(month):02d}"
        if not clean_name.startswith(prefix_code):
            clean_name = f"{prefix_code}_{clean_name}"
        if len(clean_name) > max_len:
            stem = clean_name[:-4]
            clean_name = stem[:max_len - 4].rstrip(" ._") + ".pdf"
        return clean_name

    @staticmethod
    def _extract_gdrive_file_id(url):
        if not url or "drive.google.com" not in url:
            return None
        m = re.search(r'/file/d/([a-zA-Z0-9_-]{20,})', url)
        if m:
            return m.group(1)
        m = re.search(r'[?&]id=([a-zA-Z0-9_-]{20,})', url)
        if m:
            return m.group(1)
        return None

    @staticmethod
    def _download_pdf_bytes(url, opener=None, timeout=30):
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        req = urllib.request.Request(url, headers=headers)
        if opener is not None:
            with opener.open(req, timeout=timeout) as resp:
                return resp.read(), resp.headers
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read(), resp.headers
        except urllib.error.URLError as e:
            if not isinstance(getattr(e, "reason", None), ssl.SSLError):
                raise
            ctx = ssl._create_unverified_context()
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                return resp.read(), resp.headers
        except ssl.SSLError:
            ctx = ssl._create_unverified_context()
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                return resp.read(), resp.headers

    def _download_gdrive_pdf(self, file_id):
        cj = http.cookiejar.CookieJar()
        opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
        base_url = f"https://drive.google.com/uc?export=download&id={file_id}"
        data, resp_headers = self._download_pdf_bytes(base_url, opener=opener)
        if data.startswith(b"%PDF"):
            return data, resp_headers
        text = data.decode("utf-8", errors="ignore")
        confirm_m = re.search(r'name="confirm"\s+value="([^"]+)"', text) or re.search(r'confirm=([0-9A-Za-z_+-]+)', text)
        uuid_m = re.search(r'name="uuid"\s+value="([^"]+)"', text)
        if confirm_m:
            params = {"export": "download", "id": file_id, "confirm": confirm_m.group(1)}
            if uuid_m:
                params["uuid"] = uuid_m.group(1)
            confirm_url = "https://drive.usercontent.google.com/download?" + urllib.parse.urlencode(params)
            data, resp_headers = self._download_pdf_bytes(confirm_url, opener=opener)
        return data, resp_headers

    @staticmethod
    def _save_pdf_atomic(dest_path, data, overwrite=False):
        if not data or not data.startswith(b"%PDF"):
            raise ValueError("Downloaded content is not a valid PDF")
        if not overwrite and os.path.exists(dest_path) and os.path.getsize(dest_path) > 0:
            return False
        tmp_path = dest_path + ".tmp"
        try:
            with open(tmp_path, "wb") as f:
                f.write(data)
            os.replace(tmp_path, dest_path)
            return True
        except Exception:
            if os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except Exception:
                    pass
            raise

    @staticmethod
    def _extract_filename_from_url_or_headers(url, resp_headers, fallback_name):
        if resp_headers:
            cd = resp_headers.get("Content-Disposition") or ""
            m_star = re.search(r"filename\*=(?:UTF-8''|utf-8'')([^;\r\n]+)", cd)
            if m_star:
                return urllib.parse.unquote(m_star.group(1).strip(' "\''))
            m_plain = re.search(r'filename="?([^";\r\n]+)"?', cd)
            if m_plain:
                raw_name = urllib.parse.unquote(m_plain.group(1).strip(' "\''))
                try:
                    raw_name = raw_name.encode("latin-1").decode("utf-8")
                except (UnicodeEncodeError, UnicodeDecodeError):
                    pass
                return raw_name
        parsed_path = urllib.parse.urlparse(url).path
        base = urllib.parse.unquote(os.path.basename(parsed_path)).strip()
        if base and base.lower().endswith(".pdf"):
            return base
        return fallback_name

    def _update_popup_download_status(self, text, color="#BDC3C7", target_label=None):
        try:
            lbl = target_label if target_label is not None else self.download_status_label
            if self.update_popup and self.update_popup.winfo_exists() and lbl and lbl.winfo_exists() and lbl is self.download_status_label:
                lbl.config(text=text, fg=color)
                self.update_popup.update_idletasks()
                screen_h = self.root.winfo_screenheight()
                self.popup_h = min(max(150, self.update_popup.winfo_reqheight() + 10), max(200, screen_h - 80))
                self.update_popup_position()
        except Exception:
            pass

    def _commit_acknowledged_state(self, commit_state):
        if not commit_state:
            return
        with commit_state["lock"]:
            if not commit_state.get("acknowledged"):
                return
            data_snap = commit_state["data"]
            asphalt_meta_snap = commit_state.get("asphalt_meta")
            pending_dl = set(commit_state.get("pending_download_keys") or set())
            failed_dl = set(commit_state.get("failed_keys") or set())

        with self.data_lock:
            for k, v in data_snap.items():
                if k in pending_dl or k in failed_dl:
                    continue
                self.last_data[k] = v
            if (
                isinstance(asphalt_meta_snap, dict)
                and "asphalt" not in pending_dl
                and "asphalt" not in failed_dl
            ):
                self.last_data["asphalt_meta"] = asphalt_meta_snap.copy()
            self.save_json_file(self.data_file, self.last_data)

    def _download_new_files(self, downloads_to_run, commit_state=None):
        saved_items = []
        skipped_items = []
        failed_items = []

        try:
            for key, info in downloads_to_run:
                try:
                    if info.get("prefetched_error"):
                        raise ValueError(info["prefetched_error"])

                    dest_dir = self._get_download_dest_dir(info.get("target_dir"))
                    be_year = info["be_year"]
                    month = info["month"]
                    overwrite = bool(info.get("overwrite", False))

                    if info.get("prefetched_data") is not None:
                        data = info["prefetched_data"]
                        filename = info.get("prefetched_filename") or self._sanitize_prefixed_pdf_name(
                            info.get("fallback_name", "asphalt.pdf"), be_year, month
                        )
                        dest_path = os.path.join(dest_dir, filename)
                        if not overwrite and os.path.exists(dest_path) and os.path.getsize(dest_path) > 0:
                            skipped_items.append(filename)
                            continue
                    elif info["type"] == "gdrive":
                        filename = self._sanitize_prefixed_pdf_name(info.get("orig_name"), be_year, month)
                        dest_path = os.path.join(dest_dir, filename)
                        if not overwrite and os.path.exists(dest_path) and os.path.getsize(dest_path) > 0:
                            skipped_items.append(filename)
                            continue
                        data, _ = self._download_gdrive_pdf(info["file_id"])
                    else:
                        gdrive_id = self._extract_gdrive_file_id(info["url"])
                        if gdrive_id:
                            data, resp_headers = self._download_gdrive_pdf(gdrive_id)
                        else:
                            data, resp_headers = self._download_pdf_bytes(info["url"])
                        orig_name = self._extract_filename_from_url_or_headers(
                            info["url"], resp_headers, info.get("fallback_name", "asphalt.pdf")
                        )
                        filename = self._sanitize_prefixed_pdf_name(orig_name, be_year, month)
                        dest_path = os.path.join(dest_dir, filename)
                        if not overwrite and os.path.exists(dest_path) and os.path.getsize(dest_path) > 0:
                            skipped_items.append(filename)
                            continue

                    if self._save_pdf_atomic(dest_path, data, overwrite=overwrite):
                        prev_filename = info.get("prev_filename")
                        if overwrite and prev_filename and prev_filename != filename:
                            prev_path = os.path.join(dest_dir, prev_filename)
                            if os.path.exists(prev_path):
                                try:
                                    os.remove(prev_path)
                                except Exception:
                                    pass
                        if info.get("is_file_updated"):
                            saved_items.append(f"{filename} (บันทึกทับไฟล์เดิม) ({dest_dir})")
                        else:
                            saved_items.append(f"{filename} ({dest_dir})")
                    else:
                        skipped_items.append(filename)
                except Exception as e:
                    failed_items.append(f"{key}: {e}")
                    if commit_state:
                        with commit_state["lock"]:
                            commit_state["failed_keys"].add(key)
                finally:
                    if commit_state:
                        with commit_state["lock"]:
                            commit_state["pending_download_keys"].discard(key)
                        self._commit_acknowledged_state(commit_state)
        finally:
            with self.data_lock:
                self.active_download_threads.discard(threading.current_thread())

        lines = []
        if saved_items:
            lines.append("✅ ดาวน์โหลดแล้ว:\n" + "\n".join(f"• {s}" for s in saved_items))
        if skipped_items:
            lines.append("ℹ️ มีไฟล์อยู่แล้ว:\n" + "\n".join(f"• {s}" for s in skipped_items))
        if failed_items:
            lines.append("⚠️ ดาวน์โหลดไม่สำเร็จ:\n" + "\n".join(f"• {s}" for s in failed_items))

        if lines:
            status_text = "\n".join(lines)
            color = "#E74C3C" if failed_items and not saved_items else "#2ECC71"
            target_lbl = commit_state.get("status_label") if commit_state else None
            self.root.after(0, lambda t=status_text, c=color, l=target_lbl: self._update_popup_download_status(t, c, target_label=l))

    THAI_FULL_MONTHS = (
        'มกราคม', 'กุมภาพันธ์', 'มีนาคม', 'เมษายน', 'พฤษภาคม', 'มิถุนายน',
        'กรกฎาคม', 'สิงหาคม', 'กันยายน', 'ตุลาคม', 'พฤศจิกายน', 'ธันวาคม'
    )
    THAI_SHORT_MONTHS = (
        'ม.ค.', 'ก.พ.', 'มี.ค.', 'เม.ย.', 'พ.ค.', 'มิ.ย.',
        'ก.ค.', 'ส.ค.', 'ก.ย.', 'ต.ค.', 'พ.ย.', 'ธ.ค.'
    )

    @staticmethod
    def _thai_consonants(text):
        return "".join(c for c in text if '\u0e01' <= c <= '\u0e2e')

    @classmethod
    def _extract_thai_month_year(cls, text, allow_short=False):
        """แยก (พ.ศ., เดือน 1-12) จากข้อความ รองรับคำสะกดเดือนผิดด้วยพยัญชนะหลักและ Fuzzy Matching"""
        clean = re.sub(r'[\u200b\u200c\u200d\ufeff\xa0]', '', str(text or "")).strip()
        if not clean:
            return (0, 0)

        # 1. แยกปี (รองรับ 4 หลักก่อน และ 2 หลักกรณี allow_short เช่น โฟลเดอร์ ก.ย. 69)
        year = 0
        m_year4 = re.search(r'(?<!\d)(25\d{2}|20\d{2})(?!\d)', clean)
        if m_year4:
            year = int(m_year4.group(1))
        elif allow_short:
            m_year2 = re.search(r'(?<=[ก-๙.\s_])(\d{2})(?!\d)', clean)
            if m_year2:
                year = int(m_year2.group(1))
        if 0 < year < 100:
            year += 2500
        elif 0 < year < 2500:
            year += 543

        # 2. เทียบชื่อเดือนเต็มตรงตัว
        for idx, m_name in enumerate(cls.THAI_FULL_MONTHS, start=1):
            if m_name in clean:
                return (year, idx)

        # 3. เทียบชื่อเดือนย่อตรงตัว (เฉพาะเมื่ออนุญาต เช่น Google Drive)
        if allow_short:
            for idx, m_short in enumerate(cls.THAI_SHORT_MONTHS, start=1):
                if m_short in clean:
                    return (year, idx)

        # 4. เทียบด้วยโครงสร้างพยัญชนะล้วนของชื่อเดือนเต็ม (แก้เคสสระ/วรรณยุกต์/นิคหิตผิด เช่น ธํนวาคม)
        full_skeletons = [cls._thai_consonants(m) for m in cls.THAI_FULL_MONTHS]
        candidates = []
        tokens = re.findall(r'[ก-๙]{4,}', clean)
        if m_year4:
            m_tok = re.search(r'([ก-๙]{4,})\s*' + re.escape(m_year4.group(1)), clean)
            if m_tok:
                candidates.append(m_tok.group(1))
        for tok in reversed(tokens):
            if tok not in candidates:
                candidates.append(tok)

        for tok in candidates:
            sk = cls._thai_consonants(tok)
            if sk in full_skeletons:
                return (year, full_skeletons.index(sk) + 1)

        # 5. Fuzzy Matching บนโครงสร้างพยัญชนะ (กันกรณีพิมพ์พยัญชนะผิด เช่น พฤษจิกายน / กรกฏาคม)
        best_ratio = 0.0
        best_month = 0
        for tok in candidates:
            sk = cls._thai_consonants(tok)
            if len(sk) < 3:
                continue
            for idx, ref_sk in enumerate(full_skeletons, start=1):
                ratio = difflib.SequenceMatcher(None, sk, ref_sk).ratio()
                if ratio > best_ratio:
                    best_ratio = ratio
                    best_month = idx
        if best_ratio >= 0.72:
            return (year, best_month)

        return (year, 0)

    def fetch_drr_srb_gdrive(self, gen=None, prov=None):
        main_url = "https://drive.google.com/drive/folders/19A3eM8O7M_2rnttpS4XyAlsNcd7X9hWV"
        drr_provinces = ["สระบุรี", "ลพบุรี", "ชัยนาท", "สิงห์บุรี"]
        current_p = (prov if prov is not None else self.current_province).strip()
        if gen is None:
            gen = self.fetch_generation
        is_drr_zone = current_p in drr_provinces
        target_p = current_p if is_drr_zone else "สระบุรี"
        title_text = f"ราคาวัสดุ ทช {target_p}" if is_drr_zone else "ราคาวัสดุ ทช สระบุรี"

        try:
            self.root.after(0, lambda g=gen, t=title_text: None if self.is_stale_gen(g) else self.canvas.itemconfig(self.drr_title_id, text=t))
        except Exception:
            pass

        try:
            req = urllib.request.Request(main_url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
            with urllib.request.urlopen(req, timeout=12) as resp:
                html_text = resp.read().decode('utf-8')

            if self.is_stale_gen(gen):
                return

            short_months = ['', 'ม.ค.', 'ก.พ.', 'มี.ค.', 'เม.ย.', 'พ.ค.', 'มิ.ย.', 'ก.ค.', 'ส.ค.', 'ก.ย.', 'ต.ค.', 'พ.ย.', 'ธ.ค.']

            # ค้นหา Folder รายเดือนทั้งหมด
            folder_pattern = r'aria-label="([^"]*ราคาวัสดุ[^"]*)"[^>]*?ssk=[\'"][^\'"]*?:([a-zA-Z0-9_-]{25,})-'
            sub_matches = re.findall(folder_pattern, html_text)

            parsed_subfolders = []
            for name, fid in sub_matches:
                year, month = self._extract_thai_month_year(name, allow_short=True)
                if year > 0 and month > 0:
                    clean_fid = fid.split('-')[0]
                    parsed_subfolders.append((year, month, clean_fid))

            parsed_subfolders = list(dict.fromkeys(parsed_subfolders))
            parsed_subfolders.sort(reverse=True)

            if not parsed_subfolders:
                raise ValueError("No monthly folders found")

            found_file_id = None
            found_pdf_name = None
            found_y = None
            found_m = None

            # 1. หากไม่ใช่ 4 จังหวัดนี้: ให้แสดงเดือนล่าสุดของโฟลเดอร์หลัก และลิงก์เข้าโฟลเดอร์เดือนล่าสุด
            if not is_drr_zone:
                latest_y, latest_m, latest_fid = parsed_subfolders[0]
                display_text = f"📍 ล่าสุด: {short_months[latest_m]} {latest_y}"
                folder_target_url = f"https://drive.google.com/drive/folders/{latest_fid}"
                pdf_target_url = folder_target_url
            else:
                # 2. ถ้าเป็น 4 จังหวัด (สระบุรี, ลพบุรี, ชัยนาท, สิงห์บุรี)
                # ค้นหาไฟล์ PDF ตรงของจังหวัดนั้น เริ่มจากโฟลเดอร์เดือนล่าสุด ถอยไปหาเดือนก่อนหน้าถ้ายังไม่ออก
                prov_aliases = [target_p]
                if target_p == "สิงห์บุรี":
                    prov_aliases.append("สห.")

                display_text = None
                folder_target_url = None
                pdf_target_url = None
                found_file_id = None
                found_pdf_name = None
                found_y = None
                found_m = None

                for y, m, fid in parsed_subfolders:
                    if self.is_stale_gen(gen):
                        return
                    folder_url = f"https://drive.google.com/drive/folders/{fid}"
                    try:
                        sub_req = urllib.request.Request(folder_url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
                        with urllib.request.urlopen(sub_req, timeout=8) as sub_resp:
                            sub_html = sub_resp.read().decode('utf-8')

                        # ค้นหาไฟล์ PDF และ File ID โดยตรง
                        pdf_pattern = r'aria-label="([^"]*?\.pdf[^"]*?)"[^>]*?ssk=[\'"][^\'"]*?:([a-zA-Z0-9_-]{20,})-0-\d+'
                        pdf_matches = re.findall(pdf_pattern, sub_html)
                        
                        for pdf_name, file_id in pdf_matches:
                            matched = any(alias in pdf_name for alias in prov_aliases)
                            if not matched and target_p == "สิงห์บุรี":
                                matched = bool(re.search(r'(?:^|[^ก-๙])สห(?:\.|[^ก-๙]|$)', pdf_name))
                            if matched:
                                found_file_id = file_id
                                found_pdf_name = pdf_name
                                found_y = y
                                found_m = m
                                break

                        if found_file_id:
                            display_text = f"📍 ล่าสุด: {short_months[m]} {y}"
                            folder_target_url = folder_url
                            pdf_target_url = f"https://drive.google.com/file/d/{found_file_id}/view"
                            break
                    except Exception:
                        pass

                # หากไม่พบไฟล์ PDF ให้ fallback ไปที่โฟลเดอร์ล่าสุด
                if not display_text:
                    latest_y, latest_m, latest_fid = parsed_subfolders[0]
                    display_text = f"📍 ล่าสุด: {short_months[latest_m]} {latest_y}"
                    folder_target_url = f"https://drive.google.com/drive/folders/{latest_fid}"
                    pdf_target_url = folder_target_url

            if self.is_stale_gen(gen):
                return
            with self.data_lock:
                self.current_data["drr_srb"] = display_text
                if is_drr_zone and found_file_id and found_y and found_m:
                    self.pending_downloads["drr_srb"] = {
                        "type": "gdrive",
                        "file_id": found_file_id,
                        "orig_name": found_pdf_name,
                        "be_year": found_y,
                        "month": found_m,
                        "target_dir": self.DRR_MATERIAL_DIR,
                    }

            self.root.after(0, lambda g=gen, d=display_text: None if self.is_stale_gen(g) else self.canvas.itemconfig(self.drr_srb_id, text=f"{d} 🔗", fill="#2ECC71"))
            # หัวข้อ -> ลิงก์เข้า Folder เดือนล่าสุดที่จังหวัดนั้นออก
            self.root.after(0, lambda g=gen, u=folder_target_url: None if self.is_stale_gen(g) else self.setup_link("drr_folder_link", u))
            # ข้อย่อย -> ลิงก์ตรงเข้าไฟล์ PDF ของจังหวัดนั้น
            self.root.after(0, lambda g=gen, u=pdf_target_url: None if self.is_stale_gen(g) else self.setup_link("drr_pdf_link", u))

        except Exception:
            if not self.is_stale_gen(gen):
                self.root.after(0, lambda g=gen: None if self.is_stale_gen(g) else self.canvas.itemconfig(self.drr_srb_id, text="📍 ล่าสุด: ❌ โหลดล้มเหลว 🔗", fill="#E74C3C"))
        finally:
            self.task_done(gen)

    # --- 4. ดัชนีค่า K จาก TPSO ---
    def fetch_tpso_k_data(self, gen=None):
        if gen is None:
            gen = self.fetch_generation
        url = "https://index-api.tpso.go.th/OpenApi/K/Month/MasterData"
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=10) as resp:
                m = re.search(r'"endPeriod"\s*:\s*(\d+).*?"endYear"\s*:\s*(\d+)', resp.read().decode('utf-8'))
                if m:
                    if self.is_stale_gen(gen):
                        return
                    months = ["", "ม.ค.", "ก.พ.", "มี.ค.", "เม.ย.", "พ.ค.", "มิ.ย.", "ก.ค.", "ส.ค.", "ก.ย.", "ต.ค.", "พ.ย.", "ธ.ค."]
                    k_m = int(m.group(1))
                    if not (1 <= k_m <= 12):
                        raise ValueError(f"Invalid month from TPSO K: {k_m}")
                    date_str = f"{months[k_m]} {m.group(2)}"
                    with self.data_lock:
                        self.current_data["k"] = date_str
                    self.root.after(0, lambda g=gen, d=date_str: None if self.is_stale_gen(g) else self.canvas.itemconfig(self.tpso_k_id, text=f"📍 ล่าสุด: {d} 🔗", fill="#2ECC71"))
                else:
                    raise ValueError("Regex not matched")
        except Exception:
            if not self.is_stale_gen(gen):
                self.root.after(0, lambda g=gen: None if self.is_stale_gen(g) else self.canvas.itemconfig(self.tpso_k_id, text="📍 ล่าสุด: ❌ โหลดล้มเหลว 🔗", fill="#E74C3C"))
        finally:
            self.task_done(gen)

    # --- 5. ราคาแอสฟัลต์ ทช. (Selenium Headless แบบเบา) ---
    @staticmethod
    def _head_url_headers(url, timeout=10):
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        req = urllib.request.Request(url, headers=headers, method='HEAD')
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.headers
        except urllib.error.URLError as e:
            if not isinstance(getattr(e, "reason", None), ssl.SSLError):
                return None
            try:
                ctx = ssl._create_unverified_context()
                with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                    return resp.headers
            except Exception:
                return None
        except ssl.SSLError:
            try:
                ctx = ssl._create_unverified_context()
                with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                    return resp.headers
            except Exception:
                return None
        except Exception:
            return None

    @staticmethod
    def _file_sha256(path):
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()

    def _inspect_asphalt_pdf(self, latest_pdf_url, latest_text, year_val, month_num, prev_meta):
        """ตรวจสอบว่าไฟล์แอสฟัลต์ล่าสุดเป็นไฟล์เดิมหรือไฟล์ใหม่ (เทียบ URL/HEAD/SHA256)"""
        prev_meta = prev_meta if isinstance(prev_meta, dict) else {}
        gdrive_id = self._extract_gdrive_file_id(latest_pdf_url)
        dest_dir = self._get_download_dest_dir(self.DRR_ASPHALT_DIR)

        prev_filename = prev_meta.get("filename")
        prev_file_exists = bool(
            prev_filename
            and os.path.exists(os.path.join(dest_dir, prev_filename))
            and os.path.getsize(os.path.join(dest_dir, prev_filename)) > 0
        )

        if not gdrive_id and prev_meta.get("url") == latest_pdf_url and prev_meta.get("sha256") and prev_file_exists:
            head_headers = self._head_url_headers(latest_pdf_url)
            if head_headers:
                etag = (head_headers.get("ETag") or "").strip()
                last_mod = (head_headers.get("Last-Modified") or "").strip()
                content_len = (head_headers.get("Content-Length") or "").strip()
                prev_etag = (prev_meta.get("etag") or "").strip()

                if etag and prev_etag:
                    head_unchanged = (etag == prev_etag)
                else:
                    head_unchanged = bool(
                        last_mod and content_len
                        and last_mod == prev_meta.get("last_modified")
                        and content_len == prev_meta.get("content_length")
                    )

                if head_unchanged:
                    return {
                        "is_updated": False,
                        "new_meta": prev_meta.copy(),
                        "prefetched_data": None,
                        "prefetched_filename": prev_filename,
                        "prefetched_error": None,
                        "has_existing_file": True,
                    }

        if gdrive_id:
            data, resp_headers = self._download_gdrive_pdf(gdrive_id)
        else:
            data, resp_headers = self._download_pdf_bytes(latest_pdf_url)

        if not data or not data.startswith(b"%PDF"):
            return {
                "is_updated": False,
                "new_meta": prev_meta.copy() if prev_meta else None,
                "prefetched_data": None,
                "prefetched_filename": None,
                "prefetched_error": "Downloaded content is not a valid PDF",
                "has_existing_file": prev_file_exists,
            }

        orig_name = self._extract_filename_from_url_or_headers(
            latest_pdf_url, resp_headers, latest_text or "asphalt.pdf"
        )
        filename = self._sanitize_prefixed_pdf_name(orig_name, year_val, month_num)
        sha256 = hashlib.sha256(data).hexdigest()
        etag = (resp_headers.get("ETag") or "").strip() if resp_headers else ""
        last_mod = (resp_headers.get("Last-Modified") or "").strip() if resp_headers else ""
        content_len = (
            (resp_headers.get("Content-Length") or "").strip() if resp_headers else ""
        ) or str(len(data))

        new_meta = {
            "url": latest_pdf_url,
            "be_year": year_val,
            "month": month_num,
            "filename": filename,
            "sha256": sha256,
            "etag": etag,
            "last_modified": last_mod,
            "content_length": content_len,
        }

        dest_path = os.path.join(dest_dir, filename)
        dest_exists = os.path.exists(dest_path) and os.path.getsize(dest_path) > 0
        has_existing_file = dest_exists or prev_file_exists

        if prev_meta.get("sha256"):
            same_month = (prev_meta.get("be_year") == year_val and prev_meta.get("month") == month_num)
            if same_month:
                is_updated = (sha256 != prev_meta["sha256"]) or (not dest_exists)
            else:
                is_updated = True
        else:
            if dest_exists:
                try:
                    is_updated = (sha256 != self._file_sha256(dest_path))
                except OSError:
                    is_updated = True
            else:
                is_updated = True

        return {
            "is_updated": is_updated,
            "new_meta": new_meta,
            "prefetched_data": data if is_updated else None,
            "prefetched_filename": filename,
            "prefetched_error": None,
            "has_existing_file": has_existing_file,
        }

    def fetch_drr_asphalt_data(self, gen=None):
        if gen is None:
            gen = self.fetch_generation
        url = "https://maintenance.drr.go.th/%E0%B8%81%E0%B8%A5%E0%B8%B8%E0%B9%88%E0%B8%A1%E0%B8%A7%E0%B8%B4%E0%B8%8A%E0%B8%B2%E0%B8%81%E0%B8%B2%E0%B8%A3%E0%B9%81%E0%B8%A5%E0%B8%B0%E0%B9%81%E0%B8%9C%E0%B8%99%E0%B8%87%E0%B8%B2%E0%B8%99"
        driver = self.get_webdriver()
        if not driver:
            if not self.is_stale_gen(gen):
                self.root.after(0, lambda g=gen: None if self.is_stale_gen(g) else self.canvas.itemconfig(self.drr_asphalt_id, text="📍 ล่าสุด: ❌ ไม่มีเบราว์เซอร์ 🔗", fill="#E74C3C"))
            self.task_done(gen)
            return
            
        try:
            driver.set_page_load_timeout(20)
            driver.get(url)
            if self.is_stale_gen(gen):
                return
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.XPATH, "//a[contains(., 'แอสฟัล') and @href]"))
            )
            if self.is_stale_gen(gen):
                return
            elements = driver.find_elements(By.XPATH, "//a[contains(., 'แอสฟัล') and @href]")
            found_items = []
            for el in elements:
                try:
                    t = el.text.strip()
                    href = el.get_attribute("href")
                except Exception:
                    continue
                if href:
                    year_val, month_num = self._extract_thai_month_year(t, allow_short=False)
                    if year_val > 0 and month_num > 0:
                        found_items.append((year_val, month_num, t, href))

            if found_items:
                short_months = ['', 'ม.ค.', 'ก.พ.', 'มี.ค.', 'เม.ย.', 'พ.ค.', 'มิ.ย.', 'ก.ค.', 'ส.ค.', 'ก.ย.', 'ต.ค.', 'พ.ย.', 'ธ.ค.']
                found_items.sort(key=lambda item: (item[0], item[1]), reverse=True)
                year_val, month_num, latest_text, latest_pdf_url = found_items[0]

                if self.is_stale_gen(gen):
                    return
                display_text = f"📍 ล่าสุด: {short_months[month_num]} {year_val}"
                inspect_res = {}
                with self.data_lock:
                    raw_meta = self.last_data.get("asphalt_meta") if isinstance(self.last_data, dict) else None
                    prev_meta = raw_meta.copy() if isinstance(raw_meta, dict) else None

                if latest_pdf_url:
                    try:
                        inspect_res = self._inspect_asphalt_pdf(
                            latest_pdf_url, latest_text, year_val, month_num, prev_meta
                        ) or {}
                    except Exception:
                        inspect_res = {}

                if self.is_stale_gen(gen):
                    return

                is_file_updated = bool(inspect_res.get("is_updated", False))
                new_meta = inspect_res.get("new_meta")
                prefetched_data = inspect_res.get("prefetched_data")
                prefetched_filename = inspect_res.get("prefetched_filename")
                prefetched_error = inspect_res.get("prefetched_error")
                has_existing_file = bool(inspect_res.get("has_existing_file", True))

                with self.data_lock:
                    self.current_data["asphalt"] = display_text
                    if isinstance(new_meta, dict):
                        self.current_asphalt_meta = new_meta
                    if latest_pdf_url:
                        prev_same_month_file = None
                        if (
                            isinstance(prev_meta, dict)
                            and prev_meta.get("be_year") == year_val
                            and prev_meta.get("month") == month_num
                        ):
                            prev_same_month_file = prev_meta.get("filename")
                        self.pending_downloads["asphalt"] = {
                            "type": "url",
                            "url": latest_pdf_url,
                            "fallback_name": latest_text,
                            "be_year": year_val,
                            "month": month_num,
                            "target_dir": self.DRR_ASPHALT_DIR,
                            "overwrite": True,
                            "is_file_updated": is_file_updated,
                            "has_existing_file": has_existing_file,
                            "prefetched_data": prefetched_data,
                            "prefetched_filename": prefetched_filename,
                            "prefetched_error": prefetched_error,
                            "prev_filename": prev_same_month_file,
                        }
                self.root.after(0, lambda g=gen, d=display_text: None if self.is_stale_gen(g) else self.canvas.itemconfig(self.drr_asphalt_id, text=f"{d} 🔗", fill="#2ECC71"))
                if latest_pdf_url:
                    self.root.after(0, lambda g=gen, u=latest_pdf_url: None if self.is_stale_gen(g) else self.setup_link("asphalt_pdf_link", u))
            else:
                if not self.is_stale_gen(gen):
                    self.root.after(0, lambda g=gen: None if self.is_stale_gen(g) else self.canvas.itemconfig(self.drr_asphalt_id, text="📍 ล่าสุด: ไม่พบข้อมูล 🔗", fill="#E74C3C"))
        except Exception:
            if not self.is_stale_gen(gen):
                self.root.after(0, lambda g=gen: None if self.is_stale_gen(g) else self.canvas.itemconfig(self.drr_asphalt_id, text="📍 ล่าสุด: ❌ โหลดล้มเหลว 🔗", fill="#E74C3C"))
        finally:
            with self.drivers_lock:
                self.active_drivers.discard(driver)
            try:
                driver.quit()
            except Exception:
                pass
            self.task_done(gen)

    # --- ส่วนติดต่อผู้ใช้และการวาดหน้าจอ (UI Drawing) ---
    def draw_text(self, x, y, text, font, color="white", tag=None):
        return self.canvas.create_text(x, y, text=text, font=font, fill=color, anchor="nw", tags=tag)

    def setup_link(self, tag, url):
        self.canvas.tag_bind(tag, "<Button-1>", lambda e, link=url: webbrowser.open(link))
        self.canvas.tag_bind(tag, "<Enter>", lambda e: self.canvas.config(cursor="hand2"))
        self.canvas.tag_bind(tag, "<Leave>", lambda e: self.canvas.config(cursor=""))

    def draw_ui(self):
        # ลายน้ำดอกเบี้ยเงินกู้ (Factor F) ตรงกลาง (คลิกเพื่อแก้ไขได้)
        self.watermark_id = self.canvas.create_text(
            self.widget_w // 2, 130, text=self.interest_rate, font=("Arial", 80, "bold"), fill="#1C2833", anchor="center", tags="watermark_btn"
        )
        self.canvas.tag_bind("watermark_btn", "<Button-1>", lambda e: self.open_interest_dialog())
        self.canvas.tag_bind("watermark_btn", "<Enter>", lambda e: self.canvas.config(cursor="hand2"))
        self.canvas.tag_bind("watermark_btn", "<Leave>", lambda e: self.canvas.config(cursor=""))

        # ปุ่มควบคุมด้านบน (ไม่มีพื้นหลังสีดำ โปร่งใส 100%)
        # ปุ่มย่อหน้าต่าง
        self.draw_text(self.widget_w - 19, 0, "−", ("Arial", 16, "bold"), "#F39C12", "min_btn") 
        self.canvas.tag_bind("min_btn", "<Button-1>", lambda e: self.hide_window())
        self.canvas.tag_bind("min_btn", "<Enter>", lambda e: self.canvas.config(cursor="hand2"))
        self.canvas.tag_bind("min_btn", "<Leave>", lambda e: self.canvas.config(cursor=""))

        # ปุ่มลาก
        self.draw_text(self.widget_w - 45, 2, "✣", ("Arial", 14), "#F39C12", "drag_btn") 
        self.canvas.tag_bind("drag_btn", "<Enter>", lambda e: self.canvas.config(cursor="fleur"))
        self.canvas.tag_bind("drag_btn", "<Leave>", lambda e: self.canvas.config(cursor=""))

        # ปุ่มเลือกจังหวัด
        self.draw_text(self.widget_w - 71, 3, "📍", ("Arial", 11), "#F1C40F", "prov_click")
        self.canvas.tag_bind("prov_click", "<Button-1>", lambda e: self.open_province_dialog())
        self.canvas.tag_bind("prov_click", "<Enter>", lambda e: self.canvas.config(cursor="hand2"))
        self.canvas.tag_bind("prov_click", "<Leave>", lambda e: self.canvas.config(cursor=""))

        # ปุ่มเปลี่ยนดอกเบี้ยเงินกู้ (Factor F) - ปรับขนาดและระดับให้เท่ากับปุ่มด้านข้าง
        self.draw_text(self.widget_w - 93, 3, "%", ("Arial", 10, "bold"), "#F1C40F", "interest_btn")
        self.canvas.tag_bind("interest_btn", "<Button-1>", lambda e: self.open_interest_dialog())
        self.canvas.tag_bind("interest_btn", "<Enter>", lambda e: self.canvas.config(cursor="hand2"))
        self.canvas.tag_bind("interest_btn", "<Leave>", lambda e: self.canvas.config(cursor=""))

        line_end_x = self.widget_w - 10

        # 1. น้ำมันดีเซล ปตท. (คลิกที่หัวข้อ/ชื่อจังหวัดเพื่อเปิดเลือกจังหวัด; คลิกตัวเลข/🔗 เข้าเว็บ ปตท.; คลิก 🖨️ พิมพ์ PDF)
        self.oil_title_id = self.draw_text(10, 20, f"⛽ ดีเซล ({self.current_province})", ("Tahoma", 9, "bold"), "#F1C40F", "prov_click")
        
        self.oil_price_id = self.draw_text(10, 38, "⏳ โหลด...", ("Tahoma", 10, "bold"), "#2ECC71", tag="oil_web_link")
        self.oil_link_icon_id = self.canvas.create_text(90, 45, text="🔗", font=("Segoe UI Emoji", 9), fill="#2ECC71", anchor="w", tags="oil_web_link")
        self.oil_print_icon_id = self.canvas.create_text(112, 45, text="🖨️", font=("Segoe UI Emoji", 9), fill="#5DADE2", anchor="w", tags="oil_print_btn")
        self._update_oil_display("⏳ โหลด...", "#E67E22")
        self.setup_oil_actions()
        self.oil_date_id = self.draw_text(10, 54, "กำลังดึงข้อมูล...", ("Tahoma", 8, "italic"), "#BDC3C7")
        self.canvas.create_line(10, 70, line_end_x, 70, fill="#34495E", dash=(2, 2))

        # 2. วัสดุก่อสร้าง (ส่วนกลาง & จังหวัดที่เลือก)
        self.draw_text(10, 78, "🧱 ราคาวัสดุก่อสร้างล่าสุด", ("Tahoma", 9, "bold"), "#F1C40F")
        self.tpso_central_id = self.draw_text(10, 96, "📍 กลาง: ⏳ โหลด... 🔗", ("Tahoma", 8, "bold"), "#E67E22", tag="c_link")
        self.setup_link("c_link", "https://index.tpso.go.th/construction-material-prices/prices-building-materials/10")
        
        # แยกส่วนชื่อจังหวัด (คลิกเปลี่ยนจังหวัด) กับค่าที่แสดง (คลิกเปิดเว็บ TPSO)
        self.tpso_prov_title_id = self.draw_text(10, 112, f"📍 {self.current_province}:", ("Tahoma", 8, "bold"), "#F1C40F", tag="prov_click")
        self.tpso_prov_val_id = self.draw_text(75, 112, "⏳ โหลด... 🔗", ("Tahoma", 8, "bold"), "#E67E22", tag="s_link")
        self.update_prov_link()
        self.canvas.create_line(10, 128, line_end_x, 128, fill="#34495E", dash=(2, 2))

        # 3. ราคาวัสดุ ทช (หัวข้อเปิด Folder ประจำเดือน, ข้อย่อยเปิดไฟล์ PDF ตรง)
        self.draw_text(10, 136, "🪨", ("Tahoma", 9), "#F1C40F")
        self.drr_title_id = self.draw_text(28, 136, "ราคาวัสดุ ทช สระบุรี", ("Tahoma", 9, "bold"), "#F1C40F", tag="drr_folder_link")
        self.drr_srb_id = self.draw_text(10, 154, "📍 ล่าสุด: ⏳ โหลด... 🔗", ("Tahoma", 8, "bold"), "#E67E22", tag="drr_pdf_link")
        self.setup_link("drr_folder_link", "https://drive.google.com/drive/folders/19A3eM8O7M_2rnttpS4XyAlsNcd7X9hWV")
        self.setup_link("drr_pdf_link", "https://drive.google.com/drive/folders/19A3eM8O7M_2rnttpS4XyAlsNcd7X9hWV")
        self.canvas.create_line(10, 170, line_end_x, 170, fill="#34495E", dash=(2, 2))

        # 4. ราคาแอสฟัลต์ล่าสุด (หัวข้อเปิดเว็บ ทช., ข้อย่อยเปิดไฟล์ PDF เดือนล่าสุด)
        self.draw_text(10, 178, "🛢️", ("Tahoma", 9), "#F1C40F")
        asphalt_web = "https://maintenance.drr.go.th/%E0%B8%81%E0%B8%A5%E0%B8%B8%E0%B9%88%E0%B8%A1%E0%B8%A7%E0%B8%B4%E0%B8%8A%E0%B8%B2%E0%B8%81%E0%B8%B2%E0%B8%A3%E0%B9%81%E0%B8%A5%E0%B8%B0%E0%B9%81%E0%B8%9C%E0%B8%99%E0%B8%87%E0%B8%B2%E0%B8%99"
        self.draw_text(28, 178, "ราคาแอสฟัลต์ล่าสุด", ("Tahoma", 9, "bold"), "#F1C40F", tag="asphalt_web_link")
        self.drr_asphalt_id = self.draw_text(10, 196, "📍 ล่าสุด: ⏳ โหลด... 🔗", ("Tahoma", 8, "bold"), "#E67E22", tag="asphalt_pdf_link")
        self.setup_link("asphalt_web_link", asphalt_web)
        self.setup_link("asphalt_pdf_link", asphalt_web)
        self.canvas.create_line(10, 212, line_end_x, 212, fill="#34495E", dash=(2, 2))

        # 5. ดัชนีค่า K
        self.draw_text(10, 220, "📈 ดัชนีค่า K", ("Tahoma", 9, "bold"), "#F1C40F")
        self.tpso_k_id = self.draw_text(10, 238, "📍 ล่าสุด: ⏳ โหลด... 🔗", ("Tahoma", 8, "bold"), "#E67E22", tag="k_link")
        self.setup_link("k_link", "https://index.tpso.go.th/escalation-factors/report-monthly")

    def update_prov_link(self):
        prov_code = self.provinces_map.get(self.current_province, "19")
        self.setup_link("s_link", f"https://index.tpso.go.th/construction-material-prices/prices-building-materials/{prov_code}")

    # --- กล่องโต้ตอบเลือกจังหวัด (รองรับแยกภูมิภาค, ค้นหาพยัญชนะ และจัดตำแหน่งไม่ให้ตกขอบ) ---
    def open_province_dialog(self, icon=None, item=None):
        self.root.after(0, self._create_province_dialog)

    def _create_province_dialog(self):
        if self.prov_dialog and self.prov_dialog.winfo_exists():
            self.prov_dialog.lift()
            self.prov_dialog.focus_force()
            return

        dialog = tk.Toplevel(self.root)
        self.prov_dialog = dialog
        dialog.title("เลือกจังหวัด")
        dialog_w, dialog_h = 320, 440
        dialog.resizable(False, False)
        dialog.configure(bg="#2C3E50")

        # คำนวณตำแหน่งอย่างชาญฉลาด โดยอ้างอิงพื้นที่ใช้งานจริง (ไม่ทับ Taskbar) และเผื่อความสูง Titlebar
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        work_left, work_top, work_right, work_bottom = 0, 0, screen_w, screen_h - 60
        try:
            class _RECT(ctypes.Structure):
                _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long), ("right", ctypes.c_long), ("bottom", ctypes.c_long)]
            class _MONITORINFO(ctypes.Structure):
                _fields_ = [("cbSize", ctypes.c_ulong), ("rcMonitor", _RECT), ("rcWork", _RECT), ("dwFlags", ctypes.c_ulong)]
            user32 = ctypes.windll.user32
            hmon = user32.MonitorFromWindow(self.root.winfo_id(), 2)
            mi = _MONITORINFO()
            mi.cbSize = ctypes.sizeof(_MONITORINFO)
            if user32.GetMonitorInfoW(hmon, ctypes.byref(mi)):
                work_left = mi.rcWork.left
                work_top = mi.rcWork.top
                work_right = mi.rcWork.right
                work_bottom = mi.rcWork.bottom
        except Exception:
            pass

        wx, wy = self.root.winfo_x(), self.root.winfo_y()
        titlebar_h = 48  # เผื่อความสูง Titlebar + ขอบหน้าต่างของ Windows

        # วางด้านซ้ายของ Widget ก่อน ถ้าพื้นที่ซ้ายไม่พอให้ไปวางด้านขวา
        new_x = wx - dialog_w - 15
        if new_x < work_left + 15:
            new_x = wx + self.widget_w + 15
            if new_x + dialog_w > work_right - 15:
                new_x = max(work_left + 15, work_right - dialog_w - 15)

        max_y = max(work_top + 15, work_bottom - dialog_h - titlebar_h - 10)
        new_y = wy
        if new_y > max_y:
            new_y = max_y
        if new_y < work_top + 15:
            new_y = work_top + 15

        dialog.geometry(f"{dialog_w}x{dialog_h}+{new_x}+{new_y}")

        # หัวข้อ
        tk.Label(dialog, text="📍 เลือกจังหวัดที่ต้องการตรวจสอบ", font=("Tahoma", 10, "bold"), bg="#2C3E50", fg="#F1C40F").pack(pady=(10, 4))

        # 1. แถบเลือกภูมิภาค
        reg_frame = tk.Frame(dialog, bg="#2C3E50")
        reg_frame.pack(fill="x", padx=15, pady=(2, 4))
        tk.Label(reg_frame, text="ภูมิภาค:", font=("Tahoma", 9), bg="#2C3E50", fg="#BDC3C7").pack(side="left")
        
        reg_names = list(REGIONS.keys())
        reg_combo = ttk.Combobox(reg_frame, values=reg_names, state="readonly", font=("Tahoma", 9), width=18)
        reg_combo.set("ทั้งหมด")
        reg_combo.pack(side="right", fill="x", expand=True, padx=(8, 0))

        # 2. ช่องค้นหาชื่อ/พยัญชนะ
        search_frame = tk.Frame(dialog, bg="#2C3E50")
        search_frame.pack(fill="x", padx=15, pady=(4, 6))
        
        search_var = tk.StringVar()
        search_entry = tk.Entry(search_frame, textvariable=search_var, font=("Tahoma", 10), bg="#34495E", fg="white", insertbackground="white", relief="flat")
        search_entry.pack(fill="x", ipady=4)

        search_hint = tk.Label(dialog, text="💡 พิมพ์ตัวอักษรเพื่อค้นหา หรือเลือกจากภูมิภาค", font=("Tahoma", 8), bg="#2C3E50", fg="#95A5A6")
        search_hint.pack(pady=(0, 4))

        # 3. Listbox แสดงรายชื่อจังหวัดพร้อม Scrollbar
        list_frame = tk.Frame(dialog, bg="#2C3E50")
        list_frame.pack(fill="both", expand=True, padx=15, pady=2)

        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")

        prov_listbox = tk.Listbox(
            list_frame,
            font=("Tahoma", 10),
            bg="#1C2833",
            fg="white",
            selectbackground="#27AE60",
            selectforeground="white",
            activestyle="none",
            relief="flat",
            yscrollcommand=scrollbar.set
        )
        prov_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=prov_listbox.yview)

        current_display_list = []

        def update_list(*args):
            nonlocal current_display_list
            selected_reg = reg_combo.get()
            query = search_var.get().strip()

            # กรองตามภูมิภาค
            if selected_reg == "ทั้งหมด" or selected_reg not in REGIONS or REGIONS[selected_reg] is None:
                candidates = sorted(list(self.provinces_map.keys()))
            else:
                candidates = [p for p in REGIONS[selected_reg] if p in self.provinces_map]

            # กรองตามคำค้นหา/พยัญชนะ (แสดงจังหวัดที่ขึ้นต้นด้วยคำค้นหาก่อน)
            if query:
                starts = [p for p in candidates if p.startswith(query)]
                contains = [p for p in candidates if query in p and not p.startswith(query)]
                candidates = starts + contains

            current_display_list = candidates
            prov_listbox.delete(0, tk.END)
            for p in current_display_list:
                prov_listbox.insert(tk.END, f"  {p}")

            # ไฮไลต์จังหวัดปัจจุบันหากมีอยู่ในลิสต์
            if self.current_province in current_display_list:
                idx = current_display_list.index(self.current_province)
                prov_listbox.selection_set(idx)
                prov_listbox.see(idx)
            elif current_display_list:
                prov_listbox.selection_set(0)

        reg_combo.bind("<<ComboboxSelected>>", update_list)
        search_var.trace_add("write", update_list)

        def on_confirm(event=None):
            sel = prov_listbox.curselection()
            if sel and sel[0] < len(current_display_list):
                chosen = current_display_list[sel[0]]
                if chosen != self.current_province:
                    self.set_province(chosen)
            dialog.destroy()
            self.prov_dialog = None

        prov_listbox.bind("<Double-Button-1>", on_confirm)
        prov_listbox.bind("<Return>", on_confirm)
        dialog.bind("<Return>", on_confirm)

        # กดปุ่มลูกศรลงจากช่องค้นหาเพื่อเลื่อนไปที่ Listbox ทันที
        def on_arrow_down(e):
            prov_listbox.focus_set()
            if not prov_listbox.curselection() and current_display_list:
                prov_listbox.selection_set(0)
        search_entry.bind("<Down>", on_arrow_down)

        # ปุ่มบันทึกและยกเลิก (pack side="bottom" ก่อน list_frame เพื่อไม่ให้ปุ่มตกขอบล่าง)
        btn_frame = tk.Frame(dialog, bg="#2C3E50")
        btn_frame.pack(side="bottom", fill="x", padx=15, pady=(8, 12), before=list_frame)

        btn_save = tk.Button(btn_frame, text="ตกลง", font=("Tahoma", 9, "bold"), bg="#27AE60", fg="white", width=9, relief="flat", command=on_confirm)
        btn_save.pack(side="left", padx=(0, 5))

        btn_cancel = tk.Button(btn_frame, text="ยกเลิก", font=("Tahoma", 9), bg="#7F8C8D", fg="white", width=9, relief="flat", command=lambda: (dialog.destroy(), setattr(self, 'prov_dialog', None)))
        btn_cancel.pack(side="left")

        dialog.protocol("WM_DELETE_WINDOW", lambda: (dialog.destroy(), setattr(self, 'prov_dialog', None)))

        # เริ่มต้นแสดงผลและโฟกัสที่ช่องค้นหา
        update_list()
        search_entry.focus_set()

    def set_province(self, new_prov):
        self.current_province = new_prov
        self.switching_province = True
        self.save_position()
        
        # ปรับแก้หัวข้อและลิงก์
        self.canvas.itemconfig(self.oil_title_id, text=f"⛽ ดีเซล ({self.current_province})")
        self.update_prov_ui_text("⏳ โหลด... 🔗", "#E67E22")
        self.update_prov_link()
        
        # ดึงข้อมูลรอบใหม่ทันที
        self.refresh_all_data()

    # --- Popup แจ้งเตือนเมื่อข้อมูลมีการเปลี่ยนแปลง ---
    def update_popup_position(self):
        if not self.update_popup or not self.update_popup.winfo_exists():
            return

        win_x = self.root.winfo_x()
        win_y = self.root.winfo_y()
        win_w = self.widget_w
        
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()

        new_x = win_x - self.popup_w - 10
        if new_x < 0:
            new_x = win_x + win_w + 10
            if new_x + self.popup_w > screen_w:
                new_x = screen_w - self.popup_w - 10
                
        new_y = win_y
        if new_y < 10:
            new_y = 10
        elif new_y + self.popup_h > screen_h - 50:
            new_y = max(10, screen_h - self.popup_h - 50)

        self.update_popup.geometry(f"{self.popup_w}x{self.popup_h}+{new_x}+{new_y}")

    def show_popup(self, changes, has_downloads=False, commit_state=None):
        if self.update_popup and self.update_popup.winfo_exists():
            self.update_popup.destroy() 

        self.update_popup = tk.Toplevel(self.root)
        self.update_popup.title("มีการอัปเดตข้อมูลใหม่")
        self.update_popup.configure(bg="#2C3E50")
        self.update_popup.resizable(False, False)

        self.popup_w = 320

        tk.Label(self.update_popup, text="📢 พบการเปลี่ยนแปลงข้อมูล:", font=("Tahoma", 10, "bold"), bg="#2C3E50", fg="#F1C40F", pady=10).pack()
        
        msg = "\n\n".join(changes)
        tk.Label(self.update_popup, text=msg, font=("Tahoma", 9), bg="#2C3E50", fg="white", justify="left", wraplength=280).pack(padx=20, pady=5)

        if has_downloads:
            self.download_status_label = tk.Label(
                self.update_popup,
                text="⬇️ กำลังดาวน์โหลดไฟล์ PDF เดือนใหม่...",
                font=("Tahoma", 8),
                bg="#2C3E50",
                fg="#F39C12",
                justify="left",
                wraplength=280,
            )
            self.download_status_label.pack(padx=20, pady=(6, 0))
            if commit_state is not None:
                commit_state["status_label"] = self.download_status_label
        else:
            self.download_status_label = None

        def on_close():
            if commit_state is not None:
                with commit_state["lock"]:
                    commit_state["acknowledged"] = True
                self._commit_acknowledged_state(commit_state)
            else:
                with self.data_lock:
                    for k, v in self.current_data.items():
                        self.last_data[k] = v
                    if isinstance(self.current_asphalt_meta, dict):
                        self.last_data["asphalt_meta"] = self.current_asphalt_meta.copy()
                    self.save_json_file(self.data_file, self.last_data)
            if self.update_popup:
                self.update_popup.destroy()
                self.update_popup = None
            self.download_status_label = None

        btn = tk.Button(self.update_popup, text="รับทราบ", font=("Tahoma", 9, "bold"), bg="#27AE60", fg="white", relief="flat", command=on_close)
        btn.pack(pady=15, ipadx=10, ipady=5)
        self.update_popup.protocol("WM_DELETE_WINDOW", on_close)

        self.update_popup.update_idletasks()
        screen_h = self.root.winfo_screenheight()
        self.popup_h = min(max(150, self.update_popup.winfo_reqheight() + 10), max(200, screen_h - 80))
        self.update_popup_position()

    # --- เมนูคลิกขวา (Context Menu) ---
    def get_autostart_path(self):
        appdata = os.environ.get("APPDATA") or os.path.join(os.path.expanduser("~"), "AppData", "Roaming")
        startup_dir = os.path.join(appdata, r"Microsoft\Windows\Start Menu\Programs\Startup")
        return os.path.join(startup_dir, "Sati_Material.vbs")

    def is_autostart_enabled(self):
        return os.path.exists(self.get_autostart_path())

    def _build_autostart_vbs(self):
        if getattr(sys, "frozen", False):
            exe_path = os.path.abspath(sys.executable)
            target_dir = os.path.dirname(exe_path)
            return f'''Set fso = CreateObject("Scripting.FileSystemObject")
Set wshShell = CreateObject("WScript.Shell")

targetDir = "{target_dir}"
exePath = "{exe_path}"

For i = 1 To 60
    If fso.FolderExists(targetDir) And fso.FileExists(exePath) Then
        Exit For
    End If
    WScript.Sleep 1000
Next

If fso.FileExists(exePath) Then
    wshShell.CurrentDirectory = targetDir
    wshShell.Run """" & exePath & """", 0, False
End If
'''
        current_dir = os.path.dirname(os.path.abspath(__file__))
        pyw_path = sys.executable.replace("python.exe", "pythonw.exe")
        return f'''Set fso = CreateObject("Scripting.FileSystemObject")
Set wshShell = CreateObject("WScript.Shell")

targetDir = "{current_dir}"
pywPath = "{pyw_path}"
scriptPath = targetDir & "\\Sati_Material_v2.py"

For i = 1 To 60
    If fso.FolderExists(targetDir) And fso.FileExists(scriptPath) Then
        Exit For
    End If
    WScript.Sleep 1000
Next

If fso.FileExists(scriptPath) Then
    wshShell.CurrentDirectory = targetDir
    wshShell.Run """" & pywPath & """ """ & scriptPath & """", 0, False
End If
'''

    def ensure_autostart(self):
        """บังคับให้โปรแกรมเปิดอัตโนมัติเมื่อเปิดเครื่องเสมอ (ใช้ UTF-16 BOM เพื่อรองรับชื่อผู้ใช้ภาษาไทย)"""
        vbs_path = self.get_autostart_path()
        vbs_content = self._build_autostart_vbs()
        try:
            os.makedirs(os.path.dirname(vbs_path), exist_ok=True)
            if os.path.exists(vbs_path):
                try:
                    with open(vbs_path, "r", encoding="utf-16") as f:
                        if f.read() == vbs_content:
                            return
                except UnicodeError:
                    pass
            with open(vbs_path, "w", encoding="utf-16") as f:
                f.write(vbs_content)
        except Exception:
            pass

    @staticmethod
    def _parse_version(ver_str):
        base = str(ver_str or "").split("-", 1)[0].split("+", 1)[0]
        nums = re.findall(r"\d+", base)
        return tuple(int(x) for x in nums[:4]) if nums else (0,)

    def _get_dialog_parent(self):
        try:
            if self.root and self.root.winfo_exists() and self.root.state() != "withdrawn":
                return self.root
        except Exception:
            pass
        return None

    @staticmethod
    def _urlopen_json_or_bytes(req, timeout=15):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except urllib.error.URLError as e:
            if not isinstance(getattr(e, "reason", None), ssl.SSLError):
                raise
            ctx = ssl._create_unverified_context()
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                return resp.read()
        except ssl.SSLError:
            ctx = ssl._create_unverified_context()
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                return resp.read()

    @staticmethod
    def _cleanup_old_temp_installers():
        import tempfile, glob
        pattern = os.path.join(tempfile.gettempdir(), "Sati_Material_Setup_*.exe")
        for p in glob.glob(pattern):
            try:
                os.remove(p)
            except Exception:
                pass

    def _release_mutex(self):
        mutex = getattr(self, "_lock_mutex", None)
        if mutex and sys.platform == "win32":
            self._lock_mutex = None
            try:
                ctypes.windll.kernel32.CloseHandle(mutex)
            except Exception:
                pass

    def check_app_update(self, manual=False):
        """ตรวจสอบและอัปเดตโปรแกรมอัตโนมัติจาก GitHub Releases"""
        if self._updating_app:
            return
        self._cleanup_old_temp_installers()
        api_url = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"
        headers = {"User-Agent": f"SatiMaterial/{APP_VERSION}", "Accept": "application/vnd.github+json"}
        try:
            req = urllib.request.Request(api_url, headers=headers)
            release = json.loads(self._urlopen_json_or_bytes(req, timeout=12).decode("utf-8"))
        except Exception as e:
            if manual:
                self.root.after(0, lambda err=e: messagebox.showwarning("ตรวจสอบอัปเดต", f"ไม่สามารถเชื่อมต่อ GitHub ได้:\n{err}", parent=self._get_dialog_parent()))
            return

        latest_tag = release.get("tag_name") or ""
        if self._parse_version(latest_tag) <= self._parse_version(APP_VERSION):
            if manual:
                self.root.after(0, lambda: messagebox.showinfo("ตรวจสอบอัปเดต", f"คุณใช้งานเวอร์ชันล่าสุดแล้ว (v{APP_VERSION})", parent=self._get_dialog_parent()))
            return

        assets = release.get("assets") or []
        installer_asset = None
        for asset in assets:
            name = (asset.get("name") or "").lower()
            if name.endswith(".exe") and ("setup" in name or "install" in name):
                installer_asset = asset
                break
        if not installer_asset:
            for asset in assets:
                if (asset.get("name") or "").lower().endswith(".exe"):
                    installer_asset = asset
                    break

        if not installer_asset or not installer_asset.get("browser_download_url"):
            if manual:
                self.root.after(0, lambda t=latest_tag: messagebox.showinfo("พบเวอร์ชันใหม่", f"พบเวอร์ชันใหม่ {t} แต่ยังไม่พบไฟล์ติดตั้ง (.exe)", parent=self._get_dialog_parent()))
            return

        if not getattr(sys, "frozen", False):
            if manual:
                self.root.after(0, lambda t=latest_tag: messagebox.showinfo("พบเวอร์ชันใหม่", f"พบเวอร์ชันใหม่ {t} (โหมดรันจากซอร์สโค้ด จะไม่อัปเดตทับอัตโนมัติ)", parent=self._get_dialog_parent()))
            return

        self._updating_app = True
        try:
            dl_url = installer_asset["browser_download_url"]
            dl_req = urllib.request.Request(dl_url, headers={"User-Agent": f"SatiMaterial/{APP_VERSION}"})
            exe_data = self._urlopen_json_or_bytes(dl_req, timeout=120)

            if not exe_data or not exe_data.startswith(b"MZ"):
                raise ValueError("Downloaded installer is not a valid Windows executable")

            import tempfile
            safe_tag = re.sub(r"[^0-9A-Za-z._-]+", "_", latest_tag)
            installer_path = os.path.join(tempfile.gettempdir(), f"Sati_Material_Setup_{safe_tag}_{int(time.time())}.exe")
            with open(installer_path, "wb") as f:
                f.write(exe_data)

            self._release_mutex()
            subprocess.Popen(
                [
                    installer_path,
                    "/VERYSILENT",
                    "/SUPPRESSMSGBOXES",
                    "/NORESTART",
                    "/CLOSEAPPLICATIONS",
                    "/FORCECLOSEAPPLICATIONS",
                ],
                close_fds=True,
            )
            self.quit_program(self.tray_icon, None)
        except Exception as e:
            self._updating_app = False
            if manual:
                self.root.after(0, lambda err=e: messagebox.showerror("อัปเดตล้มเหลว", f"ไม่สามารถอัปเดตโปรแกรมได้:\n{err}", parent=self._get_dialog_parent()))

    def toggle_autostart(self, icon=None, item=None):
        self.ensure_autostart()

    # --- จัดการอัตราดอกเบี้ยเงินกู้ (Factor F) ---
    def open_interest_dialog(self, icon=None, item=None):
        self.root.after(0, self._create_interest_dialog)

    def _create_interest_dialog(self):
        from tkinter import simpledialog
        new_val = simpledialog.askstring(
            "อัตราดอกเบี้ยเงินกู้ (Factor F)",
            "กำหนดอัตราดอกเบี้ยเงินกู้สำหรับ Factor F (เช่น 5%, 6%, 7%):",
            initialvalue=self.interest_rate,
            parent=self.root
        )
        if new_val is not None:
            new_val = new_val.strip()
            if new_val:
                if not new_val.endswith("%") and new_val.replace(".", "", 1).isdigit():
                    new_val += "%"
                self.interest_rate = new_val
                self.canvas.itemconfig(self.watermark_id, text=self.interest_rate)
                self.save_position()

    def show_context_menu(self, event):
        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(label=f"📍 เลือกจังหวัด (ปัจจุบัน: {self.current_province})", command=self.open_province_dialog)
        menu.add_command(label=f"🖨️ พิมพ์/บันทึก PDF น้ำมัน ปตท. ({self.current_province})", command=self.open_pttor_printable_pdf)
        menu.add_command(label="🌐 เปิดเว็บราคาน้ำมัน ปตท. (pttor.com)", command=lambda: webbrowser.open(self.PTTOR_NEWS_URL))
        menu.add_command(label=f"💰 กำหนดดอกเบี้ย Factor F (ปัจจุบัน: {self.interest_rate})", command=self.open_interest_dialog)
        menu.add_command(label="🔄 รีเฟรชข้อมูลเดี๋ยวนี้", command=self.refresh_all_data)
        menu.add_command(label=f"⬆️ ตรวจสอบอัปเดตโปรแกรม (v{APP_VERSION})", command=lambda: threading.Thread(target=self.check_app_update, args=(True,), daemon=True).start())
        menu.add_separator()
        menu.add_command(
            label="✓ เริ่มทำงานอัตโนมัติเมื่อเปิดเครื่อง (บังคับ)",
            state="disabled"
        )
        menu.add_separator()
        menu.add_command(label="➖ ซ่อนหน้าต่าง", command=self.hide_window)
        menu.add_command(label="❌ ปิดโปรแกรมถาวร", command=lambda: self.quit_program(self.tray_icon, None))
        menu.tk_popup(event.x_root, event.y_root)

    # --- การควบคุม System Tray & ปิดโปรแกรมแบบ Clean ---
    def hide_window(self):
        self.root.withdraw() 
        
    def show_window(self, icon=None, item=None):
        self.root.after(0, lambda: (self.root.deiconify(), self.root.lift(), self.root.focus_force())) 
    
    def quit_program(self, icon=None, item=None):
        if self._closing:
            return
        self._closing = True
        self._release_mutex()

        def _cleanup_and_exit():
            self.cancel_timers()
            try:
                if icon:
                    icon.stop()
            except Exception:
                pass

            with self.data_lock:
                dl_threads = list(self.active_download_threads)
            for t in dl_threads:
                try:
                    t.join(timeout=2.0)
                except Exception:
                    pass

            with self.drivers_lock:
                for d in list(self.active_drivers):
                    try:
                        d.quit()
                    except Exception:
                        pass
                self.active_drivers.clear()

            try:
                self.root.destroy()
            except Exception:
                pass
            os._exit(0)

        if threading.current_thread() is threading.main_thread():
            _cleanup_and_exit()
        else:
            try:
                self.root.after(0, _cleanup_and_exit)
            except Exception:
                self._release_mutex()
                os._exit(0)

    def create_icon_image(self):
        ico_path = get_resource_path("price.ico")
        if os.path.exists(ico_path):
            try:
                img = Image.open(ico_path)
                return img.convert('RGBA')
            except Exception:
                pass
        image = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        draw.rectangle([8, 16, 56, 48], fill="#D35400", outline="#2C3E50", width=2)
        draw.line([8, 32, 56, 32], fill="#2C3E50", width=2)
        draw.line([32, 16, 32, 32], fill="#2C3E50", width=2)
        draw.line([20, 32, 20, 48], fill="#2C3E50", width=2)
        draw.line([44, 32, 44, 48], fill="#2C3E50", width=2)
        return image

    def setup_tray(self):
        menu = pystray.Menu(
            item('แสดงหน้าต่าง', self.show_window, default=True),
            item('เลือกจังหวัด', lambda icon, item: self.root.after(0, self.open_province_dialog)),
            item('พิมพ์ PDF น้ำมัน ปตท.', lambda icon, item: self.root.after(0, self.open_pttor_printable_pdf)),
            item('รีเฟรชข้อมูล', lambda icon, item: self.root.after(0, self.refresh_all_data)),
            item(f'ตรวจสอบอัปเดต (v{APP_VERSION})', lambda icon, item: threading.Thread(target=self.check_app_update, args=(True,), daemon=True).start()),
            item('✓ เริ่มอัตโนมัติเมื่อเปิดเครื่อง (บังคับ)', lambda icon, item: None, enabled=False),
            item('ปิดโปรแกรมถาวร', lambda icon, item: self.quit_program(icon, item))
        )
        self.tray_icon = pystray.Icon("SmartWidget", self.create_icon_image(), "ราคากลางวัสดุ", menu)
        self.tray_icon.run()

    # --- การลากย้ายหน้าต่าง ---
    def start_move(self, e):
        self.x, self.y = e.x, e.y
        
    def do_move(self, e): 
        self.root.geometry(f"+{self.root.winfo_x() + (e.x-self.x)}+{self.root.winfo_y() + (e.y-self.y)}")
        self.update_popup_position()
        
    def stop_move(self, e):
        self.save_position()

# --- ตรวจสอบ Single Instance ผ่าน Windows Named Mutex (แก้ปัญหา Port ซ้ำ 100%) ---
def setup_single_instance():
    if sys.platform != "win32":
        return None
    try:
        mutex_name = "Global\\Sati_Material_Widget_Mutex_v2"
        kernel32 = ctypes.windll.kernel32
        max_attempts = 12 if "--relaunch" in sys.argv else 1
        for attempt in range(max_attempts):
            mutex = kernel32.CreateMutexW(None, False, mutex_name)
            last_error = kernel32.GetLastError()
            # 183 = ERROR_ALREADY_EXISTS (มีโปรแกรมกำลังเปิดทำงานอยู่แล้ว)
            if last_error == 183:
                if mutex:
                    kernel32.CloseHandle(mutex)
                if attempt + 1 < max_attempts:
                    time.sleep(0.5)
                    continue
                sys.exit(0)
            return mutex
        return None
    except Exception:
        return None

if __name__ == "__main__":
    if sys.platform == "win32":
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("SatiMaterial.App.v2")
        except Exception:
            pass
    lock_mutex = setup_single_instance()
    root = tk.Tk()
    app = SmartDashboardWidget(root)
    app._lock_mutex = lock_mutex
    root.mainloop()
