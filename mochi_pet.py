import sys
import os
import json
import math
import time
import random
import ctypes
from ctypes import wintypes
from PyQt6.QtCore import Qt, QTimer, QPoint, QPointF, QRect, QRectF
from PyQt6.QtGui import (
    QPainter, QColor, QPen, QBrush, QPainterPath, QRadialGradient,
    QFont, QIcon, QPixmap, QCursor
)
from PyQt6.QtWidgets import (
    QApplication, QWidget, QMenu, QSystemTrayIcon, QDialog, QVBoxLayout,
    QHBoxLayout, QLabel, QComboBox, QSlider, QCheckBox, QPushButton,
    QColorDialog, QTabWidget, QGridLayout, QGroupBox, QSpinBox, QMessageBox,
    QFrame, QScrollArea
)

IS_WINDOWS = sys.platform.startswith("win")
if IS_WINDOWS:
    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32
    import winreg
    try:
        import winsound
    except Exception:
        winsound = None
else:
    user32 = None
    kernel32 = None
    winreg = None
    winsound = None

APP_NAME = "MochiDesktopPet"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SOUNDS_DIR = os.path.join(BASE_DIR, "sounds")
CONFIG_FILE = os.path.join(BASE_DIR, "mochi_config.json")

DEFAULT_CONFIG = {
    "lang": "en",
    "tint": "#FFD8BE",
    "size": 144,
    "opacity": 0.96,
    "model_n": 2.2,
    "model_preset": "animal_soft",
    "animal_species": "mochi_original",
    "accessory": "none",
    "auto_roam": True,
    "track_cursor": True,
    "random_tricks": True,
    "trick_interval_sec": 15,
    "smart_dodge": True,
    "dodge_distance": 185,
    "idle_return_sec": 12,
    "activity_reactions": True,
    "scroll_dizzy": True,
    "typing_beat": True,
    "file_chomp": True,
    "right_hold_chomp": True,
    "right_hold_sec": 1.0,
    "sounds_enabled": True,
    "autostart": False,
    "pos_x": None,
    "pos_y": None,
}

STATES = [
    "idle", "working", "thinking", "searching", "approval", "question",
    "error", "finished", "rate_limit", "sleeping", "dizzy", "greeting",
    "love", "surprised", "proud", "wink", "yawn", "annoyed", "upload",
    "dancing", "slap", "curious", "sneaky", "sparkle", "hype", "focus",
    "watching", "puzzled", "cheering", "hungry_file"
]

# Free-time tricks (when idle/free, separate from active-app reactions)
FREE_TRICKS = [
    "dancing", "wink", "greeting", "love", "question", "proud",
    "surprised", "yawn", "curious", "sneaky", "sparkle", "hype", "cheering"
]

# Active work / watching / thinking behaviors when user is actively working
WORK_REACTIONS = [
    "working", "thinking", "searching", "watching", "puzzled", "focus", "approval", "cheering"
]

STATE_SOUNDS = {
    "greeting": "chirp.wav",
    "finished": "happy.wav",
    "approval": "happy.wav",
    "cheering": "happy.wav",
    "love": "love.wav",
    "dizzy": "dizzy.wav",
    "surprised": "pop.wav",
    "error": "error.wav",
    "sleeping": "sleep.wav",
    "wink": "wink.wav",
    "upload": "upload.wav",
    "dancing": "dance.wav",
    "annoyed": "bonk.wav",
    "slap": "bonk.wav",
    "question": "curious.wav",
    "curious": "curious.wav",
    "puzzled": "curious.wav",
    "watching": "note_blip.wav",
    "sneaky": "sneaky.wav",
    "sparkle": "sparkle.wav",
    "hype": "hype.wav",
    "yawn": "yawn.wav",
    "proud": "happy.wav",
    "focus": "focus.wav",
    "hungry_file": "chomp.wav",
}

ACCESSORIES = [
    "none", "beanie", "santa_hat", "party_hat", "crown", "witch_hat",
    "sunglasses", "glasses", "scarf", "pumpkin", "bee"
]

MODEL_PRESETS = {
    "mochi_original": ("Mochi Original Soft (n=2.2)", 2.2),
    "round_puff": ("Round Puff (n=2.0)", 2.0),
    "chubby_box": ("Chubby Box (n=3.4)", 3.4),
    "upload_box": ("Upload Capsule (n=5.2)", 5.2),
}

ANIMAL_MODELS = {
    "mochi_original": {
        "en": "Mochi Original",
        "uz": "Mochi Original",
        "ru": "Моти Оригинал",
        "default_tint": "#FFD8BE",
        "n": 2.2,
        "dodge_mult": 1.15,
        "roam_mult": 1.0,
        "trick_mult": 1.10,
        "desc_en": "Classic soft Mochi companion with smooth motion and expressive reactions.",
        "desc_uz": "Klassik yumshoq Mochi modeli: silliq harakat va tabiiy reaksiyalar.",
        "desc_ru": "Классическая мягкая модель Моти с плавными движениями и эмоциями.",
    },
    "bunny": {
        "en": "Bunny",
        "uz": "Quyoncha",
        "ru": "Кролик",
        "default_tint": "#FFD8BE",
        "n": 2.1,
        "dodge_mult": 1.25,
        "roam_mult": 1.10,
        "trick_mult": 1.15,
        "desc_en": "Long-eared bunny that hops aside nimbly when your cursor approaches.",
        "desc_uz": "Uzun quloqli quyoncha: kursor yaqinlashganda chaqqon chetga o'tadi.",
        "desc_ru": "Длинноухий кролик, который живо отпрыгивает при приближении курсора.",
    },
    "cat": {
        "en": "Kitty",
        "uz": "Mushukcha",
        "ru": "Котик",
        "default_tint": "#E2E8F0",
        "n": 2.2,
        "dodge_mult": 1.40,
        "roam_mult": 1.25,
        "trick_mult": 1.25,
        "desc_en": "Agile kitty with whiskers that slips cleanly aside while you work.",
        "desc_uz": "Mo'ylovli chaqqon mushukcha: ish vaqtida tez chetga siljiydi.",
        "desc_ru": "Гибкий котик с усами, который аккуратно уходит в сторону во время работы.",
    },
    "bear": {
        "en": "Teddy Bear",
        "uz": "Ayiqcha",
        "ru": "Мишка",
        "default_tint": "#FDE68A",
        "n": 2.0,
        "dodge_mult": 1.00,
        "roam_mult": 0.85,
        "trick_mult": 0.95,
        "desc_en": "Calm round-eared bear with gentle pacing and cozy expressions.",
        "desc_uz": "Dumaloq quloqli sokin ayiqcha: mayin harakatlanadi va kuzatib boradi.",
        "desc_ru": "Спокойный мишка с круглыми ушками и плавным поведением.",
    },
    "fox": {
        "en": "Fox",
        "uz": "Tulki",
        "ru": "Лисёнок",
        "default_tint": "#FDBA74",
        "n": 2.3,
        "dodge_mult": 1.30,
        "roam_mult": 1.35,
        "trick_mult": 1.45,
        "desc_en": "Playful fox with tail wagging and frequent free-time tricks.",
        "desc_uz": "Dumi hilpiraydigan quvnoq tulki: ko'proq qiliqlar va harakatlar qiladi.",
        "desc_ru": "Озорной лисёнок с подвижным хвостиком и частыми трюками.",
    },
    "frog": {
        "en": "Froggy",
        "uz": "Qurbaqacha",
        "ru": "Лягушонок",
        "default_tint": "#BBF7D0",
        "n": 2.05,
        "dodge_mult": 1.25,
        "roam_mult": 1.20,
        "trick_mult": 1.30,
        "desc_en": "Cheerful froggy with prominent eyes and lively reactions.",
        "desc_uz": "Katta ko'zli sho'x qurbaqacha: quvnoq va tezkor reaksiyalar bildiradi.",
        "desc_ru": "Весёлый лягушонок с выразительными глазами и живыми реакциями.",
    },
}

COLOR_SWATCHES = [
    ("Mochi Peach", "#FFD8BE"),
    ("Sky Puff", "#C9E4FF"),
    ("Sakura Pink", "#FFD6E7"),
    ("Mint Frog", "#BBF7D0"),
    ("Honey Bear", "#FDE68A"),
    ("Fox Amber", "#FDBA74"),
    ("Lavender", "#E4D4FF"),
    ("Slate Cat", "#475569"),
]

WIN11_STYLE = """
QDialog {
    background-color: #F3F4F6;
    color: #0F172A;
    font-family: 'Segoe UI Variable', 'Segoe UI', sans-serif;
    font-size: 13px;
}
QTabWidget::pane {
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    background: #FFFFFF;
    padding: 6px;
}
QTabBar::tab {
    background: transparent;
    color: #475569;
    padding: 8px 13px;
    margin-right: 4px;
    border-radius: 8px;
    font-weight: 600;
}
QTabBar::tab:selected {
    background: #FFFFFF;
    color: #0067C0;
    border: 1px solid #CBD5E1;
}
QTabBar::tab:hover:!selected {
    background: #E2E8F0;
    color: #0F172A;
}
QScrollArea {
    border: none;
    background: transparent;
}
QScrollBar:vertical {
    background: #F1F5F9;
    width: 10px;
    margin: 2px;
    border-radius: 5px;
}
QScrollBar::handle:vertical {
    background: #CBD5E1;
    min-height: 28px;
    border-radius: 5px;
}
QScrollBar::handle:vertical:hover {
    background: #94A3B8;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
QGroupBox {
    font-weight: 600;
    color: #1E293B;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    margin-top: 12px;
    padding: 14px 12px 12px 12px;
    background: #F8FAFC;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
    color: #334155;
}
QPushButton {
    background-color: #FFFFFF;
    color: #0F172A;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    padding: 7px 14px;
    font-weight: 600;
}
QPushButton:hover {
    background-color: #F1F5F9;
    border-color: #94A3B8;
}
QPushButton:pressed {
    background-color: #E2E8F0;
}
QPushButton#PrimaryBtn {
    background-color: #0067C0;
    color: #FFFFFF;
    border: 1px solid #005A9E;
}
QPushButton#PrimaryBtn:hover {
    background-color: #005A9E;
}
QComboBox {
    background-color: #FFFFFF;
    color: #0F172A;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    padding: 6px 12px;
    min-height: 24px;
}
QComboBox:hover {
    border-color: #0067C0;
    background-color: #F8FAFC;
}
QComboBox::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 26px;
    border-left: 1px solid #E2E8F0;
    border-top-right-radius: 8px;
    border-bottom-right-radius: 8px;
    background: #F8FAFC;
}
QComboBox QAbstractItemView {
    background-color: #FFFFFF;
    color: #0F172A;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    selection-background-color: #EBF5FF;
    selection-color: #0067C0;
    outline: none;
    padding: 4px;
}
QSpinBox {
    background-color: #FFFFFF;
    color: #0F172A;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    padding: 5px 10px;
    min-height: 24px;
}
QSpinBox:hover {
    border-color: #0067C0;
}
QCheckBox {
    spacing: 10px;
    color: #1E293B;
    padding: 4px 2px;
}
QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border-radius: 5px;
    border: 1.5px solid #94A3B8;
    background-color: #FFFFFF;
}
QCheckBox::indicator:hover {
    border-color: #0067C0;
    background-color: #F0F9FF;
}
QCheckBox::indicator:checked {
    border: 1.5px solid #0067C0;
    background-color: #0067C0;
}
QSlider {
    min-height: 22px;
}
QSlider::groove:horizontal {
    height: 5px;
    background: #E2E8F0;
    border-radius: 2px;
}
QSlider::sub-page:horizontal {
    background: #0067C0;
    border-radius: 2px;
}
QSlider::handle:horizontal {
    background: #0067C0;
    border: 3px solid #FFFFFF;
    width: 16px;
    height: 16px;
    margin: -7px 0;
    border-radius: 10px;
}
"""

TRANSLATIONS = {
    "en": {
        "settings_title": "Settings",
        "subtitle": "Windows Desktop Pet • Full Edition",
        "tab_look": "Appearance",
        "tab_behavior": "Behavior",
        "tab_states": "Emotions",
        "tab_system": "System",
        "tab_guide": "Guide",
        "tab_about": "About Us",
        "grp_animal": "Character Model",
        "grp_model": "Body Shape",
        "grp_acc": "Accessory",
        "grp_color": "Color Theme",
        "grp_size": "Size & Opacity",
        "btn_custom_color": "Custom Color...",
        "lbl_size": "Size: {v} px",
        "lbl_opacity": "Opacity: {v}%",
        "chk_roam": "Roam across all monitors",
        "chk_cursor": "Eyes track cursor",
        "chk_tricks": "Free-time tricks when idle",
        "chk_smart_dodge": "Smart dodge from cursor & work area",
        "chk_activity": "Watch active apps & react with emotions",
        "chk_scroll_dizzy": "Dizzy reaction on scroll",
        "chk_typing_beat": "Typing rhythm bounce",
        "chk_file_chomp": "Open mouth & chase dragged file/item",
        "chk_right_hold_chomp": "Open mouth when right-click is held > 1s",
        "chk_sounds": "Pet sound effects",
        "lbl_trick_int": "Free-time trick interval (sec):",
        "lbl_idle_ret": "Return to free roam after idle (sec):",
        "lbl_dodge_dist": "Dodge distance: {v} px",
        "grp_lang": "Language",
        "grp_autostart": "Windows Startup",
        "chk_autostart": "Start automatically with Windows",
        "btn_save_close": "Save & Close",
        "menu_settings": "Settings",
        "menu_trick": "Free Trick",
        "menu_dance": "Dance",
        "menu_states": "Emotions",
        "menu_acc": "Accessories",
        "menu_sleep": "Sleep / Wake",
        "menu_sound_toggle": "Toggle Sounds",
        "menu_quit": "Quit",
        "color_pick_title": "Choose Color",
        "autostart_err": "Failed to update Windows startup: ",
        "guide_text": (
            "<h3>User Guide</h3>"
            "<p><b>1. Smart Dodge:</b> Moves smoothly aside when your cursor approaches while you work, and resumes smart roaming after idle timeout.</p>"
            "<p><b>2. File Drag Chomp:</b> Dragging a file or item with the left mouse button makes the pet open its mouth and chase the dragged item; right-clicking and holding for over 1 second also opens its mouth.</p>"
            "<p><b>3. Active Work &amp; Emotions:</b> Reacts to active apps and cycles through work/watching/thinking emotions during active sessions.</p>"
            "<p><b>4. Expressive Motifs &amp; Models:</b> Includes Mochi Original, Bunny, Kitty, Teddy Bear, Fox, and Froggy, each with custom emotion motifs and accessories.</p>"
        ),
        "about_text": (
            "<h3>About Us</h3>"
            "<p><b>Mochi Desktop Pet</b> is a lightweight, customizable Windows companion built with Python and PyQt6.</p>"
            "<p><i>Full Edition • Open Source Ready</i></p>"
        ),
    },
    "uz": {
        "settings_title": "Sozlamalar",
        "subtitle": "Windows Ish Stoli Hayvonchasi • To'liq Versiya",
        "tab_look": "Ko'rinish",
        "tab_behavior": "Harakat",
        "tab_states": "Emotsiyalar",
        "tab_system": "Tizim",
        "tab_guide": "Qo'llanma",
        "tab_about": "Biz haqimizda",
        "grp_animal": "Hayvon va Mochi Modeli",
        "grp_model": "Tana Shakli",
        "grp_acc": "Aksessuar",
        "grp_color": "Rang",
        "grp_size": "O'lcham va Shaffoflik",
        "btn_custom_color": "Boshqa rang tanlash...",
        "lbl_size": "O'lcham: {v} px",
        "lbl_opacity": "Shaffoflik: {v}%",
        "chk_roam": "Barcha monitorlarda erkin yurish",
        "chk_cursor": "Ko'zlar sichqonchani kuzatsin",
        "chk_tricks": "Bo'sh paytda qiliqlar qilsin",
        "chk_smart_dodge": "Ish joyidan chetga qochsin",
        "chk_activity": "Faol oynalarni kuzatib emotsiya bildirsin",
        "chk_scroll_dizzy": "Skroll qilganda bosh aylanishi",
        "chk_typing_beat": "Yozish ritmida harakatlansin",
        "chk_file_chomp": "Fayl yoki element sudralganda og'zini ochib quvsin",
        "chk_right_hold_chomp": "Sichqonchani o'ng tugmasi 1s+ bosib turilsa og'zini ochsin",
        "chk_sounds": "Hayvon ovozlari",
        "lbl_trick_int": "Bo'sh vaqt qiliqlari intervali (soniya):",
        "lbl_idle_ret": "Harakatsiz qolganda erkin yurishga qaytish (soniya):",
        "lbl_dodge_dist": "Chetga qochish masofasi: {v} px",
        "grp_lang": "Til",
        "grp_autostart": "Windows Avtozapuski",
        "chk_autostart": "Windows yonganda avtomatik ishga tushsin",
        "btn_save_close": "Saqlash va yopish",
        "menu_settings": "Sozlamalar",
        "menu_trick": "Bo'sh vaqt qiligi",
        "menu_dance": "Raqs",
        "menu_states": "Emotsiyalar",
        "menu_acc": "Aksessuarlar",
        "menu_sleep": "Uxlash / Uyg'onish",
        "menu_sound_toggle": "Ovozlar",
        "menu_quit": "Chiqish",
        "color_pick_title": "Rang tanlash",
        "autostart_err": "Avtozapuskni yangilashda xatolik: ",
        "guide_text": (
            "<h3>Foydalanish Qo'llanmasi</h3>"
            "<p><b>1. Aqlli chetga o'tish:</b> Kursor yaqinlashganda xavfsiz tomonga siljiydi; harakatsiz vaqtdan so'ng erkin sayrni davom ettiradi.</p>"
            "<p><b>2. Fayl sudraganda og'iz ochish:</b> Chap tugma bilan fayl sudralganda og'zini ochib quvadi; o'ng tugma 1 soniyadan oshiq bosib turilsa ham og'zini ochadi.</p>"
            "<p><b>3. Faol rejim emotsiyalari:</b> Ish jarayoni va oynalarga qarab turli emotsiyalar ko'rsatadi.</p>"
            "<p><b>4. Modellar va aksessuarlar:</b> Mochi Original, Quyoncha, Mushukcha, Ayiqcha, Tulki va Qurbaqacha modellarini tanlash mumkin.</p>"
        ),
        "about_text": (
            "<h3>Biz Haqimizda</h3>"
            "<p><b>Mochi Desktop Pet</b> — Windows uchun Python va PyQt6 asosida yaratilgan interaktiv ish stoli hamrohi.</p>"
            "<p><i>To'liq Versiya</i></p>"
        ),
    },
    "ru": {
        "settings_title": "Настройки",
        "subtitle": "Питомец рабочего стола Windows • Полная версия",
        "tab_look": "Внешний вид",
        "tab_behavior": "Поведение",
        "tab_states": "Эмоции",
        "tab_system": "Система",
        "tab_guide": "Инструкция",
        "tab_about": "О нас",
        "grp_animal": "Модель персонажа",
        "grp_model": "Форма тела",
        "grp_acc": "Аксессуар",
        "grp_color": "Цвет",
        "grp_size": "Размер и прозрачность",
        "btn_custom_color": "Выбрать другой цвет...",
        "lbl_size": "Размер: {v} px",
        "lbl_opacity": "Прозрачность: {v}%",
        "chk_roam": "Свободно гулять по всем мониторам",
        "chk_cursor": "Глаза следят за курсором",
        "chk_tricks": "Трюки в свободное время",
        "chk_smart_dodge": "Уходить в сторону от курсора и зоны работы",
        "chk_activity": "Реагировать на активные окна и работу",
        "chk_scroll_dizzy": "Головокружение при прокрутке",
        "chk_typing_beat": "Покачиваться в такт набору текста",
        "chk_file_chomp": "Открывать рот и бежать за перетаскиваемым объектом",
        "chk_right_hold_chomp": "Открывать рот при удержании правой кнопки дольше 1 сек",
        "chk_sounds": "Звуки питомца",
        "lbl_trick_int": "Интервал трюков в свободное время (сек):",
        "lbl_idle_ret": "Возврат к прогулке при простое (сек):",
        "lbl_dodge_dist": "Дистанция ухода: {v} px",
        "grp_lang": "Язык",
        "grp_autostart": "Автозапуск Windows",
        "chk_autostart": "Запускать автоматически при входе в Windows",
        "btn_save_close": "Сохранить и закрыть",
        "menu_settings": "Настройки",
        "menu_trick": "Трюк",
        "menu_dance": "Танец",
        "menu_states": "Эмоции",
        "menu_acc": "Аксессуары",
        "menu_sleep": "Сон / Пробуждение",
        "menu_sound_toggle": "Звуки",
        "menu_quit": "Выход",
        "color_pick_title": "Выбор цвета",
        "autostart_err": "Ошибка настройки автозапуска: ",
        "guide_text": (
            "<h3>Руководство пользователя</h3>"
            "<p><b>1. Уход от курсора:</b> Питомец отходит в сторону при приближении курсора во время работы.</p>"
            "<p><b>2. Перетаскивание и удержание ПКМ:</b> При перетаскивании левой кнопкой открывает рот и следует за объектом; при удержании правой кнопки дольше 1 сек также открывает рот.</p>"
            "<p><b>3. Реакции на работу:</b> Меняет эмоции в зависимости от активности и открытых окон.</p>"
            "<p><b>4. Модели и аксессуары:</b> Доступны Моти Оригинал, Кролик, Котик, Мишка, Лисёнок и Лягушонок.</p>"
        ),
        "about_text": (
            "<h3>О нас</h3>"
            "<p><b>Mochi Desktop Pet</b> — интерактивный питомец для рабочего стола Windows на базе Python и PyQt6.</p>"
            "<p><i>Полная версия</i></p>"
        ),
    },
}

def tr(lang, key, **kwargs):
    text = TRANSLATIONS.get(lang, TRANSLATIONS["uz"]).get(key, key)
    return text.format(**kwargs) if kwargs else text


def load_config():
    cfg = DEFAULT_CONFIG.copy()
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                cfg.update(data)
        except Exception:
            pass
    return cfg


def save_config(cfg):
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2, ensure_ascii=False)
    except Exception:
        pass


def play_pet_sound(filename, enabled=True):
    if not enabled or not filename:
        return
    path = os.path.join(SOUNDS_DIR, filename)
    if not os.path.exists(path):
        return
    if IS_WINDOWS and winsound is not None:
        try:
            winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
        except Exception:
            pass


def make_app_icon(tint_hex="#FFD8BE", model_n=2.2, species="mochi_original", accessory="none"):
    pix = QPixmap(128, 128)
    pix.fill(Qt.GlobalColor.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)

    base = QColor(tint_hex)
    cx, cy = 64.0, 70.0
    rx, ry = 44.0, 34.0

    # Ears / species accents on icon
    p.setPen(QPen(QColor("#1E293B"), 2.4))
    if species == "bunny":
        for sgn in (-1, 1):
            p.setBrush(base.darker(112))
            p.drawRoundedRect(QRectF(cx + sgn * 16 - 6, cy - ry - 28, 12, 34), 6, 6)
    elif species == "cat":
        for sgn in (-1, 1):
            ear = QPainterPath()
            ear.moveTo(cx + sgn * 10, cy - ry + 6)
            ear.lineTo(cx + sgn * 24, cy - ry - 20)
            ear.lineTo(cx + sgn * 34, cy - ry + 8)
            ear.closeSubpath()
            p.setBrush(base.darker(112))
            p.drawPath(ear)
    elif species == "fox":
        for sgn in (-1, 1):
            ear = QPainterPath()
            ear.moveTo(cx + sgn * 10, cy - ry + 6)
            ear.lineTo(cx + sgn * 25, cy - ry - 22)
            ear.lineTo(cx + sgn * 36, cy - ry + 8)
            ear.closeSubpath()
            p.setBrush(QColor("#EA580C"))
            p.drawPath(ear)
    elif species == "bear":
        for sgn in (-1, 1):
            p.setBrush(base.darker(112))
            p.drawEllipse(QPointF(cx + sgn * 25, cy - ry - 4), 10, 10)
    elif species == "frog":
        for sgn in (-1, 1):
            p.setBrush(base.darker(108))
            p.drawEllipse(QPointF(cx + sgn * 19, cy - ry - 3), 10, 9)

    body = superellipse_path(cx, cy, rx, ry, model_n)
    grad = QRadialGradient(cx - 12, cy - 14, 65)
    grad.setColorAt(0.0, base.lighter(115))
    grad.setColorAt(0.65, base)
    grad.setColorAt(1.0, base.darker(118))
    p.setBrush(QBrush(grad))
    p.setPen(QPen(QColor("#1E293B"), 2.5))
    p.drawPath(body)

    # Blush
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(255, 118, 155, 140))
    p.drawEllipse(QPointF(cx - 24, cy + 6), 8, 5)
    p.drawEllipse(QPointF(cx + 24, cy + 6), 8, 5)

    # Eyes
    p.setBrush(QColor("#0F172A"))
    p.drawEllipse(QPointF(cx - 15, cy - 2), 5.2, 6.2)
    p.drawEllipse(QPointF(cx + 15, cy - 2), 5.2, 6.2)
    p.setBrush(QColor(255, 255, 255, 220))
    p.drawEllipse(QPointF(cx - 16.5, cy - 4), 1.6, 1.6)
    p.drawEllipse(QPointF(cx + 13.5, cy - 4), 1.6, 1.6)

    # Top accessory on icon if present
    if accessory == "crown":
        p.setBrush(QColor("#FBBF24"))
        p.setPen(QPen(QColor("#B45309"), 1.6))
        c = QPainterPath()
        c.moveTo(cx - 18, cy - ry + 2)
        c.lineTo(cx - 20, cy - ry - 16)
        c.lineTo(cx - 7, cy - ry - 7)
        c.lineTo(cx, cy - ry - 20)
        c.lineTo(cx + 7, cy - ry - 7)
        c.lineTo(cx + 20, cy - ry - 16)
        c.lineTo(cx + 18, cy - ry + 2)
        c.closeSubpath()
        p.drawPath(c)
    elif accessory == "santa_hat":
        p.setBrush(QColor("#DC2626"))
        p.setPen(Qt.PenStyle.NoPen)
        h = QPainterPath()
        h.moveTo(cx - 26, cy - ry + 3)
        h.quadTo(cx - 4, cy - ry - 28, cx + 22, cy - ry - 12)
        h.lineTo(cx + 18, cy - ry + 3)
        h.closeSubpath()
        p.drawPath(h)
        p.setBrush(QColor("#FFFFFF"))
        p.drawRoundedRect(QRectF(cx - 28, cy - ry - 2, 56, 8), 4, 4)

    p.end()
    return QIcon(pix)


def get_autostart_command():
    script_path = os.path.abspath(__file__)
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}"'
    exe = sys.executable
    if exe.lower().endswith("python.exe"):
        pw = os.path.join(os.path.dirname(exe), "pythonw.exe")
        if os.path.exists(pw):
            exe = pw
    return f'"{exe}" "{script_path}"'


def set_windows_autostart(enabled: bool):
    if not IS_WINDOWS or winreg is None:
        return True, ""
    key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE) as key:
            if enabled:
                winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, get_autostart_command())
            else:
                try:
                    winreg.DeleteValue(key, APP_NAME)
                except FileNotFoundError:
                    pass
        return True, ""
    except Exception as e:
        return False, str(e)


def get_windows_autostart() -> bool:
    if not IS_WINDOWS or winreg is None:
        return False
    key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_READ) as key:
            winreg.QueryValueEx(key, APP_NAME)
            return True
    except Exception:
        return False


def get_idle_seconds() -> float:
    if not IS_WINDOWS or user32 is None or kernel32 is None:
        return 0.0
    class LASTINPUTINFO(ctypes.Structure):
        _fields_ = [("cbSize", wintypes.UINT), ("dwTime", wintypes.DWORD)]
    lii = LASTINPUTINFO()
    lii.cbSize = ctypes.sizeof(LASTINPUTINFO)
    if user32.GetLastInputInfo(ctypes.byref(lii)):
        millis = kernel32.GetTickCount() - lii.dwTime
        return max(0.0, millis / 1000.0)
    return 0.0


def get_active_window_title() -> str:
    if not IS_WINDOWS or user32 is None:
        return ""
    try:
        hwnd = user32.GetForegroundWindow()
        if not hwnd:
            return ""
        length = user32.GetWindowTextLengthW(hwnd)
        if length <= 0:
            return ""
        buf = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buf, length + 1)
        return buf.value
    except Exception:
        return ""


def is_any_key_pressed() -> bool:
    if not IS_WINDOWS or user32 is None:
        return False
    try:
        for vk in (0x20, 0x0D, 0x08, 0x41, 0x45, 0x49, 0x4F, 0x55, 0x53, 0x54, 0x4E, 0x52):
            if user32.GetAsyncKeyState(vk) & 0x8000:
                return True
    except Exception:
        pass
    return False


def is_left_button_down() -> bool:
    if not IS_WINDOWS or user32 is None:
        return False
    try:
        return bool(user32.GetAsyncKeyState(0x01) & 0x8000)
    except Exception:
        return False


def is_right_button_down() -> bool:
    if not IS_WINDOWS or user32 is None:
        return False
    try:
        return bool(user32.GetAsyncKeyState(0x02) & 0x8000)
    except Exception:
        return False


def classify_activity(title: str):
    t = title.lower()
    if not t:
        return None
    if any(k in t for k in ["visual studio", "vscode", "pycharm", "intellij", "sublime", "notepad++", "cursor", "android studio", "terminal", "powershell", "cmd", "git", "php"]):
        return "working"
    if any(k in t for k in ["google", "search", "youtube", "chrome", "edge", "firefox", "opera", "brave", "wikipedia", "stackoverflow"]):
        return "searching"
    if any(k in t for k in ["spotify", "music", "aimp", "vlc", "media player", "twitch", "netflix"]):
        return "dancing"
    if any(k in t for k in ["telegram", "discord", "whatsapp", "slack", "zoom", "teams", "skype"]):
        return "love"
    if any(k in t for k in ["word", "excel", "powerpoint", "pdf", "notion", "obsidian", "acrobat", "docs"]):
        return "thinking"
    if any(k in t for k in ["error", "exception", "crash", "xatolik", "ошибка", "warning"]):
        return "error"
    if any(k in t for k in ["download", "upload", "copying", "yuklanmoqda", "загрузка", "torrent"]):
        return "upload"
    if any(k in t for k in ["photoshop", "figma", "canva", "blender", "paint"]):
        return "proud"
    if any(k in t for k in ["steam", "counter-strike", "cs", "game", "dota", "valorant"]):
        return "surprised"
    return "watching"


def superellipse_path(cx, cy, rx, ry, n, steps=96):
    path = QPainterPath()
    for i in range(steps + 1):
        t = (2.0 * math.pi * i) / steps
        ct = math.cos(t)
        st = math.sin(t)
        x = cx + rx * (abs(ct) ** (2.0 / n)) * (1.0 if ct >= 0 else -1.0)
        y = cy + ry * (abs(st) ** (2.0 / n)) * (1.0 if st >= 0 else -1.0)
        if i == 0:
            path.moveTo(x, y)
        else:
            path.lineTo(x, y)
    path.closeSubpath()
    return path


def make_scrollable_tab(inner_widget):
    sa = QScrollArea()
    sa.setWidgetResizable(True)
    sa.setFrameShape(QFrame.Shape.NoFrame)
    sa.setWidget(inner_widget)
    return sa


def get_screen_geometries():
    screens = QApplication.screens()
    if not screens:
        return [QRect(0, 0, 1920, 1080)]
    return [s.availableGeometry() for s in screens]


def get_screen_containing(cx, cy):
    geoms = get_screen_geometries()
    for g in geoms:
        if g.contains(int(cx), int(cy)):
            return g
    best = geoms[0]
    best_d = float("inf")
    for g in geoms:
        scx = g.left() + g.width() / 2.0
        scy = g.top() + g.height() / 2.0
        d = math.hypot(cx - scx, cy - scy)
        if d < best_d:
            best_d = d
            best = g
    return best


class MochiSettingsDialog(QDialog):
    def __init__(self, pet_widget):
        super().__init__(None)
        self.pet = pet_widget
        self.setMinimumWidth(540)
        self.setMinimumHeight(600)
        self.setStyleSheet(WIN11_STYLE)
        self.setWindowFlags(self.windowFlags() | Qt.WindowType.WindowStaysOnTopHint)
        self.setWindowIcon(self.pet._current_icon())
        self._build_ui()

    def _build_ui(self):
        if self.layout() is not None:
            old = self.layout()
            while old.count():
                item = old.takeAt(0)
                w = item.widget()
                if w:
                    w.deleteLater()
            QWidget().setLayout(old)

        lang = self.pet.config.get("lang", "uz")
        self.setWindowTitle(tr(lang, "settings_title"))

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 14)
        layout.setSpacing(10)

        hdr = QFrame()
        hdr_l = QVBoxLayout(hdr)
        hdr_l.setContentsMargins(2, 0, 2, 2)
        title_lbl = QLabel(tr(lang, "settings_title"))
        title_lbl.setStyleSheet("font-size: 19px; font-weight: 700; color: #0F172A;")
        sub_lbl = QLabel(tr(lang, "subtitle"))
        sub_lbl.setStyleSheet("font-size: 12px; color: #64748B;")
        hdr_l.addWidget(title_lbl)
        hdr_l.addWidget(sub_lbl)
        layout.addWidget(hdr)

        tabs = QTabWidget()

        # Tab 1: Appearance
        w_look = QWidget()
        l_look = QVBoxLayout(w_look)
        l_look.setSpacing(10)

        grp_animal = QGroupBox(tr(lang, "grp_animal"))
        g_animal = QVBoxLayout(grp_animal)
        self.cmb_animal = QComboBox()
        for key, info in ANIMAL_MODELS.items():
            self.cmb_animal.addItem(info.get(lang, info["uz"]), key)
        a_idx = self.cmb_animal.findData(self.pet.config.get("animal_species", "mochi_original"))
        if a_idx >= 0:
            self.cmb_animal.setCurrentIndex(a_idx)
        self.cmb_animal.currentIndexChanged.connect(self._on_animal_changed)
        self.lbl_animal_desc = QLabel()
        self.lbl_animal_desc.setWordWrap(True)
        self.lbl_animal_desc.setStyleSheet("color: #475569; font-size: 12px; padding-top: 4px;")
        self._refresh_animal_desc()
        g_animal.addWidget(self.cmb_animal)
        g_animal.addWidget(self.lbl_animal_desc)
        l_look.addWidget(grp_animal)

        grp_model = QGroupBox(tr(lang, "grp_model"))
        g_model = QVBoxLayout(grp_model)
        self.cmb_model = QComboBox()
        for key, (label, _) in MODEL_PRESETS.items():
            self.cmb_model.addItem(label, key)
        idx = self.cmb_model.findData(self.pet.config["model_preset"])
        if idx >= 0:
            self.cmb_model.setCurrentIndex(idx)
        self.cmb_model.currentIndexChanged.connect(self._on_model_changed)
        g_model.addWidget(self.cmb_model)
        l_look.addWidget(grp_model)

        grp_acc = QGroupBox(tr(lang, "grp_acc"))
        g_acc = QVBoxLayout(grp_acc)
        self.cmb_acc = QComboBox()
        for acc in ACCESSORIES:
            self.cmb_acc.addItem(acc, acc)
        ac_idx = self.cmb_acc.findData(self.pet.config["accessory"])
        if ac_idx >= 0:
            self.cmb_acc.setCurrentIndex(ac_idx)
        self.cmb_acc.currentIndexChanged.connect(self._on_acc_changed)
        g_acc.addWidget(self.cmb_acc)
        l_look.addWidget(grp_acc)

        grp_color = QGroupBox(tr(lang, "grp_color"))
        g_color = QGridLayout(grp_color)
        for i, (name, hex_c) in enumerate(COLOR_SWATCHES):
            btn = QPushButton(name)
            btn.setStyleSheet(
                f"background-color: {hex_c}; color: {'#FFFFFF' if hex_c == '#475569' else '#0F172A'}; "
                "border: 1px solid rgba(15,23,42,0.12); border-radius: 8px; padding: 6px; font-weight: 600;"
            )
            btn.clicked.connect(lambda _, c=hex_c: self._set_color(c))
            g_color.addWidget(btn, i // 2, i % 2)
        btn_custom = QPushButton(tr(lang, "btn_custom_color"))
        btn_custom.clicked.connect(self._pick_custom_color)
        g_color.addWidget(btn_custom, 4, 0, 1, 2)
        l_look.addWidget(grp_color)

        grp_size = QGroupBox(tr(lang, "grp_size"))
        g_size = QVBoxLayout(grp_size)
        self.lbl_size = QLabel(tr(lang, "lbl_size", v=self.pet.config["size"]))
        self.sld_size = QSlider(Qt.Orientation.Horizontal)
        self.sld_size.setRange(84, 240)
        self.sld_size.setValue(int(self.pet.config["size"]))
        self.sld_size.valueChanged.connect(self._on_size_changed)

        self.lbl_op = QLabel(tr(lang, "lbl_opacity", v=int(self.pet.config["opacity"] * 100)))
        self.sld_op = QSlider(Qt.Orientation.Horizontal)
        self.sld_op.setRange(40, 100)
        self.sld_op.setValue(int(self.pet.config["opacity"] * 100))
        self.sld_op.valueChanged.connect(self._on_opacity_changed)

        g_size.addWidget(self.lbl_size)
        g_size.addWidget(self.sld_size)
        g_size.addWidget(self.lbl_op)
        g_size.addWidget(self.sld_op)
        l_look.addWidget(grp_size)
        l_look.addStretch()
        tabs.addTab(make_scrollable_tab(w_look), tr(lang, "tab_look"))

        # Tab 2: Behavior
        w_beh = QWidget()
        l_beh = QVBoxLayout(w_beh)
        l_beh.setSpacing(6)

        for key, cfg_key, default_val in [
            ("chk_smart_dodge", "smart_dodge", True),
            ("chk_file_chomp", "file_chomp", True),
            ("chk_right_hold_chomp", "right_hold_chomp", True),
            ("chk_activity", "activity_reactions", True),
            ("chk_scroll_dizzy", "scroll_dizzy", True),
            ("chk_typing_beat", "typing_beat", True),
            ("chk_roam", "auto_roam", True),
            ("chk_cursor", "track_cursor", True),
            ("chk_tricks", "random_tricks", True),
            ("chk_sounds", "sounds_enabled", True),
        ]:
            chk = QCheckBox(tr(lang, key))
            chk.setChecked(self.pet.config.get(cfg_key, default_val))
            chk.toggled.connect(lambda v, ck=cfg_key: self._set_flag(ck, v))
            l_beh.addWidget(chk)

        self.lbl_dodge = QLabel(tr(lang, "lbl_dodge_dist", v=self.pet.config.get("dodge_distance", 185)))
        self.sld_dodge = QSlider(Qt.Orientation.Horizontal)
        self.sld_dodge.setRange(110, 380)
        self.sld_dodge.setValue(int(self.pet.config.get("dodge_distance", 185)))
        self.sld_dodge.valueChanged.connect(self._on_dodge_dist_changed)
        l_beh.addWidget(self.lbl_dodge)
        l_beh.addWidget(self.sld_dodge)

        row_int = QHBoxLayout()
        row_int.addWidget(QLabel(tr(lang, "lbl_trick_int")))
        self.spn_int = QSpinBox()
        self.spn_int.setRange(5, 120)
        self.spn_int.setValue(int(self.pet.config["trick_interval_sec"]))
        self.spn_int.valueChanged.connect(lambda v: self._set_flag("trick_interval_sec", v))
        row_int.addWidget(self.spn_int)

        row_idle = QHBoxLayout()
        row_idle.addWidget(QLabel(tr(lang, "lbl_idle_ret")))
        self.spn_idle = QSpinBox()
        self.spn_idle.setRange(4, 120)
        self.spn_idle.setValue(int(self.pet.config.get("idle_return_sec", 12)))
        self.spn_idle.valueChanged.connect(lambda v: self._set_flag("idle_return_sec", v))
        row_idle.addWidget(self.spn_idle)

        l_beh.addLayout(row_int)
        l_beh.addLayout(row_idle)
        l_beh.addStretch()
        tabs.addTab(make_scrollable_tab(w_beh), tr(lang, "tab_behavior"))

        # Tab 3: Emotions
        w_states = QWidget()
        g_states = QGridLayout(w_states)
        for i, st in enumerate(STATES):
            btn = QPushButton(st)
            btn.clicked.connect(lambda _, s=st: self.pet.set_state(s, duration=4.0, play_sound=True))
            g_states.addWidget(btn, i // 3, i % 3)
        tabs.addTab(make_scrollable_tab(w_states), tr(lang, "tab_states"))

        # Tab 4: System
        w_sys = QWidget()
        l_sys = QVBoxLayout(w_sys)

        grp_lang = QGroupBox(tr(lang, "grp_lang"))
        g_lang = QVBoxLayout(grp_lang)
        self.cmb_lang = QComboBox()
        self.cmb_lang.addItem("O'zbekcha (UZ)", "uz")
        self.cmb_lang.addItem("Русский (RU)", "ru")
        self.cmb_lang.addItem("English (EN)", "en")
        l_idx = self.cmb_lang.findData(lang)
        if l_idx >= 0:
            self.cmb_lang.setCurrentIndex(l_idx)
        self.cmb_lang.currentIndexChanged.connect(self._on_lang_changed)
        g_lang.addWidget(self.cmb_lang)
        l_sys.addWidget(grp_lang)

        grp_auto = QGroupBox(tr(lang, "grp_autostart"))
        g_auto = QVBoxLayout(grp_auto)
        self.chk_auto = QCheckBox(tr(lang, "chk_autostart"))
        is_auto = get_windows_autostart() if IS_WINDOWS else self.pet.config.get("autostart", False)
        self.chk_auto.setChecked(is_auto)
        self.chk_auto.toggled.connect(self._on_autostart_toggled)
        g_auto.addWidget(self.chk_auto)
        l_sys.addWidget(grp_auto)

        l_sys.addStretch()
        tabs.addTab(make_scrollable_tab(w_sys), tr(lang, "tab_system"))

        # Tab 5: Guide
        w_guide = QWidget()
        l_guide = QVBoxLayout(w_guide)
        lbl_guide = QLabel(tr(lang, "guide_text"))
        lbl_guide.setWordWrap(True)
        lbl_guide.setTextFormat(Qt.TextFormat.RichText)
        lbl_guide.setStyleSheet("color: #1E293B; line-height: 1.45;")
        l_guide.addWidget(lbl_guide)
        l_guide.addStretch()
        tabs.addTab(make_scrollable_tab(w_guide), tr(lang, "tab_guide"))

        # Tab 6: About Us
        w_about = QWidget()
        l_about = QVBoxLayout(w_about)
        lbl_about = QLabel(tr(lang, "about_text"))
        lbl_about.setWordWrap(True)
        lbl_about.setTextFormat(Qt.TextFormat.RichText)
        lbl_about.setStyleSheet("color: #1E293B; line-height: 1.45;")
        l_about.addWidget(lbl_about)
        l_about.addStretch()
        tabs.addTab(make_scrollable_tab(w_about), tr(lang, "tab_about"))

        layout.addWidget(tabs)
        btn_close = QPushButton(tr(lang, "btn_save_close"))
        btn_close.setObjectName("PrimaryBtn")
        btn_close.clicked.connect(self.accept)
        layout.addWidget(btn_close)

    def _refresh_animal_desc(self):
        lang = self.pet.config.get("lang", "uz")
        akey = self.pet.config.get("animal_species", "mochi_original")
        info = ANIMAL_MODELS.get(akey, ANIMAL_MODELS["mochi_original"])
        self.lbl_animal_desc.setText(info.get(f"desc_{lang}", info["desc_uz"]))

    def _on_animal_changed(self):
        akey = self.cmb_animal.currentData()
        info = ANIMAL_MODELS.get(akey)
        if info:
            self.pet.config["animal_species"] = akey
            self.pet.config["model_n"] = info["n"]
            self.pet.config["tint"] = info["default_tint"]
            save_config(self.pet.config)
            self._refresh_animal_desc()
            self.pet.set_state("greeting", 2.0, play_sound=True)
            if hasattr(self.pet, "tray"):
                self.pet.tray.setIcon(self.pet._current_icon())
            if self.pet.settings_dlg is not None:
                self.pet.settings_dlg.setWindowIcon(self.pet._current_icon())

    def _on_model_changed(self):
        key = self.cmb_model.currentData()
        self.pet.config["model_preset"] = key
        self.pet.config["model_n"] = MODEL_PRESETS[key][1]
        save_config(self.pet.config)
        self.pet.update()
        if hasattr(self.pet, "tray"):
            self.pet.tray.setIcon(self.pet._current_icon())
        if self.pet.settings_dlg is not None:
            self.pet.settings_dlg.setWindowIcon(self.pet._current_icon())

    def _on_acc_changed(self):
        self.pet.config["accessory"] = self.cmb_acc.currentData()
        save_config(self.pet.config)
        self.pet.update()
        if hasattr(self.pet, "tray"):
            self.pet.tray.setIcon(self.pet._current_icon())
        if self.pet.settings_dlg is not None:
            self.pet.settings_dlg.setWindowIcon(self.pet._current_icon())

    def _set_color(self, hex_c):
        self.pet.config["tint"] = hex_c
        save_config(self.pet.config)
        self.pet.update()
        if hasattr(self.pet, "tray"):
            self.pet.tray.setIcon(self.pet._current_icon())
        if self.pet.settings_dlg is not None:
            self.pet.settings_dlg.setWindowIcon(self.pet._current_icon())

    def _pick_custom_color(self):
        lang = self.pet.config.get("lang", "uz")
        c = QColorDialog.getColor(QColor(self.pet.config["tint"]), self, tr(lang, "color_pick_title"))
        if c.isValid():
            self._set_color(c.name())

    def _on_size_changed(self, v):
        lang = self.pet.config.get("lang", "uz")
        self.pet.config["size"] = v
        self.lbl_size.setText(tr(lang, "lbl_size", v=v))
        self.pet.apply_size()
        save_config(self.pet.config)

    def _on_opacity_changed(self, v):
        lang = self.pet.config.get("lang", "uz")
        self.pet.config["opacity"] = v / 100.0
        self.lbl_op.setText(tr(lang, "lbl_opacity", v=v))
        self.pet.setWindowOpacity(self.pet.config["opacity"])
        save_config(self.pet.config)

    def _on_dodge_dist_changed(self, v):
        lang = self.pet.config.get("lang", "uz")
        self.pet.config["dodge_distance"] = v
        self.lbl_dodge.setText(tr(lang, "lbl_dodge_dist", v=v))
        save_config(self.pet.config)

    def _set_flag(self, key, val):
        self.pet.config[key] = val
        save_config(self.pet.config)

    def _on_lang_changed(self):
        new_lang = self.cmb_lang.currentData()
        self.pet.config["lang"] = new_lang
        save_config(self.pet.config)
        self.pet.rebuild_tray_menu()
        self._build_ui()

    def _on_autostart_toggled(self, checked):
        lang = self.pet.config.get("lang", "uz")
        ok, err = set_windows_autostart(checked)
        if ok:
            self.pet.config["autostart"] = checked
            save_config(self.pet.config)
        else:
            QMessageBox.warning(self, APP_NAME, tr(lang, "autostart_err") + err)
            self.chk_auto.blockSignals(True)
            self.chk_auto.setChecked(not checked)
            self.chk_auto.blockSignals(False)


class MochiPet(QWidget):
    def __init__(self):
        super().__init__()
        self.config = load_config()
        self.state = "greeting"
        self.state_until = time.time() + 2.5
        self.t = 0.0
        self.last_tick = time.time()

        self.dragging = False
        self.drag_offset = QPoint()
        self.last_drag_pos = QPoint()
        self.drag_velocity = QPointF(0, 0)
        self.press_time = 0.0
        self.tap_count = 0
        self.last_tap_time = 0.0
        self.head_bonk_count = 0
        self.last_head_bonk_time = 0.0

        self.roam_target = None
        self.next_roam_time = time.time() + 4.0
        self.next_trick_time = time.time() + self.config["trick_interval_sec"]
        self.next_work_mood_time = time.time() + 4.5
        self.is_dodging = False
        self.last_dodge_time = 0.0
        self.last_cursor_pos = QCursor.pos()
        self.last_cursor_move_time = time.time()
        self.last_activity_check = 0.0
        self.last_activity_state = None
        self.last_window_title = ""
        self.scroll_energy = 0.0
        self.last_global_scroll_time = 0.0
        self.typing_energy = 0.0
        self.user_pinned_spot = False
        self.chasing_file = False
        self.was_chasing_file = False
        self.last_chomp_sound = 0.0
        self.left_drag_start_time = None
        self.left_drag_origin = None
        self.right_hold_start_time = None
        self.right_hold_active = False

        self.eye_yaw_offset = 0.0
        self.eye_pitch_offset = 0.0
        self.blink_timer = random.uniform(2.5, 5.5)
        self.is_blinking = False

        self.settings_dlg = None

        self._setup_window()
        self._setup_tray()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(16)

        play_pet_sound("chirp.wav", self.config.get("sounds_enabled", True))

    def _animal_info(self):
        akey = self.config.get("animal_species", "mochi_original")
        return ANIMAL_MODELS.get(akey, ANIMAL_MODELS["mochi_original"])

    def _setup_window(self):
        flags = (
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setWindowFlags(flags)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setWindowOpacity(self.config["opacity"])
        self.apply_size()

        geoms = get_screen_geometries()
        primary = geoms[0]
        if self.config["pos_x"] is not None and self.config["pos_y"] is not None:
            px, py = int(self.config["pos_x"]), int(self.config["pos_y"])
            vrect = QRect()
            for g in geoms:
                vrect = vrect.united(g)
            px = max(vrect.left(), min(px, vrect.right() - self.width()))
            py = max(vrect.top(), min(py, vrect.bottom() - self.height()))
            self.move(px, py)
        else:
            x = primary.right() - self.width() - 40
            y = primary.bottom() - self.height() - 40
            self.move(x, y)

    def apply_size(self):
        s = int(self.config["size"])
        self.resize(int(s * 1.55), int(s * 1.65))
        self.update()

    def _current_icon(self):
        return make_app_icon(
            tint_hex=self.config.get("tint", "#FFD8BE"),
            model_n=float(self.config.get("model_n", 2.2)),
            species=self.config.get("animal_species", "mochi_original"),
            accessory=self.config.get("accessory", "none"),
        )

    def _make_tray_icon(self):
        return self._current_icon()

    def _unused_make_tray_icon(self):
        pix = QPixmap(64, 64)
        pix.fill(Qt.GlobalColor.transparent)
        p = QPainter(pix)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        path = superellipse_path(32, 36, 22, 17, 2.2)
        p.setBrush(QColor(self.config["tint"]))
        p.setPen(QPen(QColor("#334155"), 2))
        p.drawPath(path)
        p.setBrush(QColor("#0F172A"))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(QPointF(24, 35), 3.2, 3.8)
        p.drawEllipse(QPointF(40, 35), 3.2, 3.8)
        p.end()
        return QIcon(pix)

    def _setup_tray(self):
        self.tray = QSystemTrayIcon(self._make_tray_icon(), self)
        self.tray.setToolTip("Windows Desktop Pet v6")
        self.rebuild_tray_menu()
        self.tray.show()

    def rebuild_tray_menu(self):
        lang = self.config.get("lang", "uz")
        menu = QMenu()
        menu.setStyleSheet("""
            QMenu {
                background-color: #FFFFFF;
                color: #0F172A;
                border: 1px solid #CBD5E1;
                border-radius: 10px;
                padding: 6px;
                font-family: 'Segoe UI Variable', 'Segoe UI', sans-serif;
            }
            QMenu::item {
                padding: 6px 18px;
                border-radius: 6px;
            }
            QMenu::item:selected {
                background-color: #EBF5FF;
                color: #0067C0;
            }
        """)
        menu.addAction(tr(lang, "menu_settings"), self.open_settings)
        menu.addAction(tr(lang, "menu_trick"), self.trigger_free_trick)
        menu.addAction(tr(lang, "menu_dance"), lambda: self.set_state("dancing", 5.0, play_sound=True))
        m_states = menu.addMenu(tr(lang, "menu_states"))
        for st in ["greeting", "love", "dancing", "watching", "puzzled", "cheering", "curious", "sneaky", "sparkle", "hype", "yawn", "thinking", "working", "wink", "surprised", "sleeping", "dizzy", "upload", "error"]:
            m_states.addAction(st, lambda s=st: self.set_state(s, 4.0, play_sound=True))
        m_acc = menu.addMenu(tr(lang, "menu_acc"))
        for acc in ACCESSORIES:
            m_acc.addAction(acc, lambda a=acc: self._quick_acc(a))
        menu.addAction(tr(lang, "menu_sound_toggle"), self.toggle_sounds)
        menu.addSeparator()
        menu.addAction(tr(lang, "menu_sleep"), self.toggle_sleep)
        menu.addAction(tr(lang, "menu_quit"), self.quit_app)
        self.tray.setContextMenu(menu)

    def toggle_sounds(self):
        self.config["sounds_enabled"] = not self.config.get("sounds_enabled", True)
        save_config(self.config)
        if self.config["sounds_enabled"]:
            play_pet_sound("pop.wav", True)

    def set_state(self, state, duration=None, play_sound=False):
        self.state = state
        if duration is not None:
            self.state_until = time.time() + duration
        elif state in ("idle", "sleeping", "hungry_file"):
            self.state_until = None
        else:
            self.state_until = time.time() + 3.5

        if play_sound:
            snd = STATE_SOUNDS.get(state)
            if snd:
                play_pet_sound(snd, self.config.get("sounds_enabled", True))
        self.update()

    def toggle_sleep(self):
        if self.state == "sleeping":
            self.set_state("greeting", 2.5, play_sound=True)
        else:
            self.set_state("sleeping", None, play_sound=True)

    def trigger_free_trick(self):
        self.set_state(random.choice(FREE_TRICKS), random.uniform(2.5, 4.2), play_sound=True)

    def trigger_work_reaction(self, preferred=None):
        st = preferred if preferred in WORK_REACTIONS else random.choice(WORK_REACTIONS)
        play_snd = st in ("cheering", "approval")
        self.set_state(st, random.uniform(3.2, 5.2), play_sound=play_snd)

    def open_settings(self):
        if self.settings_dlg is None:
            self.settings_dlg = MochiSettingsDialog(self)
        else:
            self.settings_dlg._build_ui()
        self.settings_dlg.show()
        self.settings_dlg.raise_()
        self.settings_dlg.activateWindow()

    def quit_app(self):
        self.config["pos_x"] = self.x()
        self.config["pos_y"] = self.y()
        save_config(self.config)
        self.tray.hide()
        QApplication.quit()

    def _trigger_scroll_dizzy(self, amount):
        if not self.config.get("scroll_dizzy", True):
            return
        self.scroll_energy += amount
        if self.scroll_energy >= 2.0:
            self.scroll_energy = 0.0
            self.set_state("dizzy", 3.0, play_sound=True)

    def wheelEvent(self, event):
        delta = max(abs(event.angleDelta().y()), abs(event.angleDelta().x()))
        self._trigger_scroll_dizzy(max(1.2, delta / 120.0))
        event.accept()

    def _pick_safe_corner_on_screen(self, screen, cursor_pos):
        margin = 24
        max_x = max(screen.left() + margin, screen.right() - self.width() - margin)
        max_y = max(screen.top() + margin, screen.bottom() - self.height() - margin)
        candidates = [
            QPointF(screen.left() + margin, screen.top() + margin),
            QPointF(max_x, screen.top() + margin),
            QPointF(screen.left() + margin, max_y),
            QPointF(max_x, max_y),
        ]
        candidates.sort(
            key=lambda pt: math.hypot((pt.x() + self.width() / 2) - cursor_pos.x(), (pt.y() + self.height() / 2) - cursor_pos.y()),
            reverse=True,
        )
        return candidates[0]

    def _pick_roam_target_across_screens(self, cur, dodge_dist, user_is_idle):
        screens = get_screen_geometries()
        chosen_screen = random.choice(screens)
        min_x = chosen_screen.left() + 24
        max_x = max(min_x, chosen_screen.right() - self.width() - 24)
        min_y = chosen_screen.top() + 24
        max_y = max(min_y, chosen_screen.bottom() - self.height() - 24)

        if user_is_idle:
            return QPointF(random.randint(min_x, max_x), random.randint(min_y, max_y))

        for _ in range(10):
            tx = random.randint(min_x, max_x)
            ty = random.randint(min_y, max_y)
            if math.hypot((tx + self.width() / 2) - cur.x(), (ty + self.height() / 2) - cur.y()) > dodge_dist + 45:
                return QPointF(tx, ty)
        return QPointF(max_x, max_y)

    def _tick(self):
        now = time.time()
        dt = min(now - self.last_tick, 0.05)
        self.last_tick = now
        self.t += dt

        ainfo = self._animal_info()
        cur = QCursor.pos()
        pet_cx = self.x() + self.width() / 2.0
        pet_cy = self.y() + self.height() / 2.0
        current_screen = get_screen_containing(pet_cx, pet_cy)

        self.scroll_energy = max(0.0, self.scroll_energy - dt * 0.65)
        self.typing_energy = max(0.0, self.typing_energy - dt * 2.2)

        moved_dist = math.hypot(cur.x() - self.last_cursor_pos.x(), cur.y() - self.last_cursor_pos.y())
        if moved_dist > 3:
            self.last_cursor_move_time = now
            self.last_cursor_pos = cur

        # Global scroll detector in any window
        if self.config.get("scroll_dizzy", True) and IS_WINDOWS and user32 is not None:
            dy_only = abs(cur.y() - self.last_cursor_pos.y())
            dx_only = abs(cur.x() - self.last_cursor_pos.x())
            if dy_only > 14 and dx_only < 6 and (now - self.last_global_scroll_time) > 0.12:
                self.last_global_scroll_time = now
                self.scroll_energy += 0.75
                if self.scroll_energy >= 2.2:
                    self.scroll_energy = 0.0
                    self.set_state("dizzy", 3.0, play_sound=True)

        # Typing beat + varied work movements
        if self.config.get("typing_beat", True) and is_any_key_pressed():
            self.typing_energy = min(1.0, self.typing_energy + 0.35)
            self.last_cursor_move_time = now
            if self.state in ("idle", "watching"):
                self.trigger_work_reaction(random.choice(["working", "thinking", "puzzled", "focus"]))

        idle_sec = get_idle_seconds() if IS_WINDOWS else (now - self.last_cursor_move_time)
        user_is_idle = idle_sec >= float(self.config.get("idle_return_sec", 12))
        if user_is_idle:
            self.user_pinned_spot = False

        # 1) Real file/item drag detection: left button held AND cursor actually moves >= 16px (not just a click!)
        l_down = is_left_button_down() and not self.dragging and not self.geometry().contains(cur)
        is_actual_file_drag = False
        if self.config.get("file_chomp", True) and l_down:
            if self.left_drag_start_time is None:
                self.left_drag_start_time = now
                self.left_drag_origin = QPoint(cur.x(), cur.y())
            drag_moved = math.hypot(cur.x() - self.left_drag_origin.x(), cur.y() - self.left_drag_origin.y())
            if drag_moved >= 16.0 and (now - self.left_drag_start_time) >= 0.14:
                is_actual_file_drag = True
        else:
            self.left_drag_start_time = None
            self.left_drag_origin = None

        # 2) Right mouse button held for > 1.0 second opens mouth and approaches cursor
        r_down = is_right_button_down() and not self.geometry().contains(cur)
        hold_threshold = float(self.config.get("right_hold_sec", 1.0))
        is_right_hold_chomp = False
        if self.config.get("right_hold_chomp", True) and r_down:
            if self.right_hold_start_time is None:
                self.right_hold_start_time = now
            elif (now - self.right_hold_start_time) >= hold_threshold:
                is_right_hold_chomp = True
                self.right_hold_active = True
        else:
            self.right_hold_start_time = None
            if self.right_hold_active:
                self.right_hold_active = False
                if self.state == "hungry_file":
                    self.set_state("approval", 2.0, play_sound=True)

        want_chomp = is_actual_file_drag or is_right_hold_chomp

        if want_chomp:
            self.chasing_file = True
            self.was_chasing_file = True
            self.is_dodging = False
            self.roam_target = None
            if self.state != "hungry_file":
                self.set_state("hungry_file", None, play_sound=False)
            if now - self.last_chomp_sound > 1.35:
                self.last_chomp_sound = now
                play_pet_sound("chomp.wav", self.config.get("sounds_enabled", True))

            target_x = cur.x() - self.width() * 0.55
            target_y = cur.y() - self.height() * 0.45
            dx = target_x - self.x()
            dy = target_y - self.y()
            dist = math.hypot(dx, dy)
            if dist > 48:
                spd = 235.0
                self.move(int(self.x() + (dx / dist) * spd * dt), int(self.y() + (dy / dist) * spd * dt))
        else:
            if self.chasing_file:
                self.chasing_file = False
                if self.was_chasing_file:
                    self.was_chasing_file = False
                    self.set_state("approval", 2.2, play_sound=True)

        # Active work / window reactions while user is actively working
        if not self.chasing_file and self.config.get("activity_reactions", True) and not user_is_idle:
            if (now - self.last_activity_check) > 1.2:
                self.last_activity_check = now
                title = get_active_window_title()
                if title and title != self.last_window_title:
                    self.last_window_title = title
                    act_state = classify_activity(title)
                    if act_state and act_state != self.last_activity_state:
                        self.last_activity_state = act_state
                        if self.state in ("idle", "watching", "working", "thinking", "searching", "puzzled", "focus", "cheering"):
                            self.set_state(act_state, 4.5, play_sound=False)

            # Periodically cycle work-watching moods while working
            if self.state in ("idle", "watching", "working", "thinking", "puzzled", "focus") and now >= self.next_work_mood_time:
                self.trigger_work_reaction()
                self.next_work_mood_time = now + random.uniform(4.5, 8.5)

        # Auto return to idle (except hungry_file while holding file)
        if not self.chasing_file and self.state_until is not None and now >= self.state_until:
            self.state = "idle"
            self.state_until = None

        # Blinking
        self.blink_timer -= dt
        if self.blink_timer <= 0:
            if not self.is_blinking:
                self.is_blinking = True
                self.blink_timer = 0.14
            else:
                self.is_blinking = False
                self.blink_timer = random.uniform(2.8, 6.0)

        # Eye tracking
        if self.config["track_cursor"] and self.state not in ("sleeping", "dizzy"):
            dx = (cur.x() - pet_cx) / 360.0
            dy = (cur.y() - pet_cy) / 360.0
            target_yaw = max(-0.24, min(0.24, dx * 0.24))
            target_pitch = max(-0.20, min(0.20, dy * 0.20))
            self.eye_yaw_offset += (target_yaw - self.eye_yaw_offset) * 0.16
            self.eye_pitch_offset += (target_pitch - self.eye_pitch_offset) * 0.16
        else:
            self.eye_yaw_offset *= 0.88
            self.eye_pitch_offset *= 0.88

        # Free-time tricks (only when idle or user is idle, separate from work reactions)
        trick_interval = float(self.config["trick_interval_sec"]) / max(0.35, ainfo["trick_mult"])
        if not self.chasing_file and self.config["random_tricks"] and self.state in ("idle", "curious", "sneaky", "sparkle", "hype", "yawn", "cheering") and now >= self.next_trick_time:
            self.trigger_free_trick()
            self.next_trick_time = now + trick_interval + random.uniform(-2.0, 4.0)

        # Smart Dodge & Multi-Monitor Roaming
        if not self.dragging and not self.chasing_file and self.state != "error":
            dist_to_cursor = math.hypot(cur.x() - pet_cx, cur.y() - pet_cy)
            dodge_dist = float(self.config.get("dodge_distance", 185)) * ainfo["dodge_mult"]

            # Dodge away when cursor approaches during work (even if previously pinned, after 3s of user activity)
            if self.user_pinned_spot and not user_is_idle and (now - self.last_cursor_move_time) < 0.6 and dist_to_cursor < dodge_dist * 0.75:
                self.user_pinned_spot = False

            if (
                self.config.get("smart_dodge", True)
                and not user_is_idle
                and not self.user_pinned_spot
                and dist_to_cursor < dodge_dist
                and not self.is_dodging
                and (now - self.last_dodge_time) > 0.65
            ):
                self.roam_target = self._pick_safe_corner_on_screen(current_screen, cur)
                self.is_dodging = True
                self.last_dodge_time = now
                if self.state in ("idle", "watching", "working"):
                    self.set_state("surprised", 1.1, play_sound=True)

            if self.config["auto_roam"] and self.state != "sleeping" and not self.user_pinned_spot:
                if self.roam_target is None and now >= self.next_roam_time:
                    self.roam_target = self._pick_roam_target_across_screens(cur, dodge_dist, user_is_idle)

            if self.roam_target is not None:
                cx, cy = float(self.x()), float(self.y())
                dx = self.roam_target.x() - cx
                dy = self.roam_target.y() - cy
                dist = math.hypot(dx, dy)
                if dist < 10:
                    self.roam_target = None
                    self.is_dodging = False
                    self.next_roam_time = now + random.uniform(4.5, 10.5) / max(0.45, ainfo["roam_mult"])
                else:
                    base_spd = 58.0 * ainfo["roam_mult"]
                    speed = (310.0 * ainfo["dodge_mult"]) if self.is_dodging else (95.0 if self.state == "dancing" else base_spd)
                    nx = cx + (dx / dist) * speed * dt
                    ny = cy + (dy / dist) * speed * dt
                    self.move(int(nx), int(ny))

        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging = True
            self.is_dodging = False
            self.chasing_file = False
            self.roam_target = None
            self.drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            self.last_drag_pos = event.globalPosition().toPoint()
            self.press_time = time.time()

            local_y = event.position().y()
            if local_y < self.height() * 0.52:
                now = time.time()
                if now - self.last_head_bonk_time < 0.9:
                    self.head_bonk_count += 1
                else:
                    self.head_bonk_count = 1
                self.last_head_bonk_time = now
                if self.head_bonk_count >= 3:
                    self.head_bonk_count = 0
                    self.set_state("dizzy", 3.2, play_sound=True)
        elif event.button() == Qt.MouseButton.RightButton:
            self._show_context_menu(event.globalPosition().toPoint())

    def mouseMoveEvent(self, event):
        if self.dragging:
            gp = event.globalPosition().toPoint()
            self.drag_velocity = QPointF(gp.x() - self.last_drag_pos.x(), gp.y() - self.last_drag_pos.y())
            self.last_drag_pos = gp
            self.move(gp - self.drag_offset)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.dragging:
            self.dragging = False
            held = time.time() - self.press_time
            speed = math.hypot(self.drag_velocity.x(), self.drag_velocity.y())
            if speed > 28:
                self.set_state("dizzy", 2.8, play_sound=True)
            elif held < 0.22 and self.state != "dizzy":
                now = time.time()
                if now - self.last_tap_time < 0.35:
                    self.tap_count += 1
                else:
                    self.tap_count = 1
                self.last_tap_time = now
                if self.tap_count >= 2:
                    self.set_state("love", 3.0, play_sound=True)
                    self.tap_count = 0
                else:
                    play_pet_sound("tap.wav", self.config.get("sounds_enabled", True))
                    self.trigger_free_trick()
            else:
                self.user_pinned_spot = True

            self.config["pos_x"] = self.x()
            self.config["pos_y"] = self.y()
            save_config(self.config)

    def _show_context_menu(self, pos):
        lang = self.config.get("lang", "uz")
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: #FFFFFF;
                color: #0F172A;
                border: 1px solid #CBD5E1;
                border-radius: 10px;
                padding: 6px;
                font-family: 'Segoe UI Variable', 'Segoe UI', sans-serif;
            }
            QMenu::item {
                padding: 6px 18px;
                border-radius: 6px;
            }
            QMenu::item:selected {
                background-color: #EBF5FF;
                color: #0067C0;
            }
        """)
        menu.addAction(tr(lang, "menu_settings"), self.open_settings)
        menu.addAction(tr(lang, "menu_trick"), self.trigger_free_trick)
        menu.addAction(tr(lang, "menu_dance"), lambda: self.set_state("dancing", 5.0, play_sound=True))
        m_states = menu.addMenu(tr(lang, "menu_states"))
        for st in ["greeting", "love", "dancing", "watching", "puzzled", "cheering", "curious", "sneaky", "sparkle", "hype", "yawn", "thinking", "working", "wink", "surprised", "sleeping", "dizzy", "upload", "error"]:
            m_states.addAction(st, lambda s=st: self.set_state(s, 4.0, play_sound=True))
        m_acc = menu.addMenu(tr(lang, "menu_acc"))
        for acc in ACCESSORIES:
            m_acc.addAction(acc, lambda a=acc: self._quick_acc(a))
        menu.addAction(tr(lang, "menu_sound_toggle"), self.toggle_sounds)
        menu.addSeparator()
        menu.addAction(tr(lang, "menu_sleep"), self.toggle_sleep)
        menu.addAction(tr(lang, "menu_quit"), self.quit_app)
        menu.exec(pos)

    def _quick_acc(self, acc):
        self.config["accessory"] = acc
        save_config(self.config)
        self.update()

    def _draw_animal_ears_and_tail(self, p, species, R, rx, ry, base_col):
        if species == "mochi_original":
            return
        p.save()
        ear_col = base_col.darker(112)
        inner_col = QColor("#FDA4AF")
        p.setPen(QPen(QColor("#1E293B"), max(1.3, R * 0.025)))

        if species == "bunny":
            for sign in (-1, 1):
                ear = QPainterPath()
                ear.addRoundedRect(QRectF(sign * rx * 0.34 - R * 0.13, -ry * 1.82, R * 0.26, ry * 1.05), R * 0.13, R * 0.13)
                p.setBrush(ear_col)
                p.drawPath(ear)
                p.setBrush(inner_col)
                p.setPen(Qt.PenStyle.NoPen)
                p.drawRoundedRect(QRectF(sign * rx * 0.34 - R * 0.06, -ry * 1.65, R * 0.12, ry * 0.72), R * 0.06, R * 0.06)
                p.setPen(QPen(QColor("#1E293B"), max(1.3, R * 0.025)))
            p.setBrush(QColor("#FFFFFF"))
            p.drawEllipse(QPointF(-rx * 0.96, ry * 0.35), R * 0.16, R * 0.16)

        elif species == "cat":
            for sign in (-1, 1):
                ear = QPainterPath()
                ear.moveTo(sign * rx * 0.22, -ry * 0.78)
                ear.lineTo(sign * rx * 0.55, -ry * 1.45)
                ear.lineTo(sign * rx * 0.78, -ry * 0.68)
                ear.closeSubpath()
                p.setBrush(ear_col)
                p.drawPath(ear)
            p.setPen(QPen(QColor("#334155"), max(1.2, R * 0.022), Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            for sign in (-1, 1):
                p.drawLine(QPointF(sign * rx * 0.68, ry * 0.05), QPointF(sign * rx * 1.05, -ry * 0.04))
                p.drawLine(QPointF(sign * rx * 0.68, ry * 0.20), QPointF(sign * rx * 1.05, ry * 0.24))

        elif species == "bear":
            for sign in (-1, 1):
                p.setBrush(ear_col)
                p.drawEllipse(QPointF(sign * rx * 0.58, -ry * 0.86), R * 0.24, R * 0.24)
                p.setBrush(inner_col.lighter(115))
                p.setPen(Qt.PenStyle.NoPen)
                p.drawEllipse(QPointF(sign * rx * 0.58, -ry * 0.86), R * 0.12, R * 0.12)
                p.setPen(QPen(QColor("#1E293B"), max(1.3, R * 0.025)))

        elif species == "fox":
            for sign in (-1, 1):
                ear = QPainterPath()
                ear.moveTo(sign * rx * 0.20, -ry * 0.76)
                ear.lineTo(sign * rx * 0.58, -ry * 1.55)
                ear.lineTo(sign * rx * 0.82, -ry * 0.65)
                ear.closeSubpath()
                p.setBrush(QColor("#EA580C"))
                p.drawPath(ear)
            wag = math.sin(self.t * 8.0) * 8.0
            p.save()
            p.translate(-rx * 0.95, ry * 0.32)
            p.rotate(wag)
            p.setBrush(QColor("#EA580C"))
            p.drawEllipse(QPointF(-R * 0.22, 0), R * 0.30, R * 0.16)
            p.setBrush(QColor("#FFF7ED"))
            p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(QPointF(-R * 0.36, 0), R * 0.14, R * 0.11)
            p.restore()

        elif species == "frog":
            for sign in (-1, 1):
                p.setBrush(base_col.darker(108))
                p.drawEllipse(QPointF(sign * rx * 0.44, -ry * 0.84), R * 0.25, R * 0.22)

        p.restore()

    def _draw_emotion_motif(self, p, R, rx, ry):
        """Draws an emotion-specific icon/motif instead of a plain colored circle."""
        st = self.state
        mc = QPointF(-0.74 * R, -0.74 * R)
        r = max(8.0, R * 0.20)
        p.save()
        p.translate(mc)

        if st == "love":
            p.setBrush(QColor("#EC4899"))
            p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(QPointF(-r * 0.38, -r * 0.18), r * 0.44, r * 0.44)
            p.drawEllipse(QPointF(r * 0.38, -r * 0.18), r * 0.44, r * 0.44)
            heart = QPainterPath()
            heart.moveTo(-r * 0.82, -r * 0.05)
            heart.lineTo(r * 0.82, -r * 0.05)
            heart.lineTo(0, r * 0.82)
            heart.closeSubpath()
            p.drawPath(heart)

        elif st in ("error", "annoyed", "slap"):
            p.setBrush(QColor("#EF4444"))
            p.setPen(QPen(QColor("#FFFFFF"), 1.6))
            p.drawEllipse(QPointF(0, 0), r * 0.85, r * 0.85)
            p.setPen(QPen(QColor("#FFFFFF"), 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawLine(QPointF(0, -r * 0.42), QPointF(0, r * 0.12))
            p.drawPoint(QPointF(0, r * 0.42))

        elif st in ("question", "puzzled", "curious"):
            p.setPen(QPen(QColor("#7C3AED"), max(2.2, r * 0.24), Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.setFont(QFont("Segoe UI", max(11, int(r * 1.35)), QFont.Weight.Bold))
            p.drawText(QRectF(-r, -r, r * 2, r * 2), Qt.AlignmentFlag.AlignCenter, "?")

        elif st in ("sparkle", "proud", "finished", "approval", "cheering"):
            p.setPen(QPen(QColor("#F59E0B"), 2.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            for ang_deg in (0, 45, 90, 135):
                ang = math.radians(ang_deg + self.t * 45)
                dx = math.cos(ang) * r * 0.85
                dy = math.sin(ang) * r * 0.85
                p.drawLine(QPointF(-dx, -dy), QPointF(dx, dy))

        elif st in ("dancing", "hype"):
            p.setPen(QPen(QColor("#EC4899"), 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.setBrush(QColor("#EC4899"))
            p.drawEllipse(QPointF(-r * 0.35, r * 0.35), r * 0.26, r * 0.20)
            p.drawLine(QPointF(-r * 0.12, r * 0.35), QPointF(-r * 0.12, -r * 0.55))
            p.drawLine(QPointF(-r * 0.12, -r * 0.55), QPointF(r * 0.42, -r * 0.32))

        elif st in ("working", "thinking", "watching", "searching", "focus"):
            p.setPen(QPen(QColor("#2563EB"), 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawEllipse(QPointF(-r * 0.12, -r * 0.12), r * 0.52, r * 0.52)
            p.drawLine(QPointF(r * 0.25, r * 0.25), QPointF(r * 0.78, r * 0.78))

        elif st == "upload":
            p.setPen(QPen(QColor("#0284C7"), 2.4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawLine(QPointF(0, r * 0.65), QPointF(0, -r * 0.55))
            p.drawLine(QPointF(0, -r * 0.55), QPointF(-r * 0.42, -r * 0.12))
            p.drawLine(QPointF(0, -r * 0.55), QPointF(r * 0.42, -r * 0.12))

        elif st == "hungry_file":
            # Open mouth icon next to emotion badge
            p.setBrush(QColor("#F43F5E"))
            p.setPen(QPen(QColor("#881337"), 1.6))
            p.drawEllipse(QPointF(0, 0), r * 0.65, r * 0.80)

        p.restore()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)

        species = self.config.get("animal_species", "mochi_original")
        cx = self.width() / 2.0
        cy = self.height() / 2.0 + 12.0
        R = self.config["size"] * 0.34
        rx = 1.14 * R
        ry = 0.86 * R
        n = self.config["model_n"]

        offset_x = 0.0
        offset_y = math.sin(self.t * 2.2) * (R * 0.04)
        rot = 0.0
        sx, sy = 1.0, 1.0

        if self.typing_energy > 0.05:
            beat = abs(math.sin(self.t * 14.0)) * self.typing_energy
            offset_y -= beat * (R * 0.08)
            sx += beat * 0.04
            sy -= beat * 0.04

        if self.state == "hungry_file":
            chomp_phase = abs(math.sin(self.t * 9.5))
            sx = 1.04 + chomp_phase * 0.06
            sy = 0.96 - chomp_phase * 0.04
            offset_y = -chomp_phase * (R * 0.09)
        elif self.state in ("dancing", "hype", "cheering"):
            spd = 10.5 if self.state == "hype" else 8.0
            offset_y = -abs(math.sin(self.t * spd)) * (R * 0.24)
            rot = math.sin(self.t * spd) * 11.0
            sx = 1.0 + math.sin(self.t * spd * 2) * 0.06
            sy = 1.0 - math.sin(self.t * spd * 2) * 0.06
        elif self.state in ("greeting", "sparkle"):
            offset_y = -abs(math.sin(self.t * 6.5)) * (R * 0.17)
            rot = math.sin(self.t * 6.5) * 6.0
        elif self.state in ("curious", "watching"):
            rot = 9.0 + math.sin(self.t * 2.6) * 3.5
            offset_y -= R * 0.05
        elif self.state == "puzzled":
            rot = -10.0 + math.sin(self.t * 3.2) * 4.0
        elif self.state == "sneaky":
            sy = 0.88
            sx = 1.10
            offset_x = math.sin(self.t * 5.0) * (R * 0.08)
        elif self.state == "yawn":
            sy = 1.06 + math.sin(self.t * 2.5) * 0.04
            sx = 0.96
        elif self.state == "thinking":
            rot = -8.0 + math.sin(self.t * 1.5) * 2.5
        elif self.state == "question":
            rot = 14.0 + math.sin(self.t * 2.5) * 2.0
        elif self.state in ("error", "annoyed", "slap"):
            offset_x = math.sin(self.t * 36.0) * (R * 0.10)
        elif self.state == "dizzy":
            rot = math.sin(self.t * 15.0) * 20.0
            offset_x = math.cos(self.t * 10.0) * (R * 0.10)
        elif self.state == "sleeping":
            sy = 0.94 + math.sin(self.t * 1.2) * 0.03
            sx = 1.04 - math.sin(self.t * 1.2) * 0.02
            offset_y = R * 0.08
        elif self.state == "surprised":
            sx, sy = 0.95, 1.10
            offset_y = -R * 0.12
        elif self.state == "upload":
            n = 5.4
            offset_y = math.sin(self.t * 5.0) * (R * 0.08)
        elif self.state in ("working", "focus"):
            offset_y += math.sin(self.t * 5.5) * (R * 0.05)

        p.save()
        p.translate(cx + offset_x, cy + offset_y)
        p.rotate(rot)
        p.scale(sx, sy)

        # Ground shadow
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(0, 0, 0, 42))
        p.drawEllipse(QPointF(0, ry + R * 0.10), rx * 0.72, R * 0.14)

        base_col = QColor(self.config["tint"])
        if self.state == "error":
            base_col = QColor("#FECACA")
        elif self.state == "love":
            base_col = QColor("#FCE7F3")

        self._draw_animal_ears_and_tail(p, species, R, rx, ry, base_col)

        body_path = superellipse_path(0, 0, rx, ry, n)
        grad = QRadialGradient(-rx * 0.25, -ry * 0.35, max(rx, ry) * 1.55)
        grad.setColorAt(0.0, base_col.lighter(115))
        grad.setColorAt(0.65, base_col)
        grad.setColorAt(1.0, base_col.darker(118))

        p.setBrush(QBrush(grad))
        p.setPen(QPen(QColor(15, 23, 42, 48), max(1.2, R * 0.03)))
        p.drawPath(body_path)

        if self.state == "upload" or self.config["model_preset"] == "upload_box":
            p.setBrush(QColor(15, 23, 42, 190))
            p.setPen(Qt.PenStyle.NoPen)
            p.drawRoundedRect(QRectF(-rx * 0.55, -ry * 0.78, rx * 1.1, R * 0.16), 4, 4)

        # Specular highlight
        spec_c = QPointF(0.34 * rx, -0.46 * ry)
        spec_r = 0.42 * R
        spec_grad = QRadialGradient(spec_c, spec_r)
        spec_grad.setColorAt(0.0, QColor(255, 255, 255, 165))
        spec_grad.setColorAt(1.0, QColor(255, 255, 255, 0))
        p.setBrush(QBrush(spec_grad))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(spec_c, spec_r, spec_r * 0.65)

        # Blush
        blush_alpha = 170 if self.state in ("love", "greeting", "finished", "proud", "sparkle", "cheering") else 115
        p.setBrush(QColor(255, 118, 155, blush_alpha))
        p.drawEllipse(QPointF(-0.56 * rx, 0.16 * ry), R * 0.19, R * 0.11)
        p.drawEllipse(QPointF(0.56 * rx, 0.16 * ry), R * 0.19, R * 0.11)

        # Eyes
        yaw = 0.37
        pitch = -0.12
        if self.state in ("searching", "watching"):
            self.eye_yaw_offset = math.sin(self.t * 3.6) * 0.18
        elif self.state in ("thinking", "focus", "puzzled"):
            self.eye_pitch_offset = -0.14

        left_x = (-yaw + self.eye_yaw_offset) * rx * 1.1
        right_x = (yaw + self.eye_yaw_offset) * rx * 1.1
        eye_y = (pitch + self.eye_pitch_offset) * ry * 1.4
        eye_r = R * (0.16 if species == "frog" else 0.135)

        eye_color = QColor("#0F172A")
        p.setBrush(eye_color)
        p.setPen(QPen(eye_color, max(2.2, R * 0.065), Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))

        if self.state in ("sleeping", "yawn") or self.is_blinking:
            p.drawLine(QPointF(left_x - eye_r, eye_y), QPointF(left_x + eye_r, eye_y))
            p.drawLine(QPointF(right_x - eye_r, eye_y), QPointF(right_x + eye_r, eye_y))
        elif self.state == "love":
            p.setBrush(QColor("#EC4899"))
            p.setPen(Qt.PenStyle.NoPen)
            for ex in (left_x, right_x):
                p.drawEllipse(QPointF(ex - eye_r * 0.45, eye_y - eye_r * 0.15), eye_r * 0.55, eye_r * 0.55)
                p.drawEllipse(QPointF(ex + eye_r * 0.45, eye_y - eye_r * 0.15), eye_r * 0.55, eye_r * 0.55)
                tri = QPainterPath()
                tri.moveTo(ex - eye_r * 0.95, eye_y)
                tri.lineTo(ex + eye_r * 0.95, eye_y)
                tri.lineTo(ex, eye_y + eye_r * 1.05)
                tri.closeSubpath()
                p.drawPath(tri)
        elif self.state in ("wink", "sneaky"):
            p.drawEllipse(QPointF(left_x, eye_y), eye_r * 0.85, eye_r * 1.05)
            p.drawLine(QPointF(right_x - eye_r, eye_y), QPointF(right_x + eye_r, eye_y))
        elif self.state in ("error", "dizzy", "annoyed"):
            for ex in (left_x, right_x):
                p.drawLine(QPointF(ex - eye_r * 0.8, eye_y - eye_r * 0.8), QPointF(ex + eye_r * 0.8, eye_y + eye_r * 0.8))
                p.drawLine(QPointF(ex + eye_r * 0.8, eye_y - eye_r * 0.8), QPointF(ex - eye_r * 0.8, eye_y + eye_r * 0.8))
        elif self.state in ("finished", "approval", "greeting", "sparkle", "hype", "cheering"):
            for ex in (left_x, right_x):
                p.setBrush(Qt.BrushStyle.NoBrush)
                arc = QPainterPath()
                arc.moveTo(ex - eye_r * 0.9, eye_y + eye_r * 0.25)
                arc.quadTo(ex, eye_y - eye_r * 0.9, ex + eye_r * 0.9, eye_y + eye_r * 0.25)
                p.drawPath(arc)
        else:
            scale_y = 1.25 if self.state in ("surprised", "curious", "hungry_file") else 1.08
            p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(QPointF(left_x, eye_y), eye_r * 0.86, eye_r * scale_y)
            p.drawEllipse(QPointF(right_x, eye_y), eye_r * 0.86, eye_r * scale_y)
            p.setBrush(QColor(255, 255, 255, 210))
            p.drawEllipse(QPointF(left_x - eye_r * 0.25, eye_y - eye_r * 0.35), eye_r * 0.22, eye_r * 0.22)
            p.drawEllipse(QPointF(right_x - eye_r * 0.25, eye_y - eye_r * 0.35), eye_r * 0.22, eye_r * 0.22)

        # Open mouth when chasing/trying to eat a dragged file
        if self.state == "hungry_file":
            mouth_open = 0.75 + 0.25 * abs(math.sin(self.t * 10.0))
            p.setBrush(QColor("#E11D48"))
            p.setPen(QPen(QColor("#4C0519"), max(1.5, R * 0.035)))
            p.drawEllipse(QPointF(0, ry * 0.34), R * 0.24, R * 0.24 * mouth_open)

        self._draw_accessory(p, R, rx, ry, left_x, right_x, eye_y)
        self._draw_emotion_motif(p, R, rx, ry)

        if self.state == "sleeping":
            p.setPen(QColor("#64748B"))
            p.setFont(QFont("Segoe UI", max(9, int(R * 0.26)), QFont.Weight.Bold))
            p.drawText(QPointF(rx * 0.55, -ry * 0.65 - math.sin(self.t * 2) * 5), "Zzz")

        p.restore()

    def _draw_accessory(self, p, R, rx, ry, lx, rx_eye, eye_y):
        acc = self.config["accessory"]
        if acc == "none":
            return
        p.save()
        if acc == "crown":
            p.setBrush(QColor("#FBBF24"))
            p.setPen(QPen(QColor("#B45309"), 1.5))
            c = QPainterPath()
            c.moveTo(-R * 0.45, -ry * 0.85)
            c.lineTo(-R * 0.52, -ry * 1.38)
            c.lineTo(-R * 0.18, -ry * 1.12)
            c.lineTo(0, -ry * 1.5)
            c.lineTo(R * 0.18, -ry * 1.12)
            c.lineTo(R * 0.52, -ry * 1.38)
            c.lineTo(R * 0.45, -ry * 0.85)
            c.closeSubpath()
            p.drawPath(c)
        elif acc == "beanie":
            p.setBrush(QColor("#EF4444"))
            p.setPen(QPen(QColor("#991B1B"), 1.5))
            p.drawChord(QRectF(-rx * 0.72, -ry * 1.35, rx * 1.44, ry * 1.05), 0, 180 * 16)
            p.setBrush(QColor("#FFFFFF"))
            p.drawEllipse(QPointF(0, -ry * 1.38), R * 0.16, R * 0.16)
        elif acc == "santa_hat":
            p.setBrush(QColor("#DC2626"))
            p.setPen(Qt.PenStyle.NoPen)
            hat = QPainterPath()
            hat.moveTo(-rx * 0.65, -ry * 0.82)
            hat.quadTo(-R * 0.1, -ry * 1.75, rx * 0.55, -ry * 1.25)
            hat.lineTo(rx * 0.45, -ry * 0.82)
            hat.closeSubpath()
            p.drawPath(hat)
            p.setBrush(QColor("#FFFFFF"))
            p.drawRoundedRect(QRectF(-rx * 0.72, -ry * 0.92, rx * 1.44, R * 0.22), 6, 6)
            p.drawEllipse(QPointF(rx * 0.58, -ry * 1.22), R * 0.16, R * 0.16)
        elif acc == "party_hat":
            p.setBrush(QColor("#8B5CF6"))
            p.setPen(QPen(QColor("#5B21B6"), 1.5))
            tri = QPainterPath()
            tri.moveTo(-R * 0.42, -ry * 0.82)
            tri.lineTo(0, -ry * 1.65)
            tri.lineTo(R * 0.42, -ry * 0.82)
            tri.closeSubpath()
            p.drawPath(tri)
            p.setBrush(QColor("#FDE047"))
            p.drawEllipse(QPointF(0, -ry * 1.68), R * 0.13, R * 0.13)
        elif acc == "witch_hat":
            p.setBrush(QColor("#312E81"))
            p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(QPointF(0, -ry * 0.88), rx * 0.92, R * 0.16)
            tri = QPainterPath()
            tri.moveTo(-R * 0.48, -ry * 0.88)
            tri.lineTo(R * 0.08, -ry * 1.75)
            tri.lineTo(R * 0.48, -ry * 0.88)
            tri.closeSubpath()
            p.drawPath(tri)
        elif acc == "sunglasses":
            p.setBrush(QColor("#0F172A"))
            p.setPen(QPen(QColor("#475569"), 1.8))
            p.drawRoundedRect(QRectF(lx - R * 0.24, eye_y - R * 0.16, R * 0.48, R * 0.30), 6, 6)
            p.drawRoundedRect(QRectF(rx_eye - R * 0.24, eye_y - R * 0.16, R * 0.48, R * 0.30), 6, 6)
            p.drawLine(QPointF(lx + R * 0.24, eye_y - R * 0.04), QPointF(rx_eye - R * 0.24, eye_y - R * 0.04))
        elif acc == "glasses":
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.setPen(QPen(QColor("#334155"), 2.0))
            p.drawEllipse(QPointF(lx, eye_y), R * 0.22, R * 0.22)
            p.drawEllipse(QPointF(rx_eye, eye_y), R * 0.22, R * 0.22)
            p.drawLine(QPointF(lx + R * 0.22, eye_y), QPointF(rx_eye - R * 0.22, eye_y))
        elif acc == "scarf":
            p.setBrush(QColor("#0EA5E9"))
            p.setPen(QPen(QColor("#0369A1"), 1.2))
            p.drawRoundedRect(QRectF(-rx * 0.65, ry * 0.56, rx * 1.3, R * 0.24), 6, 6)
            p.drawRoundedRect(QRectF(R * 0.22, ry * 0.62, R * 0.24, R * 0.48), 5, 5)
        elif acc == "pumpkin":
            p.setBrush(QColor("#F97316"))
            p.setPen(QPen(QColor("#C2410C"), 1.2))
            p.drawEllipse(QPointF(0, -ry * 0.96), R * 0.32, R * 0.22)
            p.setBrush(QColor("#16A34A"))
            p.drawRect(QRectF(-R * 0.06, -ry * 1.22, R * 0.12, R * 0.14))
        elif acc == "bee":
            p.setBrush(QColor("#FACC15"))
            p.setPen(QPen(QColor("#111827"), 1.5))
            p.drawEllipse(QPointF(-R * 0.30, -ry * 1.15), R * 0.10, R * 0.22)
            p.drawEllipse(QPointF(R * 0.30, -ry * 1.15), R * 0.10, R * 0.22)
        p.restore()


def main():
    app = QApplication(sys.argv)
    app.setWindowIcon(make_app_icon())
    app.setQuitOnLastWindowClosed(False)
    pet = MochiPet()
    pet.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
