import os
import customtkinter as ctk
from PIL import Image
from config import MENU_PRICES, DISPLAY_NAMES
from core.cart_manager import CartManager

ASSETS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "images")

EMOJIS = {
    "Patechaud":        "🥐",
    "Muffin Viet quat": "🧁",
    "Egg Tart":         "🥚",
    "Croissant":        "🥐",
    "Pate so":          "🍪",
    "Banh mi dua luoi": "🍞",
    "Banh mi bo":       "🧈",
    "Banh da lon":      "🟩",
    "Banh chuoi nuong": "🍌",
    "Banh cha bong":    "🍖",
}


class MenuView(ctk.CTkFrame):

    def __init__(self, master, cart: CartManager, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self._cart   = cart
        self._images = {}
        self._build_ui()

    def _build_ui(self):
        ctk.CTkLabel(
            self,
            text="🛒  Menu Bánh",
            font=("Arial", 26, "bold"),
        ).pack(pady=(20, 4))

        ctk.CTkLabel(
            self,
            text="Chọn bánh bên dưới để thêm vào giỏ hàng",
            font=("Arial", 13),
            text_color="gray",
        ).pack(pady=(0, 20))

        outer = ctk.CTkScrollableFrame(self, fg_color="transparent")
        outer.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        items = list(MENU_PRICES.items())
        COLS  = 3

        for idx, (name, price) in enumerate(items):
            row, col = divmod(idx, COLS)
            self._make_card(outer, name, price).grid(
                row=row, column=col, padx=12, pady=12, sticky="nsew"
            )

        for c in range(COLS):
            outer.columnconfigure(c, weight=1)

    def _load_product_image(self, name: str, size: int = 120):
        for ext in ("jpg", "jpeg", "png", "webp"):
            path = os.path.join(ASSETS_DIR, f"{name}.{ext}")
            if os.path.exists(path):
                try:
                    pil = Image.open(path).convert("RGB")
                    w, h  = pil.size
                    s     = min(w, h)
                    left  = (w - s) // 2
                    top   = (h - s) // 2
                    pil   = pil.crop((left, top, left + s, top + s))
                    ctk_img = ctk.CTkImage(light_image=pil, dark_image=pil,
                                           size=(size, size))
                    self._images[name] = ctk_img
                    return ctk_img
                except Exception:
                    pass
        return None

    def _make_card(self, parent, name: str, price: int) -> ctk.CTkFrame:
        display = DISPLAY_NAMES.get(name, name)
        card    = ctk.CTkFrame(parent, corner_radius=16)

        ctk_img = self._load_product_image(name, size=120)

        if ctk_img:
            img_lbl = ctk.CTkLabel(card, image=ctk_img, text="")
            img_lbl.pack(pady=(16, 6))
        else:
            emoji = EMOJIS.get(name, "🍰")
            ctk.CTkLabel(
                card, text=emoji,
                font=("Arial", 52),
            ).pack(pady=(20, 4))

        ctk.CTkLabel(
            card, text=display,
            font=("Arial", 15, "bold"),
        ).pack()

        ctk.CTkLabel(
            card, text=f"{price:,} đ",
            font=("Arial", 13),
            text_color="#f39c12",
        ).pack(pady=(2, 12))

        ctk.CTkButton(
            card,
            text="+ Thêm vào giỏ",
            height=36,
            corner_radius=18,
            font=("Arial", 13, "bold"),
            command=lambda n=name: self._cart.add(n),
        ).pack(pady=(0, 16), padx=16, fill="x")

        return card
