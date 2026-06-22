import os

MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "model_banh_sam_hoan_thien (1).keras")

CLASS_NAMES = [
    "Banh mi bo",
    "Banh cha bong",
    "Banh chuoi nuong",
    "Banh da lon",
    "Banh mi dua luoi",
    "Pate so",
    "Croissant",
    "Egg Tart",
    "Muffin Viet quat",
    "Patechaud",
]

MENU_PRICES = {
    "Patechaud":        30_000,
    "Muffin Viet quat": 25_000,
    "Egg Tart":         21_000,
    "Croissant":        30_000,
    "Pate so":          23_000,
    "Banh mi dua luoi": 15_000,
    "Banh mi bo":       18_000,
    "Banh da lon":      23_000,
    "Banh chuoi nuong": 19_000,
    "Banh cha bong":    27_000,
}

DISPLAY_NAMES = {
    "Banh mi bo":       "Bánh Mì Bơ",
    "Banh cha bong":    "Bánh Chà Bông",
    "Banh chuoi nuong": "Bánh Chuối Nướng",
    "Banh da lon":      "Bánh Da Lợn",
    "Banh mi dua luoi": "Bánh Mì Dưa Lưới",
    "Pate so":          "Patê Sô",
    "Croissant":        "Croissant",
    "Egg Tart":         "Egg Tart",
    "Muffin Viet quat": "Muffin Việt Quất",
    "Patechaud":        "Bánh Mì Bơ",
}

DEFAULT_IMG_SIZE = (224, 224)

CONFIDENCE_THRESHOLD = 0.40

NORMALIZE_INPUT = False

GRAYSCALE_INPUT = False

CAMERA_INDEX = 0
CAMERA_WIDTH  = 1280
CAMERA_HEIGHT = 720
CAMERA_FPS_MS = 15
MAX_DISPLAY_WIDTH = 800

CAPTURE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "captured_images")

APP_TITLE    = "🍞 Ứng Dụng Nhận Diện Bánh"
APP_GEOMETRY = "1200x720"
APPEARANCE_MODE  = "System"
COLOR_THEME      = "blue"
