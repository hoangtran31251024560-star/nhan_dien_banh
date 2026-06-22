# 🍞 Ứng Dụng Nhận Diện Bánh — BAKERY AI

## Cấu Trúc Dự Án

```
APP_NHAN_DIEN_BANH/
├── main.py                 ← ▶ Chạy file này để khởi động
├── config.py               ← ⚙ Toàn bộ cấu hình (class names, giá, model...)
├── model_banh.keras        ← 🧠 Model AI đã huấn luyện
│
├── core/
│   ├── ai_model.py         ← Tải & chạy nhận diện AI
│   └── cart_manager.py     ← Quản lý giỏ hàng
│
└── ui/
    ├── app.py              ← Cửa sổ chính, điều hướng
    ├── splash_screen.py    ← Màn hình chào
    ├── sidebar.py          ← Thanh bên (giỏ hàng, nút)
    ├── menu_view.py        ← View chọn món thủ công
    ├── camera_view.py      ← View camera + nhận diện AI
    └── bill_popup.py       ← Popup hóa đơn
```

## Cách Chạy

```bash
python main.py
```

## Cấu Hình (config.py)

Khi muốn thêm loại bánh mới hoặc chỉnh sửa, chỉ cần sửa **`config.py`**:

| Biến | Mô tả |
|---|---|
| `CLASS_NAMES` | Danh sách tên bánh — phải khớp thứ tự khi train |
| `MENU_PRICES` | Giá mỗi loại bánh (VNĐ) |
| `MODEL_PATH` | Đường dẫn đến file .keras |
| `CONFIDENCE_THRESHOLD` | Ngưỡng độ tự tin (mặc định 0.60 = 60%) |
| `NORMALIZE_INPUT` | `True` nếu lúc train dùng `rescale=1./255` |
| `CAMERA_INDEX` | 0 = webcam mặc định |

## Yêu Cầu

```bash
pip install customtkinter opencv-python pillow numpy tensorflow
```

## Luồng Sử Dụng

1. Khởi động → Màn hình Logo → Nhấn **BẮT ĐẦU**
2. Chọn **🛒 Chọn Món** để thêm bánh thủ công
3. Hoặc chọn **📷 Nhận Diện Camera** → Đưa bánh vào camera → Nhấn **📸 Chụp Ảnh**
4. AI nhận diện và tự động thêm vào giỏ
5. Nhấn **🧾 Xuất Hóa Đơn** để thanh toán
