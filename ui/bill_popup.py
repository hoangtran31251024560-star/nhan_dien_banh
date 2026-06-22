import os
import datetime
import customtkinter as ctk
from PIL import Image
from config import DISPLAY_NAMES
from core.cart_manager import CartManager

QR_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "assets", "images", "qr_code.png")


class BillPopup(ctk.CTkToplevel):

    def __init__(self, master, cart: CartManager, **kwargs):
        super().__init__(master, **kwargs)
        self._cart = cart

        self.title("Hóa Đơn Thanh Toán")
        self.resizable(False, False)
        self.attributes("-topmost", True)
        self._qr_img = None

        self.update_idletasks()
        win_w, win_h = 460, 780
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        x = screen_w - win_w - 20
        y = max(0, (screen_h - win_h) // 2)
        self.geometry(f"{win_w}x{win_h}+{x}+{y}")

        self._build_ui()

    def _build_ui(self):
        header = ctk.CTkFrame(self, corner_radius=0, fg_color="#1a5276")
        header.pack(fill="x")

        ctk.CTkLabel(
            header,
            text="🍞 BAKERY AI",
            font=("Arial", 22, "bold"),
            text_color="white",
        ).pack(pady=(16, 2))

        ctk.CTkLabel(
            header,
            text="HÓA ĐƠN THANH TOÁN",
            font=("Arial", 13),
            text_color="#aed6f1",
        ).pack(pady=(0, 12))

        now = datetime.datetime.now().strftime("%d/%m/%Y  %H:%M")
        ctk.CTkLabel(
            self,
            text=f"📅  {now}",
            font=("Arial", 12),
            text_color="gray",
        ).pack(pady=(12, 4))

        ctk.CTkLabel(self, text="─" * 44, text_color="gray").pack()

        ctk.CTkLabel(
            self,
            text="Chi tiết đơn hàng:",
            font=("Arial", 14, "bold"),
            anchor="w",
        ).pack(padx=24, pady=(8, 4), anchor="w")

        if self._cart.is_empty:
            ctk.CTkLabel(
                self,
                text="(Giỏ hàng trống)",
                font=("Arial", 13),
                text_color="gray",
            ).pack(padx=24, anchor="w")
        else:
            for item, qty in self._cart.items.items():
                price    = self._cart.get_price(item) * qty
                display  = DISPLAY_NAMES.get(item, item)
                row_frame = ctk.CTkFrame(self, fg_color="transparent")
                row_frame.pack(fill="x", padx=24, pady=2)

                ctk.CTkLabel(
                    row_frame,
                    text=f"{display}  ×{qty}",
                    font=("Arial", 13),
                    anchor="w",
                ).pack(side="left")

                ctk.CTkLabel(
                    row_frame,
                    text=f"{price:,} đ",
                    font=("Arial", 13, "bold"),
                    anchor="e",
                ).pack(side="right")

        ctk.CTkLabel(self, text="─" * 44, text_color="gray").pack(pady=8)

        total_frame = ctk.CTkFrame(self, fg_color="transparent")
        total_frame.pack(fill="x", padx=24)

        ctk.CTkLabel(
            total_frame,
            text="TỔNG TIỀN:",
            font=("Arial", 18, "bold"),
            anchor="w",
        ).pack(side="left")

        ctk.CTkLabel(
            total_frame,
            text=f"{self._cart.total:,} VNĐ",
            font=("Arial", 20, "bold"),
            text_color="#27ae60",
            anchor="e",
        ).pack(side="right")

        ctk.CTkLabel(
            self,
            text="Quét mã QR để thanh toán:",
            font=("Arial", 13, "italic"),
            text_color="gray",
        ).pack(pady=(16, 6))

        if os.path.exists(QR_PATH):
            try:
                pil_qr = Image.open(QR_PATH).convert("RGB")
                self._qr_img = ctk.CTkImage(light_image=pil_qr, dark_image=pil_qr,
                                            size=(180, 180))
                ctk.CTkLabel(self, image=self._qr_img, text="").pack(pady=(0, 4))
            except Exception:
                self._qr_fallback()
        else:
            self._qr_fallback()

        ctk.CTkButton(
            self,
            text="✓  Đóng",
            height=44,
            font=("Arial", 14, "bold"),
            fg_color="#2c3e50", hover_color="#1a252f",
            command=self.destroy,
        ).pack(pady=16, padx=24, fill="x")

    def _qr_fallback(self):
        qr_frame = ctk.CTkFrame(self, width=160, height=160,
                                fg_color="#ecf0f1", corner_radius=10)
        qr_frame.pack()
        qr_frame.pack_propagate(False)
        ctk.CTkLabel(qr_frame, text="[QR CODE]",
                     font=("Courier", 14), text_color="#2c3e50"
                     ).place(relx=0.5, rely=0.5, anchor="center")
