import streamlit as st
from PIL import Image
from io import BytesIO
from streamlit_cropper import st_cropper
import os

# --- Page config ---
st.set_page_config(page_title="Web Foto Frame", layout="centered")
st.title("📸 Web Foto Frame")

# --- CSS supaya image responsive di HP ---
st.markdown(
    """
    <style>
    img {
        max-width: 100% !important;
        height: auto !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# --- Folder frames ---
FRAME_DIR = "frames"
if not os.path.exists(FRAME_DIR):
    os.makedirs(FRAME_DIR)

frames = [f for f in os.listdir(FRAME_DIR) if f.endswith(".png")]
if not frames:
    st.warning("⚠️ Belum ada file bingkai di folder `frames/`. Tambahkan PNG transparan ke sana.")
    st.stop()

# --- Pilih frame ---
selected_frame = st.selectbox("Pilih Bingkai", frames)
frame_path = os.path.join(FRAME_DIR, selected_frame)
frame_img = Image.open(frame_path).convert("RGBA").resize((1080, 1080))
st.image(frame_img, caption=f"Preview: {selected_frame}", width="stretch")

# --- Upload foto user ---
uploaded_file = st.file_uploader("Upload Foto Kamu", type=["jpg", "jpeg", "png"])
if uploaded_file:
    user_img = Image.open(uploaded_file).convert("RGB")

    # Crop foto dalam expander supaya mobile-friendly
    with st.expander("Crop Foto Kamu"):
        cropped_pil = st_cropper(
            user_img,
            realtime_update=True,
            aspect_ratio=(1, 1),  # square crop
            box_color="#00C853",
            return_type="image"
        ).convert("RGBA")

    # Resize ke ukuran frame untuk canvas (tetap 1080x1080)
    user_resized = cropped_pil.resize((1080, 1080))

    # Buat canvas
    canvas = Image.new("RGBA", (1080, 1080), (0, 0, 0, 0))
    canvas.paste(user_resized, (0, 0))
    canvas.paste(frame_img, (0, 0), frame_img)

    # --- Preview responsif di HP ---
    canvas_preview = canvas.copy()
    canvas_preview.thumbnail((600, 600), Image.Resampling.LANCZOS)  # Pillow terbaru
    st.subheader("✨ Hasil Akhir")
    st.image(canvas_preview, width="stretch")  # update Streamlit compliant

    # --- Tombol download (tetap full 1080x1080) ---
    buffer = BytesIO()
    canvas.save(buffer, format="PNG")
    st.download_button(
        "⬇️ Download Foto",
        buffer.getvalue(),
        f"hasil_{selected_frame}",
        "image/png"
    )
