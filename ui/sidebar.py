import customtkinter as ctk
from core.cart_manager import CartManager


class Sidebar(ctk.CTkFrame):

    def __init__(self, master, cart: CartManager,
                 on_menu_click, on_camera_click, on_bill_click,
                 **kwargs):
        super().__init__(master, corner_radius=0, **kwargs)
        self._cart = cart
        self._on_menu   = on_menu_click
        self._on_camera = on_camera_click
        self._on_bill   = on_bill_click

        self._build_ui()

        self._cart.subscribe(self._refresh_cart)

    def _build_ui(self):
        ctk.CTkLabel(
            self, text="🍞 BAKERY AI",
            font=("Arial", 20, "bold"),
        ).pack(pady=(24, 4), padx=16)

        ctk.CTkLabel(
            self, text="Nhận Diện & Tính Tiền",
            font=("Arial", 11),
            text_color="gray",
        ).pack(padx=16, pady=(0, 20))

        ctk.CTkFrame(self, height=2, fg_color=("gray75", "gray30")).pack(fill="x", padx=16, pady=4)

        self._btn_menu = ctk.CTkButton(
            self, text="🛒  Chọn Món",
            anchor="w", height=42,
            font=("Arial", 14),
            command=self._on_menu,
        )
        self._btn_menu.pack(pady=6, padx=16, fill="x")

        self._btn_camera = ctk.CTkButton(
            self, text="📷  Nhận Diện Camera",
            anchor="w", height=42,
            font=("Arial", 14),
            command=self._on_camera,
        )
        self._btn_camera.pack(pady=6, padx=16, fill="x")

        ctk.CTkFrame(self, height=2, fg_color=("gray75", "gray30")).pack(fill="x", padx=16, pady=16)

        ctk.CTkLabel(
            self, text="🛍 Giỏ Hàng",
            font=("Arial", 15, "bold"),
            anchor="w",
        ).pack(padx=16, anchor="w")

        self._cart_box = ctk.CTkTextbox(self, height=220, font=("Arial", 14))
        self._cart_box.pack(pady=8, padx=16, fill="x")
        self._cart_box.configure(state="disabled")

        self._total_label = ctk.CTkLabel(
            self, text="Tổng tiền: 0 VNĐ",
            font=("Arial", 16, "bold"),
            text_color="#2ecc71",
            anchor="w",
        )
        self._total_label.pack(padx=16, pady=(0, 8), anchor="w")

        self._btn_bill = ctk.CTkButton(
            self, text="🧾  Xuất Hóa Đơn",
            height=44,
            fg_color="#27ae60", hover_color="#1e8449",
            font=("Arial", 14, "bold"),
            command=self._on_bill,
        )
        self._btn_bill.pack(pady=4, padx=16, fill="x")

        self._btn_clear = ctk.CTkButton(
            self, text="🗑  Xóa Giỏ Hàng",
            height=36,
            fg_color="#c0392b", hover_color="#922b21",
            font=("Arial", 13),
            command=self._clear_cart,
        )
        self._btn_clear.pack(pady=(2, 12), padx=16, fill="x")

    def _clear_cart(self):
        self._cart.clear()

    def _refresh_cart(self):
        self._cart_box.configure(state="normal")
        self._cart_box.delete("0.0", "end")

        if self._cart.is_empty:
            self._cart_box.insert("0.0", "Chưa có món nào.")
        else:
            for line in self._cart.get_lines():
                self._cart_box.insert("end", line + "\n")

        self._cart_box.configure(state="disabled")
        self._total_label.configure(
            text=f"Tổng tiền: {self._cart.total:,} VNĐ"
        )

    def highlight_button(self, active: str):
        default = ctk.ThemeManager.theme["CTkButton"]["fg_color"]
        active_color = "#1a5276"

        self._btn_menu.configure(
            fg_color=active_color if active == "menu" else default
        )
        self._btn_camera.configure(
            fg_color=active_color if active == "camera" else default
        )
