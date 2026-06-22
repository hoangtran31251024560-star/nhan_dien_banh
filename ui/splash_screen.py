import customtkinter as ctk


class SplashScreen(ctk.CTkFrame):

    def __init__(self, master, on_enter_callback, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self._on_enter = on_enter_callback
        self._build_ui()

    def _build_ui(self):
        center = ctk.CTkFrame(self, fg_color="transparent")
        center.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(
            center,
            text="🍞",
            font=("Arial", 80),
        ).pack(pady=(0, 10))

        ctk.CTkLabel(
            center,
            text="BAKERY AI",
            font=("Arial", 48, "bold"),
        ).pack()

        ctk.CTkLabel(
            center,
            text="Hệ Thống Nhận Diện & Tính Tiền Bánh",
            font=("Arial", 16),
            text_color="gray",
        ).pack(pady=(4, 40))

        ctk.CTkButton(
            center,
            text="  BẮT ĐẦU  ",
            font=("Arial", 18, "bold"),
            width=220,
            height=55,
            corner_radius=30,
            command=self._on_enter,
        ).pack()
