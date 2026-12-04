# main.py
import os
import tempfile
import time

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Line, Ellipse, RoundedRectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.camera import Camera
from kivy.uix.filechooser import FileChooserIconView
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import ScreenManager, Screen, FadeTransition
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget
from kivy.utils import platform

from inference import PotatoDiseasePredictor
from recommendation import DISEASE_INFO, get_recommendation

# ==========================================
# KONFIGURASI FILE MODEL
# ==========================================
MODEL_FILENAME = "model.tflite"

# ==========================================
# TEMA WARNA POTATO LEAF AI
# ==========================================
GREEN_DARK = (0.07, 0.25, 0.16, 1)
GREEN = (0.12, 0.39, 0.24, 1)
GREEN_HOVER = (0.09, 0.31, 0.19, 1)
GREEN_LIGHT = (0.22, 0.49, 0.32, 1)
GREEN_PALE = (0.92, 0.97, 0.93, 1)
CARD_SOFT = (0.96, 0.99, 0.96, 1)

ACCENT_ORANGE = (0.85, 0.45, 0.12, 1)
ACCENT_ORANGE_HOVER = (0.72, 0.36, 0.08, 1)

DANGER_RED = (0.82, 0.20, 0.20, 0.95)
DANGER_RED_HOVER = (0.65, 0.14, 0.14, 1)

WHITE = (1, 1, 1, 1)
DARK = (0.13, 0.20, 0.15, 1)
GRAY = (0.40, 0.47, 0.42, 1)
BORDER_LIGHT = (0.82, 0.90, 0.84, 1)


# ==========================================
# FUNGSI BANTUAN PERIZINAN & PATH ANDROID
# ==========================================
def request_android_permissions(callback=None):
    """Meminta izin kamera dan penyimpanan/galeri saat dijalankan di HP Android."""
    if platform != "android":
        if callback:
            callback(True)
        return

    try:
        from android.permissions import request_permissions, Permission

        permissions = [
            Permission.CAMERA,
            Permission.READ_EXTERNAL_STORAGE,
            Permission.WRITE_EXTERNAL_STORAGE,
        ]
        # Dukungan izin media untuk Android 13 (API 33) ke atas
        if hasattr(Permission, "READ_MEDIA_IMAGES"):
            permissions.append(Permission.READ_MEDIA_IMAGES)

        def _on_perm_result(perms, grants):
            if callback:
                callback(all(grants))

        request_permissions(permissions, _on_perm_result)
    except Exception as e:
        print(f"Peringatan izin Android: {e}")
        if callback:
            callback(False)


def get_gallery_initial_path():
    """Menentukan folder awal galeri yang sesuai untuk Android maupun Desktop."""
    if platform == "android":
        candidate_paths = [
            "/storage/emulated/0/DCIM/Camera",
            "/storage/emulated/0/DCIM",
            "/storage/emulated/0/Pictures",
            "/storage/emulated/0/Download",
            "/storage/emulated/0",
        ]
        for path in candidate_paths:
            if os.path.exists(path) and os.access(path, os.R_OK):
                return path
        return "/sdcard"

    pic_dir = os.path.expanduser("~/Pictures")
    return pic_dir if os.path.exists(pic_dir) else os.path.expanduser("~")


# ==========================================
# KOMPONEN PANEL MEMBULAT
# ==========================================
class RoundedPanel(BoxLayout):
    def __init__(self, bg_color=WHITE, border_color=None, radius=18, **kwargs):
        super().__init__(**kwargs)
        self.bg_color = bg_color
        self.border_color = border_color
        self.radius = radius

        with self.canvas.before:
            self.bg_color_instruction = Color(*bg_color)
            self.bg_rect = RoundedRectangle(
                pos=self.pos, size=self.size, radius=[radius]
            )
            if border_color:
                Color(*border_color)
                self.border_line = Line(
                    rounded_rectangle=(self.x, self.y, self.width, self.height, radius),
                    width=1.2
                )
        self.bind(pos=self.update_bg, size=self.update_bg)

    def update_bg(self, *args):
        self.bg_rect.pos = self.pos
        self.bg_rect.size = self.size
        if self.border_color:
            self.border_line.rounded_rectangle = (
                self.x, self.y, self.width, self.height, self.radius
            )


# ==========================================
# TOMBOL BULAT 'X' UNTUK RESET FOTO
# ==========================================
class CloseCircleButton(ButtonBehavior, Widget):
    def __init__(self, **kwargs):
        super().__init__(size_hint=(None, None), size=(34, 34), **kwargs)
        self.bg_color = DANGER_RED
        self.bind(pos=self.draw_btn, size=self.draw_btn)

    def draw_btn(self, *args):
        self.canvas.clear()
        x, y = self.pos
        w, h = self.size
        cx = x + w / 2
        cy = y + h / 2
        r = min(w, h) * 0.22

        with self.canvas:
            Color(*self.bg_color)
            Ellipse(pos=self.pos, size=self.size)

            Color(*WHITE)
            Line(circle=(cx, cy, w / 2 - 1), width=1.3)

            Line(points=[cx - r, cy - r, cx + r, cy + r], width=2.2, cap="round")
            Line(points=[cx - r, cy + r, cx + r, cy - r], width=2.2, cap="round")

    def on_press(self):
        self.bg_color = DANGER_RED_HOVER
        self.draw_btn()

    def on_release(self):
        self.bg_color = DANGER_RED
        self.draw_btn()


# ==========================================
# FUNGSI LABEL RESPONSIF
# ==========================================
def make_label(text, size=14, color=DARK, bold=False, halign="left"):
    label = Label(
        text=text,
        font_size=f"{size}sp",
        color=color,
        bold=bold,
        halign=halign,
        valign="top",
        size_hint_y=None
    )
    label.bind(
        width=lambda obj, w: setattr(obj, "text_size", (w, None)),
        texture_size=lambda obj, ts: setattr(obj, "height", ts[1] + 4)
    )
    return label


# ==========================================
# TOMBOL MODERN MEMBULAT
# ==========================================
class ModernButton(ButtonBehavior, BoxLayout):
    def __init__(self, text, bg_color=GREEN, press_color=GREEN_HOVER, height=50, **kwargs):
        super().__init__(
            size_hint_y=None,
            height=height,
            padding=[10, 0],
            **kwargs
        )
        self.normal_color = bg_color
        self.press_color = press_color

        with self.canvas.before:
            self.bg_inst = Color(*bg_color)
            self.rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[14])

        self.bind(pos=self._update_rect, size=self._update_rect)

        self.label = Label(
            text=text,
            font_size="13sp",
            bold=True,
            color=WHITE,
            halign="center",
            valign="middle"
        )
        self.add_widget(self.label)

    def _update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

    def on_press(self):
        self.bg_inst.rgba = self.press_color

    def on_release(self):
        self.bg_inst.rgba = self.normal_color


# ==========================================
# WRAPPER HALAMAN DENGAN SCROLLVIEW
# ==========================================
def create_scrollable_page():
    scroll = ScrollView(do_scroll_x=False, bar_width=4)
    layout = BoxLayout(
        orientation="vertical",
        padding=[20, 18, 20, 24],
        spacing=14,
        size_hint_y=None
    )
    layout.bind(minimum_height=layout.setter("height"))
    scroll.add_widget(layout)
    return scroll, layout


# ==========================================
# TAB 1: HALAMAN HOME
# ==========================================
class HomeScreen(Screen):
    def __init__(self, switch_tab_callback, **kwargs):
        super().__init__(**kwargs)
        self.switch_tab = switch_tab_callback

        scroll, layout = create_scrollable_page()

        layout.add_widget(make_label("Selamat Datang!", 23, GREEN_DARK, True))
        layout.add_widget(make_label(
            "Periksa kesehatan tanaman kentang Anda secara instan dengan kecerdasan buatan.",
            13, GRAY
        ))

        card = RoundedPanel(
            bg_color=WHITE,
            border_color=BORDER_LIGHT,
            radius=20,
            orientation="vertical",
            padding=18,
            spacing=14,
            size_hint_y=None
        )
        card.bind(minimum_height=card.setter("height"))

        card.add_widget(make_label("DETEKSI PENYAKIT DAUN", 16, GREEN, True))

        image_path = os.path.join(
            os.path.dirname(__file__), "assets", "images", "daun_kentang.jpg"
        )
        if os.path.exists(image_path):
            preview = Image(
                source=image_path,
                size_hint_y=None,
                height=130,
                allow_stretch=True,
                keep_ratio=True
            )
            card.add_widget(preview)
        else:
            info_box = RoundedPanel(
                bg_color=GREEN_PALE,
                radius=14,
                padding=14,
                size_hint_y=None,
                height=95
            )
            info_box.add_widget(Label(
                text="Arahkan kamera ke daun kentang atau\npilih foto dari galeri HP Anda.",
                font_size="13sp",
                color=GREEN_DARK,
                halign="center",
                valign="middle"
            ))
            card.add_widget(info_box)

        start_btn = ModernButton(
            text="MULAI CEK DAUN SEKARANG",
            height=54
        )
        start_btn.bind(on_release=lambda *_: self.switch_tab("scan"))
        card.add_widget(start_btn)

        layout.add_widget(card)

        tips_card = RoundedPanel(
            bg_color=CARD_SOFT,
            border_color=BORDER_LIGHT,
            radius=16,
            orientation="vertical",
            padding=15,
            spacing=6,
            size_hint_y=None
        )
        tips_card.bind(minimum_height=tips_card.setter("height"))
        tips_card.add_widget(make_label("Tips Agar Hasil Akurat:", 14, GREEN_DARK, True))
        tips_card.add_widget(make_label(
            "1. Foto 1 helai daun secara dekat & fokus.\n"
            "2. Pastikan cahaya cukup terang (hindari bayangan).\n"
            "3. Posisikan bercak penyakit menghadap kamera.",
            12, DARK
        ))
        layout.add_widget(tips_card)

        layout.add_widget(make_label(
            "Status: Mode Offline Siap Digunakan",
            11, GRAY, halign="center"
        ))

        self.add_widget(scroll)


# ==========================================
# TAB 2: HALAMAN PINDAI
# ==========================================
class ScanScreen(Screen):
    def __init__(self, predictor, **kwargs):
        super().__init__(**kwargs)
        self.predictor = predictor
        self.selected_image_path = None
        self.camera_widget = None
        self.camera_available = False

        scroll, layout = create_scrollable_page()

        layout.add_widget(make_label("Pindai Daun Kentang", 22, GREEN_DARK, True))
        layout.add_widget(make_label(
            "Arahkan kamera ke daun lalu tekan Jepret, atau pilih dari galeri.",
            13, GRAY
        ))

        self.card = RoundedPanel(
            bg_color=WHITE,
            border_color=BORDER_LIGHT,
            orientation="vertical",
            radius=18,
            padding=16,
            spacing=12,
            size_hint_y=None
        )
        self.card.bind(minimum_height=self.card.setter("height"))

        self.viewport_wrapper = FloatLayout(
            size_hint_y=None,
            height=250
        )

        self.viewport = RoundedPanel(
            bg_color=(0.11, 0.16, 0.13, 1),
            border_color=GREEN_LIGHT,
            radius=14,
            padding=6,
            size_hint=(1, 1),
            pos_hint={"x": 0, "y": 0}
        )

        self.fallback_label = Label(
            text="Kamera belum aktif atau tidak terdeteksi.\nSilakan pilih gambar melalui tombol GALERI.",
            font_size="13sp",
            color=(0.82, 0.92, 0.85, 1),
            halign="center",
            valign="middle"
        )

        self.preview_image = Image(
            allow_stretch=True,
            keep_ratio=True
        )

        self.close_x_btn = CloseCircleButton(
            pos_hint={"right": 0.97, "top": 0.96}
        )
        self.close_x_btn.bind(on_release=self.reset_scan)

        self.viewport_wrapper.add_widget(self.viewport)
        self.card.add_widget(self.viewport_wrapper)

        self.status_label = make_label(
            "Kamera siap • Arahkan ke daun kentang", 12, GRAY, halign="center"
        )
        self.card.add_widget(self.status_label)

        action_row = BoxLayout(
            orientation="horizontal",
            spacing=10,
            size_hint_y=None,
            height=48
        )

        self.capture_btn = ModernButton(
            text="JEPRET FOTO",
            bg_color=GREEN,
            press_color=GREEN_HOVER,
            size_hint_x=0.60
        )
        self.capture_btn.bind(on_release=self.capture_from_camera)

        self.gallery_btn = ModernButton(
            text="GALERI",
            bg_color=GREEN_LIGHT,
            press_color=GREEN_DARK,
            size_hint_x=0.40
        )
        self.gallery_btn.bind(on_release=self.open_file_chooser)

        action_row.add_widget(self.capture_btn)
        action_row.add_widget(self.gallery_btn)
        self.card.add_widget(action_row)

        self.analyze_btn = ModernButton(
            text="ANALISIS PENYAKIT SEKARANG",
            bg_color=ACCENT_ORANGE,
            press_color=ACCENT_ORANGE_HOVER,
            height=52
        )
        self.analyze_btn.bind(on_release=self.start_analysis_process)

        layout.add_widget(self.card)
        self.add_widget(scroll)

    def _init_camera(self):
        if self.camera_widget is not None:
            return
        try:
            self.camera_widget = Camera(
                index=0,
                resolution=(640, 480),
                play=False,
                allow_stretch=True,
                keep_ratio=True
            )
            self.camera_available = True
        except Exception:
            self.camera_widget = None
            self.camera_available = False

    def start_live_camera(self):
        def _after_permission(granted):
            self._init_camera()
            self.viewport.clear_widgets()

            if self.camera_available and self.camera_widget is not None:
                self.viewport.bg_color_instruction.rgba = (0.08, 0.12, 0.09, 1)
                self.viewport.add_widget(self.camera_widget)
                self.camera_widget.play = True
                self.status_label.text = "Kamera aktif • Arahkan ke daun lalu tekan JEPRET FOTO"
                self.status_label.color = GRAY
            else:
                self.viewport.bg_color_instruction.rgba = (0.11, 0.16, 0.13, 1)
                self.viewport.add_widget(self.fallback_label)
                self.status_label.text = "Gunakan tombol GALERI untuk memilih foto daun"
                self.status_label.color = GRAY

        request_android_permissions(
            callback=lambda granted: Clock.schedule_once(lambda dt: _after_permission(granted), 0)
        )

    def stop_live_camera(self):
        if self.camera_widget is not None:
            self.camera_widget.play = False

    def on_enter(self, *args):
        if not self.selected_image_path:
            self.start_live_camera()

    def on_leave(self, *args):
        self.stop_live_camera()

    def _show_captured_or_selected_image(self, file_path, source_text):
        self.stop_live_camera()
        self.selected_image_path = file_path

        self.viewport.clear_widgets()
        self.viewport.bg_color_instruction.rgba = GREEN_PALE
        self.preview_image.source = file_path
        self.preview_image.reload()
        self.viewport.add_widget(self.preview_image)

        if self.close_x_btn.parent is None:
            self.viewport_wrapper.add_widget(self.close_x_btn)

        self.status_label.text = source_text
        self.status_label.color = GREEN_DARK

        if self.analyze_btn.parent is None:
            self.card.add_widget(self.analyze_btn)

    def capture_from_camera(self, *args):
        if self.selected_image_path is not None:
            self.reset_scan()
            return

        if not self.camera_available or self.camera_widget is None or not self.camera_widget.play:
            info = BoxLayout(orientation="vertical", padding=16, spacing=12)
            info.add_widget(Label(
                text="Kamera tidak tersedia atau izin kamera belum diberikan.\nSilakan pilih gambar melalui tombol GALERI.",
                halign="center",
                font_size="13sp"
            ))
            ok_btn = ModernButton(text="MENGERTI")
            info.add_widget(ok_btn)
            popup = Popup(title="Info Kamera", content=info, size_hint=(0.85, 0.36))
            ok_btn.bind(on_release=popup.dismiss)
            popup.open()
            return

        temp_dir = tempfile.gettempdir()
        filename = f"potato_capture_{int(time.time())}.png"
        save_path = os.path.join(temp_dir, filename)

        self.camera_widget.export_to_png(save_path)
        self._show_captured_or_selected_image(
            save_path,
            f"Hasil kamera siap: {filename}"
        )

    def reset_scan(self, *args):
        self.selected_image_path = None
        self.preview_image.source = ""

        if self.close_x_btn.parent is not None:
            self.viewport_wrapper.remove_widget(self.close_x_btn)

        if self.analyze_btn.parent is not None:
            self.card.remove_widget(self.analyze_btn)

        self.start_live_camera()

    def open_file_chooser(self, *args):
        def _show_chooser(granted):
            popup_content = BoxLayout(orientation="vertical", spacing=10, padding=10)

            start_dir = get_gallery_initial_path()

            file_chooser = FileChooserIconView(
                path=start_dir,
                filters=["*.png", "*.jpg", "*.jpeg", "*.PNG", "*.JPG", "*.JPEG", "*.webp"]
            )

            btn_row = BoxLayout(size_hint_y=None, height=46, spacing=10)
            cancel_btn = ModernButton(text="BATAL", bg_color=GRAY, press_color=DARK)
            select_btn = ModernButton(text="PILIH FOTO", bg_color=GREEN, press_color=GREEN_HOVER)

            btn_row.add_widget(cancel_btn)
            btn_row.add_widget(select_btn)

            popup_content.add_widget(file_chooser)
            popup_content.add_widget(btn_row)

            popup = Popup(
                title="Pilih Gambar Daun dari Galeri",
                title_size="15sp",
                content=popup_content,
                size_hint=(0.94, 0.85),
                auto_dismiss=False
            )

            cancel_btn.bind(on_release=popup.dismiss)
            select_btn.bind(
                on_release=lambda *_: self.on_file_selected(file_chooser.selection, popup)
            )
            file_chooser.bind(
                on_submit=lambda inst, sel, touch: self.on_file_selected(sel, popup)
            )
            popup.open()

        request_android_permissions(
            callback=lambda granted: Clock.schedule_once(lambda dt: _show_chooser(granted), 0)
        )

    def on_file_selected(self, selection, popup):
        if not selection or not os.path.isfile(selection[0]):
            return

        file_path = selection[0]
        popup.dismiss()
        self._show_captured_or_selected_image(
            file_path,
            f"Dari galeri: {os.path.basename(file_path)}"
        )

    def start_analysis_process(self, *args):
        if not self.selected_image_path:
            return

        self.analyze_btn.label.text = "MEMPROSES K-MEANS & AI..."
        Clock.schedule_once(self._execute_ai_prediction, 0.1)

    def _execute_ai_prediction(self, dt):
        try:
            result = self.predictor.predict(self.selected_image_path)
            self._show_diagnosis_popup(result)
        except Exception as err:
            self._show_error_popup(str(err))
        finally:
            self.analyze_btn.label.text = "ANALISIS PENYAKIT SEKARANG"

    def _show_diagnosis_popup(self, result):
        label = result["label"]
        confidence = result["confidence"]
        seg_path = result["segmented_path"]
        all_scores = result["all_scores"]
        advice = get_recommendation(label)

        is_healthy = "Healthy" in label
        status_color = GREEN if is_healthy else DANGER_RED

        scroll = ScrollView(do_scroll_x=False)
        content = BoxLayout(
            orientation="vertical",
            spacing=12,
            padding=14,
            size_hint_y=None
        )
        content.bind(minimum_height=content.setter("height"))

        img_grid = GridLayout(cols=2, spacing=8, size_hint_y=None, height=130)

        orig_box = BoxLayout(orientation="vertical", spacing=4)
        orig_box.add_widget(Image(source=self.selected_image_path, allow_stretch=True, keep_ratio=True))
        orig_box.add_widget(Label(text="Foto Asli", font_size="11sp", size_hint_y=None, height=18))

        seg_box = BoxLayout(orientation="vertical", spacing=4)
        seg_img = Image(source=seg_path, allow_stretch=True, keep_ratio=True)
        seg_img.reload()
        seg_box.add_widget(seg_img)
        seg_box.add_widget(Label(text="K-Means (k=2)", font_size="11sp", size_hint_y=None, height=18))

        img_grid.add_widget(orig_box)
        img_grid.add_widget(seg_box)
        content.add_widget(img_grid)

        diag_panel = RoundedPanel(
            bg_color=GREEN_PALE if is_healthy else (1, 0.94, 0.93, 1),
            border_color=status_color,
            radius=12,
            orientation="vertical",
            padding=12,
            spacing=4,
            size_hint_y=None
        )
        diag_panel.bind(minimum_height=diag_panel.setter("height"))
        diag_panel.add_widget(make_label("HASIL DETEKSI:", 11, GRAY, True))
        diag_panel.add_widget(make_label(label, 16, status_color, True))
        diag_panel.add_widget(make_label(f"Tingkat Keyakinan AI: {confidence:.1f}%", 13, DARK, True))
        content.add_widget(diag_panel)

        scores_panel = RoundedPanel(
            bg_color=CARD_SOFT,
            border_color=BORDER_LIGHT,
            radius=12,
            orientation="vertical",
            padding=10,
            spacing=3,
            size_hint_y=None
        )
        scores_panel.bind(minimum_height=scores_panel.setter("height"))
        scores_panel.add_widget(make_label("Rincian Probabilitas:", 12, GREEN_DARK, True))
        for cls_name, score in all_scores:
            scores_panel.add_widget(make_label(f"• {cls_name}: {score:.1f}%", 11, DARK))
        content.add_widget(scores_panel)

        advice_panel = RoundedPanel(
            bg_color=WHITE,
            border_color=BORDER_LIGHT,
            radius=12,
            orientation="vertical",
            padding=12,
            spacing=6,
            size_hint_y=None
        )
        advice_panel.bind(minimum_height=advice_panel.setter("height"))
        advice_panel.add_widget(make_label("Rekomendasi Penanganan:", 13, GREEN_DARK, True))
        advice_panel.add_widget(make_label(advice, 12, DARK))
        content.add_widget(advice_panel)

        close_btn = ModernButton(text="SELESAI", height=46)
        content.add_widget(close_btn)

        scroll.add_widget(content)

        popup = Popup(
            title="Hasil Analisis Potato Leaf AI",
            title_size="15sp",
            content=scroll,
            size_hint=(0.92, 0.88)
        )
        close_btn.bind(on_release=popup.dismiss)
        popup.open()

    def _show_error_popup(self, message):
        box = BoxLayout(orientation="vertical", padding=16, spacing=12)
        err_lbl = Label(
            text=message,
            halign="center",
            valign="middle",
            font_size="13sp"
        )
        err_lbl.bind(size=lambda obj, v: setattr(obj, "text_size", v))
        box.add_widget(err_lbl)

        ok_btn = ModernButton(text="MENGERTI", bg_color=DANGER_RED, press_color=DANGER_RED_HOVER)
        box.add_widget(ok_btn)

        popup = Popup(
            title="Perhatian",
            content=box,
            size_hint=(0.88, 0.45)
        )
        ok_btn.bind(on_release=popup.dismiss)
        popup.open()


# ==========================================
# TAB 3: HALAMAN INFO & PANDUAN
# ==========================================
class InfoScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        scroll, layout = create_scrollable_page()

        layout.add_widget(make_label("Informasi & Panduan", 22, GREEN_DARK, True))
        layout.add_widget(make_label(
            "Kenali gejala penyakit daun kentang dan cara kerja sistem identifikasi kecerdasan buatan.",
            13, GRAY
        ))

        disease_card = RoundedPanel(
            bg_color=WHITE,
            border_color=BORDER_LIGHT,
            orientation="vertical",
            radius=18,
            padding=18,
            spacing=12,
            size_hint_y=None
        )
        disease_card.bind(minimum_height=disease_card.setter("height"))

        disease_card.add_widget(make_label("Jenis Kondisi Daun", 16, GREEN, True))

        for idx, (title, detail) in enumerate(DISEASE_INFO.items(), start=1):
            disease_card.add_widget(make_label(f"{idx}. {title}", 14, GREEN_DARK, True))
            disease_card.add_widget(make_label(detail["summary"], 13, DARK))

        layout.add_widget(disease_card)

        about_card = RoundedPanel(
            bg_color=CARD_SOFT,
            border_color=BORDER_LIGHT,
            orientation="vertical",
            radius=18,
            padding=18,
            spacing=8,
            size_hint_y=None
        )
        about_card.bind(minimum_height=about_card.setter("height"))

        about_card.add_widget(make_label("Tentang Aplikasi", 15, GREEN, True))
        about_card.add_widget(make_label(
            "Kawan Batani menggunakan algoritma segmentasi K-Means (k=2) dan Convolutional Neural Network untuk mendeteksi penyakti daun kentang.",
            12, GRAY
        ))

        layout.add_widget(about_card)
        self.add_widget(scroll)


# ==========================================
# IKON VEKTOR BOTTOM NAVIGATION (HOME, PINDAI, INFO)
# ==========================================
class NavIcon(Widget):
    def __init__(self, icon_type, **kwargs):
        super().__init__(**kwargs)
        self.icon_type = icon_type
        self.icon_color = WHITE
        self.bind(pos=self.draw_icon, size=self.draw_icon)

    def set_color(self, color):
        self.icon_color = color
        self.draw_icon()

    def draw_icon(self, *args):
        self.canvas.clear()
        x, y = self.pos
        w, h = self.size
        cx = x + w / 2
        cy = y + h / 2
        s = min(w, h) * 0.34

        with self.canvas:
            Color(*self.icon_color)

            if self.icon_type == "home":
                Line(points=[cx - s, cy, cx, cy + s, cx + s, cy], width=2.2, cap="round", joint="round")
                Line(rectangle=(cx - s * 0.72, cy - s, s * 1.44, s * 1.15), width=2.2)
                Line(
                    points=[cx - s * 0.20, cy - s, cx - s * 0.20, cy - s * 0.30, cx + s * 0.20, cy - s * 0.30, cx + s * 0.20, cy - s],
                    width=2
                )
            elif self.icon_type == "scan":
                Line(rectangle=(cx - s, cy - s * 0.62, s * 2, s * 1.35), width=2.2)
                Line(
                    points=[cx - s * 0.48, cy + s * 0.73, cx - s * 0.30, cy + s * 0.95, cx + s * 0.30, cy + s * 0.95, cx + s * 0.48, cy + s * 0.73],
                    width=2
                )
                Line(circle=(cx, cy + s * 0.03, s * 0.40), width=2)
            elif self.icon_type == "info":
                Line(circle=(cx, cy, s), width=2.2)
                Line(points=[cx, cy + s * 0.15, cx, cy - s * 0.38], width=2.5, cap="round")
                Ellipse(pos=(cx - s * 0.09, cy + s * 0.48), size=(s * 0.18, s * 0.18))


# ==========================================
# ITEM MENU BOTTOM NAVIGATION
# ==========================================
class NavigationItem(BoxLayout):
    def __init__(self, title, icon_type, callback, **kwargs):
        super().__init__(orientation="vertical", spacing=2, padding=[4, 6], **kwargs)
        self.callback = callback

        with self.canvas.before:
            self.bg_color_instruction = Color(*GREEN_DARK)
            self.bg_rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[12])

        self.bind(pos=self.update_background, size=self.update_background)

        self.icon = NavIcon(icon_type=icon_type, size_hint=(1, 0.60))
        self.label = Label(
            text=title, font_size="12sp", bold=True, color=WHITE, size_hint=(1, 0.40)
        )

        self.add_widget(self.icon)
        self.add_widget(self.label)

    def update_background(self, *args):
        self.bg_rect.pos = self.pos
        self.bg_rect.size = self.size

    def set_active(self, active):
        if active:
            self.bg_color_instruction.rgba = GREEN_PALE
            self.icon.set_color(GREEN_DARK)
            self.label.color = GREEN_DARK
        else:
            self.bg_color_instruction.rgba = GREEN_DARK
            self.icon.set_color(WHITE)
            self.label.color = WHITE

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            self.callback()
            return True
        return super().on_touch_down(touch)


# ==========================================
# APLIKASI UTAMA
# ==========================================
class PotatoLeafApp(App):
    def build(self):
        # Atur ukuran jendela hanya saat pengujian di desktop (bukan Android)
        if platform != "android":
            Window.size = (400, 720)
        Window.clearcolor = GREEN_PALE

        # Minta izin kamera & penyimpanan sejak aplikasi pertama kali dibuka
        request_android_permissions()

        model_path = os.path.join(
            os.path.dirname(__file__), "models", MODEL_FILENAME
        )
        self.predictor = PotatoDiseasePredictor(model_path, k_clusters=2)

        root = BoxLayout(orientation="vertical", spacing=0)

        header = BoxLayout(
            orientation="vertical", padding=[20, 10], size_hint_y=None, height=76
        )
        with header.canvas.before:
            Color(*GREEN_DARK)
            header.bg = RoundedRectangle(pos=header.pos, size=header.size, radius=[0])
        header.bind(
            pos=lambda obj, v: setattr(obj.bg, "pos", v),
            size=lambda obj, v: setattr(obj.bg, "size", v)
        )

        title_lbl = Label(
            text="[b]KAWAN BATANI[/b]",
            markup=True, font_size="20sp", color=WHITE, halign="left", valign="bottom"
        )
        title_lbl.bind(size=lambda obj, v: setattr(obj, "text_size", v))

        sub_lbl = Label(
            text="Asisten Deteksi Penyakit Kentang",
            font_size="11sp", color=(0.78, 0.90, 0.81, 1), halign="left", valign="top"
        )
        sub_lbl.bind(size=lambda obj, v: setattr(obj, "text_size", v))

        header.add_widget(title_lbl)
        header.add_widget(sub_lbl)

        self.manager = ScreenManager(transition=FadeTransition(duration=0.15))
        self.manager.add_widget(HomeScreen(name="home", switch_tab_callback=self.change_screen))
        self.manager.add_widget(ScanScreen(name="scan", predictor=self.predictor))
        self.manager.add_widget(InfoScreen(name="info"))

        navbar = GridLayout(
            cols=3, size_hint_y=None, height=76, spacing=8, padding=[10, 6]
        )
        with navbar.canvas.before:
            Color(*GREEN_DARK)
            navbar.bg = RoundedRectangle(pos=navbar.pos, size=navbar.size, radius=[0])
        navbar.bind(
            pos=lambda obj, v: setattr(obj.bg, "pos", v),
            size=lambda obj, v: setattr(obj.bg, "size", v)
        )

        self.nav_buttons = {}
        menus = [
            ("HOME", "home"),
            ("PINDAI", "scan"),
            ("INFO", "info")
        ]

        for title, screen_name in menus:
            item = NavigationItem(
                title=title,
                icon_type=screen_name,
                callback=lambda name=screen_name: self.change_screen(name)
            )
            navbar.add_widget(item)
            self.nav_buttons[screen_name] = item

        root.add_widget(header)
        root.add_widget(self.manager)
        root.add_widget(navbar)

        self.update_navbar("home")
        return root

    def change_screen(self, screen_name):
        self.manager.current = screen_name
        self.update_navbar(screen_name)

    def update_navbar(self, active_screen):
        for name, item in self.nav_buttons.items():
            item.set_active(name == active_screen)


if __name__ == "__main__":
    PotatoLeafApp().run()