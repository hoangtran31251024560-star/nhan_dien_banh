import time
import os
import cv2
import tkinter as tk
from tkinter import filedialog
import customtkinter as ctk
import numpy as np
from PIL import Image, ImageTk

from config import (
    CAMERA_INDEX, CAMERA_WIDTH, CAMERA_HEIGHT,
    CAMERA_FPS_MS, MAX_DISPLAY_WIDTH, CAPTURE_DIR,
)
from core.cart_manager import CartManager
from core.ai_model import AIModel


class CameraView(ctk.CTkFrame):

    def __init__(self, master, cart: CartManager, ai: AIModel, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self._cart = cart
        self._ai   = ai
        self._cap  = None
        self._current_frame  = None
        self._uploaded_frame = None
        self._is_running     = True
        self._show_result    = False

        self._build_ui()
        self._start_camera()

    def _build_ui(self):
        ctk.CTkLabel(
            self,
            text="📷  Nhận Diện Bằng Camera",
            font=("Arial", 24, "bold"),
        ).pack(pady=(14, 2))

        self._status_label = ctk.CTkLabel(
            self,
            text="Hướng bánh vào camera rồi nhấn Chụp Ảnh — hoặc Tải Ảnh Lên ↓",
            font=("Arial", 13),
            text_color="gray",
        )
        self._status_label.pack(pady=(0, 4))

        self._cam_outer = ctk.CTkFrame(self, fg_color="black", corner_radius=10)
        self._cam_outer.pack(fill="both", expand=True, padx=12, pady=4)

        self._video_label = tk.Label(self._cam_outer, bg="black")
        self._video_label.pack(fill="both", expand=True)

        self._result_frame = ctk.CTkFrame(self, corner_radius=10)
        self._result_label = ctk.CTkLabel(
            self._result_frame,
            text="",
            font=("Arial", 14, "bold"),
            wraplength=700,
        )
        self._result_label.pack(pady=8, padx=16)
        self._result_frame.pack_forget()

        self._btn_bar = ctk.CTkFrame(self, fg_color="transparent")
        self._btn_bar.pack(fill="x", side="bottom", pady=(4, 10), padx=12)

        self._btn_capture = ctk.CTkButton(
            self._btn_bar,
            text="📸  Chụp & Nhận Diện",
            height=50, width=210,
            font=("Arial", 14, "bold"),
            fg_color="#0056b3", hover_color="#004494",
            command=self._on_capture_btn,
        )
        self._btn_capture.pack(side="left", padx=(0, 8))

        self._btn_upload = ctk.CTkButton(
            self._btn_bar,
            text="🖼  Tải Ảnh Lên",
            height=50, width=180,
            font=("Arial", 14, "bold"),
            fg_color="#7d3c98", hover_color="#6c3483",
            command=self._upload_image,
        )
        self._btn_upload.pack(side="left", padx=(0, 8))

        self._btn_back = ctk.CTkButton(
            self._btn_bar,
            text="🔄  Quay Lại Camera",
            height=50, width=190,
            font=("Arial", 14, "bold"),
            fg_color="#1e8449", hover_color="#196f3d",
            command=self._resume_live,
        )

        ctk.CTkButton(
            self._btn_bar,
            text="💵  Xuất Hóa Đơn",
            height=50, width=180,
            font=("Arial", 14, "bold"),
            fg_color="#c0392b", hover_color="#922b21",
            command=self._open_bill,
        ).pack(side="right")

    def _start_camera(self):
        self._cap = cv2.VideoCapture(CAMERA_INDEX, cv2.CAP_DSHOW)
        self._cap.set(cv2.CAP_PROP_FRAME_WIDTH,  CAMERA_WIDTH)
        self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)
        self._cap.set(cv2.CAP_PROP_AUTOFOCUS, 1)
        self._update_frame()

    def _update_frame(self):
        if not self._is_running:
            return
        if self._cap is None or not self._cap.isOpened():
            return

        ret, frame = self._cap.read()
        if ret:
            self._current_frame = frame.copy()
            if not self._show_result:
                self._display_bgr(frame)

        self._video_label.after(CAMERA_FPS_MS, self._update_frame)

    def stop_camera(self):
        self._is_running = False
        if self._cap is not None:
            self._cap.release()
            self._cap = None

    def _display_bgr(self, frame_bgr: np.ndarray):
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        self._display_pil(Image.fromarray(rgb))

    def _display_pil(self, pil_img: Image.Image):
        w, h   = pil_img.size
        max_w  = MAX_DISPLAY_WIDTH
        max_h  = 520
        scale  = min(max_w / w, max_h / h, 1.0)
        nw, nh = int(w * scale), int(h * scale)
        if scale < 1.0:
            pil_img = pil_img.resize((nw, nh), Image.Resampling.LANCZOS)
        imgtk = ImageTk.PhotoImage(image=pil_img)
        self._video_label.imgtk = imgtk
        self._video_label.configure(image=imgtk)

    def _on_capture_btn(self):
        if self._show_result:
            self._resume_live()
            return

        if self._current_frame is None:
            self._set_status("Chua co anh tu camera!", "orange")
            return

        os.makedirs(CAPTURE_DIR, exist_ok=True)
        timestamp = int(time.time())
        filename  = f"camera_{timestamp}.jpg"
        path      = os.path.join(CAPTURE_DIR, filename)
        cv2.imwrite(path, self._current_frame, [cv2.IMWRITE_JPEG_QUALITY, 95])

        self._video_label.configure(bg="white")
        self.after(120, lambda: self._video_label.configure(bg="black"))

        if not self._ai.is_loaded:
            self._set_status("Model AI chua tai duoc!", "red")
            return

        try:
            pil_img = Image.open(path).convert("RGB")
        except Exception as e:
            self._set_status(f"Loi doc anh: {e}", "red")
            return

        frame_from_file = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)

        self._show_result = True
        self._display_pil(pil_img)
        self._video_label.configure(bg="#1a1a2e")
        self._show_back_btn()
        self._btn_capture.configure(text="📸  Chụp & Nhận Diện")

        self._set_status(f"Da luu: {filename}  |  Dang tu dong nhan dien...", "gray")
        self.after(300, lambda: self._run_prediction(frame_from_file))

    def _upload_image(self):
        file_path = filedialog.askopenfilename(
            title="Chon anh banh de nhan dien",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png *.bmp *.webp *.tiff"),
                ("All files", "*.*"),
            ],
        )
        if not file_path:
            return

        try:
            pil_img = Image.open(file_path).convert("RGB")
        except Exception as e:
            self._set_status(f"Khong mo duoc anh: {e}", "red")
            return

        self._uploaded_frame = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)

        self._show_result = True
        self._display_pil(pil_img)
        self._video_label.configure(bg="#1a1a2e")
        self._show_back_btn()
        self._btn_capture.configure(text="📸  Chụp & Nhận Diện")

        self._set_status(f"Da tai: {os.path.basename(file_path)}", "gray")

        if self._ai.is_loaded:
            self._set_status("Dang tu dong nhan dien...", "gray")
            self.after(300, lambda: self._run_prediction(self._uploaded_frame.copy()))
        else:
            self._set_status("Model AI chua tai duoc!", "red")

    def _run_prediction(self, frame_bgr: np.ndarray):
        annotated, results = self._ai.detect_and_draw(frame_bgr)

        self._show_result = True
        self._display_bgr(annotated)
        self._show_back_btn()

        hits   = [(lbl, conf) for (lbl, conf) in results if lbl is not None]
        misses = [(lbl, conf) for (lbl, conf) in results if lbl is None]

        if hits:
            for label, confidence in hits:
                self._cart.add(label)
            names       = ", ".join(f"{lbl} ({conf:.0%})" for lbl, conf in hits)
            miss_note   = f"  |  low: {len(misses)}" if misses else ""
            banner_text = f"OK  {names}{miss_note}  -  Da them {len(hits)} banh!"
            banner_color = "#1e8449"
            self._set_status(f"Nhan dien: {names}", "#27ae60")
        else:
            avg_conf    = sum(c for _, c in results) / len(results) if results else 0.0
            banner_text = f"? Khong nhan ra ({avg_conf:.0%})  -  Thu lai goc khac"
            banner_color = "#784212"
            self._set_status(f"Do tu tin thap ({avg_conf:.0%}) - Thu lai.", "#e67e22")

        self._result_label.configure(text=banner_text, text_color="white")
        self._result_frame.configure(fg_color=banner_color)
        self._result_frame.pack(fill="x", padx=12, pady=(2, 0),
                                before=self._btn_bar)

    def _resume_live(self):
        self._show_result    = False
        self._uploaded_frame = None
        self._video_label.configure(bg="black")
        self._result_frame.pack_forget()
        self._hide_back_btn()
        self._btn_capture.configure(text="📸  Chụp & Nhận Diện")
        self._set_status(
            "Huong banh vao camera roi nhan Chup Anh - hoac Tai Anh Len", "gray"
        )

    def _show_back_btn(self):
        if not self._btn_back.winfo_ismapped():
            self._btn_back.pack(side="left", padx=(0, 8),
                                in_=self._btn_bar)

    def _hide_back_btn(self):
        if self._btn_back.winfo_ismapped():
            self._btn_back.pack_forget()

    def _set_status(self, msg: str, color: str = "gray"):
        self._status_label.configure(text=msg, text_color=color)

    def _open_bill(self):
        self.event_generate("<<ShowBill>>")
