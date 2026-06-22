import customtkinter as ctk
from config import APP_TITLE, APP_GEOMETRY, APPEARANCE_MODE, COLOR_THEME
from core.cart_manager import CartManager
from core.ai_model import AIModel
from ui.splash_screen import SplashScreen
from ui.sidebar import Sidebar
from ui.menu_view import MenuView
from ui.camera_view import CameraView
from ui.bill_popup import BillPopup


class BakeryApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        ctk.set_appearance_mode(APPEARANCE_MODE)
        ctk.set_default_color_theme(COLOR_THEME)

        self.title(APP_TITLE)
        self.geometry(APP_GEOMETRY)
        self.minsize(900, 600)

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.after(10, lambda: self.state("zoomed"))

        self._cart = CartManager()
        self._ai   = AIModel()

        self._current_view = None
        self._camera_view: CameraView | None = None

        self._show_splash()

    def _show_splash(self):
        self._splash = SplashScreen(self, on_enter_callback=self._enter_main)
        self._splash.pack(fill="both", expand=True)

    def _enter_main(self):
        self._splash.destroy()
        self._setup_layout()

    def _setup_layout(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=7)

        self._sidebar = Sidebar(
            self,
            cart=self._cart,
            on_menu_click=self._show_menu,
            on_camera_click=self._show_camera,
            on_bill_click=self._show_bill,
        )
        self._sidebar.grid(row=0, column=0, sticky="nsew")

        self._content = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self._content.grid(row=0, column=1, sticky="nsew", padx=6, pady=6)

        self._show_menu()

    def _clear_content(self):
        if self._camera_view is not None:
            self._camera_view.stop_camera()
            self._camera_view = None

        for w in self._content.winfo_children():
            w.destroy()

        self._current_view = None

    def _show_menu(self):
        if self._current_view == "menu":
            return
        self._clear_content()
        self._current_view = "menu"

        MenuView(self._content, cart=self._cart).pack(fill="both", expand=True)
        self._sidebar.highlight_button("menu")

    def _show_camera(self):
        if self._current_view == "camera":
            return
        self._clear_content()
        self._current_view = "camera"

        self._camera_view = CameraView(
            self._content, cart=self._cart, ai=self._ai
        )
        self._camera_view.pack(fill="both", expand=True)
        self._camera_view.bind("<<ShowBill>>", lambda e: self._show_bill())
        self._sidebar.highlight_button("camera")

    def _show_bill(self):
        BillPopup(self, cart=self._cart)

    def destroy(self):
        if self._camera_view is not None:
            self._camera_view.stop_camera()
        super().destroy()
