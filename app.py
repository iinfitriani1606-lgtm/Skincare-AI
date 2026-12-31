
import streamlit as st
from PIL import Image, ImageOps, UnidentifiedImageError
import textwrap
import hashlib
import json
from pathlib import Path
from html import escape
import numpy as np

# =========================================================
# 1. KONFIGURASI APLIKASI
# =========================================================

st.set_page_config(
    page_title="SkinCare AI - Deteksi Penyakit Kulit",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# 2. FUNGSI UNTUK MENAMPILKAN HTML
# =========================================================

def render_html(content):
    """
    Menampilkan HTML secara langsung menggunakan st.html().
    Ini mencegah tag HTML ditampilkan sebagai blok kode Markdown.
    """
    content = textwrap.dedent(content).strip()
    st.html(content)


# =========================================================
# 3. DATA PENYAKIT KULIT
# =========================================================

diseases = {

    # -----------------------------------------------------
    # A. JERAWAT (ACNE)
    # -----------------------------------------------------

    "AC10": {
        "name": "Komedo Terbuka (Blackhead)",
        "category": "Open Comedones",
        "description": (
            "Komedo terbuka merupakan jenis jerawat yang terjadi "
            "ketika pori-pori tersumbat oleh minyak dan sel kulit mati. "
            "Bagian permukaannya tampak berwarna hitam."
        ),
        "symptoms": (
            "Bintik kecil berwarna hitam yang umumnya muncul "
            "pada hidung, dagu, dan wajah."
        ),
        "advice": (
            "Jaga kebersihan kulit dan gunakan produk perawatan "
            "yang sesuai dengan kondisi kulit."
        )
    },

    "AC11": {
        "name": "Komedo Tertutup (Whitehead)",
        "category": "Closed Comedones",
        "description": (
            "Komedo tertutup merupakan penyumbatan pori-pori "
            "yang tertutup lapisan kulit sehingga tampak seperti "
            "bintik kecil berwarna putih atau menyerupai warna kulit."
        ),
        "symptoms": (
            "Benjolan kecil berwarna putih atau menyerupai warna kulit."
        ),
        "advice": (
            "Hindari memencet komedo dan gunakan perawatan kulit "
            "yang sesuai."
        )
    },

    "AC12": {
        "name": "Papula",
        "category": "Papules",
        "description": (
            "Papula merupakan jenis jerawat berupa benjolan kecil "
            "yang meradang dan biasanya tidak memiliki nanah "
            "di bagian ujungnya."
        ),
        "symptoms": (
            "Benjolan kecil berwarna merah, terasa meradang, "
            "dan terkadang nyeri."
        ),
        "advice": (
            "Hindari menyentuh atau memencet area yang mengalami "
            "peradangan."
        )
    },

    "AC13": {
        "name": "Pustula",
        "category": "Pustules",
        "description": (
            "Pustula merupakan jenis jerawat yang ditandai "
            "dengan benjolan meradang dan berisi nanah."
        ),
        "symptoms": (
            "Benjolan merah dengan bagian tengah berwarna putih "
            "atau kekuningan."
        ),
        "advice": (
            "Jangan memencet jerawat dan jaga kebersihan kulit."
        )
    },

    "AC14": {
        "name": "Nodul",
        "category": "Nodules",
        "description": (
            "Nodul merupakan jenis jerawat yang terbentuk lebih "
            "dalam di bawah permukaan kulit dan dapat menyebabkan "
            "peradangan serta rasa nyeri."
        ),
        "symptoms": (
            "Benjolan berukuran relatif besar, terasa keras, "
            "dan nyeri."
        ),
        "advice": (
            "Sebaiknya konsultasikan kepada dokter kulit "
            "untuk mendapatkan penanganan yang tepat."
        )
    },

    "AC15": {
        "name": "Jerawat Kistik (Cystic Acne)",
        "category": "Cystic Acne",
        "description": (
            "Jerawat kistik merupakan bentuk jerawat meradang "
            "yang lebih dalam dan dapat membentuk benjolan "
            "berisi nanah."
        ),
        "symptoms": (
            "Benjolan besar, meradang, terasa nyeri, "
            "dan dapat meninggalkan bekas luka."
        ),
        "advice": (
            "Konsultasikan kepada dokter kulit karena jerawat "
            "kistik dapat memerlukan penanganan medis."
        )
    },

    # -----------------------------------------------------
    # B. PENYAKIT KULIT LAINNYA
    # -----------------------------------------------------

    "EK01": {
        "name": "Eksim (Dermatitis Atopik)",
        "category": "Eczema",
        "description": (
            "Eksim merupakan kondisi peradangan kulit yang "
            "dapat menyebabkan kulit kering dan terasa gatal."
        ),
        "symptoms": (
            "Kulit kering, kemerahan, gatal, dan terkadang bersisik."
        ),
        "advice": (
            "Hindari pemicu iritasi dan jaga kelembapan kulit."
        )
    },

    "DK02": {
        "name": "Dermatitis Kontak",
        "category": "Contact Dermatitis",
        "description": (
            "Dermatitis kontak merupakan peradangan kulit akibat "
            "kontak dengan bahan yang menyebabkan iritasi "
            "atau reaksi alergi."
        ),
        "symptoms": (
            "Kemerahan, gatal, ruam, atau kulit melepuh."
        ),
        "advice": (
            "Hindari bahan yang diduga menjadi penyebab iritasi."
        )
    },

    "BD03": {
        "name": "Biduran (Urtikaria)",
        "category": "Urticaria",
        "description": (
            "Biduran merupakan reaksi kulit yang ditandai dengan "
            "munculnya bentol atau bilur yang biasanya terasa gatal."
        ),
        "symptoms": (
            "Bentol kemerahan atau pucat disertai rasa gatal."
        ),
        "advice": (
            "Perhatikan kemungkinan pemicu dan konsultasikan "
            "kepada tenaga kesehatan."
        )
    },

    "CW04": {
        "name": "Cacar Air",
        "category": "Chickenpox",
        "description": (
            "Cacar air merupakan penyakit infeksi yang ditandai "
            "dengan ruam kulit dan lepuhan berisi cairan."
        ),
        "symptoms": (
            "Ruam, bintil berisi cairan, dan rasa gatal."
        ),
        "advice": (
            "Hindari menggaruk lepuhan dan konsultasikan "
            "kondisi kepada tenaga kesehatan."
        )
    },

    "KP05": {
        "name": "Kurap (Tinea Corporis)",
        "category": "Ringworm",
        "description": (
            "Kurap merupakan infeksi jamur pada kulit yang "
            "sering membentuk ruam melingkar."
        ),
        "symptoms": (
            "Ruam berbentuk lingkaran, kemerahan, dan bersisik."
        ),
        "advice": (
            "Jaga kebersihan kulit dan hindari berbagi barang pribadi."
        )
    },

    "KD06": {
        "name": "Kudis (Skabies)",
        "category": "Scabies",
        "description": (
            "Skabies merupakan kondisi kulit akibat infestasi "
            "tungau yang dapat menyebabkan rasa gatal."
        ),
        "symptoms": (
            "Gatal, terutama pada malam hari, serta muncul "
            "ruam atau bintil kecil."
        ),
        "advice": (
            "Konsultasikan pengobatan yang tepat kepada "
            "tenaga kesehatan."
        )
    },

    "BS07": {
        "name": "Bisul (Furunkel)",
        "category": "Furuncle",
        "description": (
            "Bisul merupakan infeksi pada folikel rambut yang "
            "dapat menimbulkan benjolan berisi nanah."
        ),
        "symptoms": (
            "Benjolan merah, terasa nyeri, dan dapat berisi nanah."
        ),
        "advice": (
            "Jangan memencet bisul dan periksakan jika membesar "
            "atau disertai demam."
        )
    },

    "PS08": {
        "name": "Psoriasis",
        "category": "Psoriasis",
        "description": (
            "Psoriasis merupakan kondisi peradangan kulit kronis "
            "yang menyebabkan pergantian sel kulit berlangsung "
            "lebih cepat."
        ),
        "symptoms": (
            "Bercak kulit menebal, kemerahan, dan bersisik."
        ),
        "advice": (
            "Konsultasikan perawatan kulit kepada dokter."
        )
    },

    "VT09": {
        "name": "Vitiligo",
        "category": "Vitiligo",
        "description": (
            "Vitiligo merupakan kondisi ketika sebagian area "
            "kulit kehilangan pigmen sehingga tampak lebih terang."
        ),
        "symptoms": (
            "Muncul bercak putih atau lebih terang pada kulit."
        ),
        "advice": (
            "Konsultasikan perubahan warna kulit kepada "
            "tenaga kesehatan."
        )
    }
}


# =========================================================
# 4. SESSION STATE
# =========================================================

default_values = {
    "page": "Beranda",
    "photo_key": 0,
    "show_result": False,
    "selected_disease": "AC10",
    "photo_source": "Unggah Foto",
    "last_photo_source": None,
    "current_photo_id": None,
    "prediction_result": None
}

for key, value in default_values.items():
    if key not in st.session_state:
        st.session_state[key] = value


render_html("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap');

:root {
    --navy: #10283b;
    --navy-deep: #0b1d2c;
    --teal: #13a89e;
    --teal-dark: #0f857f;
    --mint: #e8f8f5;
    --ink: #18364a;
    --muted: #718597;
    --line: #e4edf2;
    --surface: #ffffff;
    --page: #f4f8fb;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', 'Segoe UI', sans-serif;
}

.stApp,
[data-testid="stAppViewContainer"] {
    background:
        radial-gradient(circle at 85% 3%, rgba(19,168,158,.07), transparent 24%),
        linear-gradient(180deg, #f7fafc 0%, #f1f6f9 100%);
    color: var(--ink);
}

.block-container {
    max-width: 1380px;
    padding-top: 2.1rem;
    padding-bottom: 2.5rem;
}

/* SIDEBAR */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #102b40 0%, #0b1e2d 100%);
    border-right: 1px solid rgba(255,255,255,.06);
}

[data-testid="stSidebar"] > div:first-child {
    background: transparent;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
    color: #eef7fa;
}

[data-testid="stSidebar"] hr {
    border-color: rgba(220,240,248,.14);
    margin: 1rem 0;
}

[data-testid="stSidebar"] .stButton > button {
    width: 100%;
    min-height: 48px;
    justify-content: flex-start !important;
    text-align: left !important;
    padding: .65rem .95rem !important;
    border-radius: 12px !important;
    font-weight: 650 !important;
    font-size: 14px !important;
    transition: all .18s ease;
    box-shadow: none !important;
}

[data-testid="stSidebar"] .stButton > button[kind="secondary"] {
    background: rgba(255,255,255,.075) !important;
    color: #eaf4f7 !important;
    border: 1px solid rgba(255,255,255,.075) !important;
}

[data-testid="stSidebar"] .stButton > button[kind="secondary"] p,
[data-testid="stSidebar"] .stButton > button[kind="secondary"] span,
[data-testid="stSidebar"] .stButton > button[kind="secondary"] div {
    color: #eaf4f7 !important;
}

[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {
    background: rgba(255,255,255,.14) !important;
    border-color: rgba(151,231,222,.36) !important;
    transform: translateX(2px);
}

[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background: linear-gradient(100deg, #20b7aa, #15998f) !important;
    color: #062a35 !important;
    border: 1px solid rgba(255,255,255,.12) !important;
    box-shadow: 0 8px 22px rgba(12,166,155,.22) !important;
}

[data-testid="stSidebar"] .stButton > button[kind="primary"] p,
[data-testid="stSidebar"] .stButton > button[kind="primary"] span,
[data-testid="stSidebar"] .stButton > button[kind="primary"] div {
    color: #062a35 !important;
}

/* BRAND / HEADER */
.brand-line {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
    margin: 0 0 5px 0;
}

.brand {
    font-family: 'Manrope', 'DM Sans', sans-serif;
    font-size: 29px;
    line-height: 1.2;
    font-weight: 800;
    letter-spacing: -.8px;
    color: #122f43;
}

.brand span { color: #119e96; }

.brand-badge {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    background: #e8f8f5;
    color: #137e78;
    border: 1px solid #d1efea;
    border-radius: 999px;
    padding: 6px 11px;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: .45px;
    white-space: nowrap;
}

.brand-badge i {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #15a89d;
    display: inline-block;
    box-shadow: 0 0 0 4px rgba(21,168,157,.12);
}

.subtitle {
    color: #7a8d9c;
    font-size: 13px;
    line-height: 1.6;
    margin: 0 0 25px 0;
}

/* HERO */
.hero {
    position: relative;
    overflow: hidden;
    isolation: isolate;
    background: linear-gradient(116deg, #102c42 0%, #14596a 56%, #138f89 100%);
    padding: 46px 48px;
    border-radius: 25px;
    color: white;
    margin: 8px 0 24px 0;
    box-shadow: 0 18px 42px rgba(17,64,82,.14);
}

.hero:before,
.hero:after {
    content: "";
    position: absolute;
    border-radius: 50%;
    z-index: -1;
    pointer-events: none;
}

.hero:before {
    width: 300px;
    height: 300px;
    right: -75px;
    top: -155px;
    border: 1px solid rgba(255,255,255,.17);
    box-shadow: 0 0 0 28px rgba(255,255,255,.035), 0 0 0 58px rgba(255,255,255,.025);
}

.hero:after {
    width: 190px;
    height: 190px;
    right: 130px;
    bottom: -135px;
    background: rgba(141,240,224,.10);
}

.hero h1 {
    max-width: 700px;
    font-family: 'Manrope', 'DM Sans', sans-serif;
    font-size: clamp(29px, 3.1vw, 40px);
    line-height: 1.16;
    font-weight: 800;
    letter-spacing: -1.2px;
    color: #ffffff;
    margin: 10px 0 12px 0;
}

.hero p {
    max-width: 690px;
    color: #deeff2;
    font-size: 14px;
    line-height: 1.85;
    margin: 0;
}

.hero-kicker,
.small-kicker {
    color: #159d95;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.3px;
    text-transform: uppercase;
}

.hero-kicker { color: #a6eee4; }

/* PAGE TITLES */
.page-heading {
    color: #17364b;
    font-family: 'Manrope', 'DM Sans', sans-serif;
    font-size: 29px;
    line-height: 1.25;
    font-weight: 800;
    letter-spacing: -.7px;
    margin: 9px 0 7px 0;
}

.page-description {
    color: #718697;
    font-size: 13px;
    line-height: 1.75;
    margin: 0 0 23px 0;
    max-width: 850px;
}

.section-title {
    color: #17364b;
    font-family: 'Manrope', 'DM Sans', sans-serif;
    font-size: 20px;
    font-weight: 800;
    letter-spacing: -.3px;
    margin: 28px 0 15px 0;
}

/* METRIC CARDS */
.metric-card {
    position: relative;
    overflow: hidden;
    background: rgba(255,255,255,.94);
    border: 1px solid #e4edf1;
    border-radius: 18px;
    padding: 21px 22px 19px 22px;
    min-height: 125px;
    box-shadow: 0 5px 18px rgba(24,54,74,.035);
    transition: transform .2s ease, box-shadow .2s ease;
}

.metric-card:before {
    content: "";
    position: absolute;
    left: 0;
    top: 0;
    width: 4px;
    height: 100%;
    background: linear-gradient(180deg, #1ab3a7, #78d8ca);
}

.metric-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 12px 28px rgba(24,54,74,.08);
}

.metric-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    margin-bottom: 10px;
}

.metric-icon {
    width: 34px;
    height: 34px;
    border-radius: 11px;
    background: #eaf8f5;
    color: #138d85;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 17px;
}

.metric-number {
    color: #159b93;
    font-family: 'Manrope', sans-serif;
    font-size: 29px;
    line-height: 1;
    font-weight: 800;
    letter-spacing: -.8px;
}

.metric-label {
    color: #748797;
    font-size: 12px;
    font-weight: 600;
    margin-top: 7px;
}

/* FEATURE / CONTENT CARDS */
.info-card,
.disease-card,
.upload-panel,
.result-box {
    background: #ffffff;
    border: 1px solid #e4edf2;
    border-radius: 18px;
    box-shadow: 0 5px 18px rgba(24,54,74,.035);
}

.info-card {
    padding: 23px;
    min-height: 145px;
    margin-bottom: 12px;
    transition: transform .2s ease, box-shadow .2s ease;
}

.info-card:hover,
.disease-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 12px 26px rgba(24,54,74,.075);
}

.info-card h3 {
    color: #17384d;
    font-size: 16px;
    font-weight: 800;
    margin: 0 0 9px 0;
}

.info-card p,
.disease-card p {
    color: #748696;
    font-size: 13px;
    line-height: 1.8;
    margin: 0;
}

/* DISEASE CARDS */
.disease-card {
    padding: 19px 20px;
    min-height: 157px;
    margin-bottom: 12px;
    transition: transform .2s ease, box-shadow .2s ease;
}

.disease-card h4 {
    color: #17384d;
    font-size: 15px;
    line-height: 1.45;
    font-weight: 800;
    margin: 9px 0 8px 0;
}

.code {
    display: inline-flex;
    align-items: center;
    background: #e8f7f4;
    color: #12867f;
    border: 1px solid #d4efea;
    border-radius: 7px;
    padding: 4px 8px;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: .6px;
}

/* UPLOAD / DETECTION */
.upload-panel {
    padding: 21px 23px;
    margin: 10px 0 17px 0;
}

.upload-panel h3 {
    color: #17384d;
    font-size: 17px;
    font-weight: 800;
    margin: 7px 0;
}

.upload-panel p {
    color: #748696;
    font-size: 13px;
    line-height: 1.75;
    margin: 0;
}

[data-testid="stFileUploaderDropzone"] {
    background: #f9fcfd;
    border: 1.5px dashed #b9d8d9;
    border-radius: 15px;
}

[data-testid="stFileUploaderDropzone"]:hover {
    border-color: #19a69b;
    background: #f0fbf8;
}

[data-testid="stCameraInput"] {
    border-radius: 16px;
    overflow: hidden;
}

/* RESULT */
.result-box {
    padding: 25px 27px;
    margin: 12px 0 15px 0;
    border-top: 4px solid #16a99d;
}

.result-label {
    color: #128b83;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.1px;
}

.result-title {
    color: #17384d;
    font-family: 'Manrope', sans-serif;
    font-size: 25px;
    line-height: 1.3;
    font-weight: 800;
    margin: 8px 0;
}

.result-text {
    color: #6d8292;
    font-size: 13px;
    line-height: 1.85;
}

/* STATUS / ABOUT */
.warning {
    background: #fff8e9;
    border: 1px solid #f4e4bf;
    border-left: 4px solid #e4a23d;
    border-radius: 13px;
    padding: 15px 17px;
    color: #805b24;
    font-size: 12px;
    line-height: 1.8;
    margin-top: 18px;
}

.about-hero {
    background: linear-gradient(116deg, #102c42 0%, #14596a 58%, #138f89 100%);
    color: white;
    border-radius: 22px;
    padding: 31px;
    margin: 10px 0 22px 0;
    box-shadow: 0 14px 34px rgba(17,64,82,.12);
}

.about-hero h2 {
    color: white;
    font-family: 'Manrope', sans-serif;
    font-size: 26px;
    font-weight: 800;
    margin: 8px 0;
}

.about-hero p {
    color: #e1f0f2;
    font-size: 13px;
    line-height: 1.85;
    max-width: 900px;
    margin: 0;
}

/* STREAMLIT CONTROLS */
.stButton > button {
    border-radius: 11px !important;
    font-weight: 700 !important;
    min-height: 43px;
    transition: all .18s ease;
}

.stButton > button[kind="primary"] {
    background: linear-gradient(100deg, #17aaa0, #128b84) !important;
    border: 1px solid #128b84 !important;
    color: white !important;
    box-shadow: 0 6px 16px rgba(19,157,148,.16) !important;
}

.stButton > button[kind="primary"]:hover {
    background: linear-gradient(100deg, #13988f, #0d7772) !important;
    border-color: #0d7772 !important;
    transform: translateY(-1px);
}

.stButton > button[kind="secondary"] {
    border: 1px solid #dce7ec !important;
    color: #365267 !important;
    background: #ffffff !important;
}

.stButton > button[kind="secondary"]:hover {
    border-color: #8ccfc8 !important;
    color: #117f79 !important;
    background: #f4fbf9 !important;
}

[data-testid="stTextInput"] input {
    border-radius: 11px;
    border-color: #dce7ec;
}

[data-testid="stSelectbox"] div[data-baseweb="select"] > div,
[data-testid="stRadio"] label {
    border-radius: 10px;
}

[data-testid="stExpander"] {
    border: 1px solid #e3ebf0;
    border-radius: 12px;
    background: rgba(255,255,255,.7);
}

.stTabs [data-baseweb="tab-list"] {
    gap: 7px;
}

.stTabs [data-baseweb="tab"] {
    background: #eaf1f4;
    border-radius: 10px 10px 0 0;
    padding: 9px 15px;
}

.stTabs [aria-selected="true"] {
    color: #118d85 !important;
}

/* DIVIDER / FOOTER */
hr {
    border-color: #e4edf2 !important;
}

.footer {
    text-align: center;
    color: #8a9ba8;
    font-size: 11px;
    line-height: 1.9;
    padding: 35px 0 8px 0;
}

@media (max-width: 768px) {
    .block-container { padding-top: 1.2rem; }
    .hero { padding: 30px 25px; border-radius: 19px; }
    .hero h1 { font-size: 29px; }
    .brand { font-size: 25px; }
    .brand-badge { font-size: 9px; padding: 5px 8px; }
    .page-heading { font-size: 25px; }
}
</style>
""")

# =========================================================
# 6. FUNGSI RESET FOTO
# =========================================================

def reset_photo():
    """Reset foto, hasil prediksi, dan key komponen unggah."""
    st.session_state.photo_key += 1
    st.session_state.show_result = False
    st.session_state.selected_disease = "AC10"
    st.session_state.current_photo_id = None
    st.session_state.prediction_result = None


# =========================================================
# 6A. PEMUATAN MODEL DAN PREDIKSI
# =========================================================

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "skin_disease_mobilenetv2.keras"
CLASS_NAMES_PATH = BASE_DIR / "models" / "class_names.json"
TEST_REPORT_PATH = BASE_DIR / "models" / "test_report.json"


@st.cache_resource(show_spinner="Memuat model MobileNetV2...")
def load_model_assets():
    """Muat model dan urutan label yang dibuat oleh train_model.py."""
    import tensorflow as tf

    if not MODEL_PATH.is_file():
        raise FileNotFoundError(
            f"File model tidak ditemukan: {MODEL_PATH}. Jalankan train_model.py terlebih dahulu."
        )
    if not CLASS_NAMES_PATH.is_file():
        raise FileNotFoundError(
            f"File label tidak ditemukan: {CLASS_NAMES_PATH}. Jalankan train_model.py terlebih dahulu."
        )

    with CLASS_NAMES_PATH.open("r", encoding="utf-8") as file:
        class_names = json.load(file)

    if not isinstance(class_names, list) or not class_names:
        raise ValueError("class_names.json harus berisi daftar kode kelas.")
    if set(class_names) != set(diseases.keys()):
        raise ValueError(
            "Label pada class_names.json tidak sama dengan 15 kategori pada aplikasi. "
            "Periksa kembali file label dan data training."
        )

    model = tf.keras.models.load_model(str(MODEL_PATH), compile=False)
    output_units = model.output_shape[-1]
    if output_units != len(class_names):
        raise ValueError(
            f"Jumlah keluaran model ({output_units}) tidak sama dengan jumlah label ({len(class_names)})."
        )

    return model, class_names


def prepare_image_for_model(image: Image.Image) -> np.ndarray:
    """Samakan preprocessing inferensi dengan preprocess_dataset.py."""
    image = ImageOps.exif_transpose(image).convert("RGB")
    image = ImageOps.pad(
        image,
        (224, 224),
        method=Image.Resampling.LANCZOS,
        color=(127, 127, 127),
        centering=(0.5, 0.5),
    )
    # Model menerima piksel 0-255; layer Rescaling berada di dalam model.
    array = np.asarray(image, dtype=np.float32)
    return np.expand_dims(array, axis=0)


def assess_image_quality(image: Image.Image):
    """Pemeriksaan teknis foto: resolusi, ketajaman, kontras, dan pencahayaan.

    Ini adalah penyaring heuristik, bukan penilaian medis atau pendeteksi
    apakah objek pada foto benar-benar merupakan kulit/lesi penyakit.
    """
    oriented = ImageOps.exif_transpose(image).convert("RGB")
    width, height = oriented.size
    reasons = []

    # Foto yang terlalu kecil berisiko kehilangan detail ketika diubah ke 224x224.
    min_side = min(width, height)
    if min_side < 160:
        reasons.append(
            f"Resolusi terlalu kecil ({width} × {height} piksel). "
            "Gunakan foto dengan sisi terpendek minimal 160 piksel."
        )

    # Analisis grayscale. Tidak memperbesar gambar; hanya mengecilkan bila >512 px.
    gray_image = oriented.convert("L")
    max_side = max(gray_image.size)
    if max_side > 512:
        scale = 512.0 / max_side
        resized = (
            max(3, int(round(gray_image.width * scale))),
            max(3, int(round(gray_image.height * scale))),
        )
        gray_image = gray_image.resize(resized, Image.Resampling.LANCZOS)

    gray = np.asarray(gray_image, dtype=np.float32)
    brightness = float(np.mean(gray))
    contrast = float(np.std(gray))

    # Variance of Laplacian: nilai sangat rendah sering menunjukkan gambar blur.
    center = gray[1:-1, 1:-1]
    laplacian = (
        gray[:-2, 1:-1]
        + gray[2:, 1:-1]
        + gray[1:-1, :-2]
        + gray[1:-1, 2:]
        - 4.0 * center
    )
    sharpness = float(np.var(laplacian))

    dark_fraction = float(np.mean(gray <= 8.0))
    bright_fraction = float(np.mean(gray >= 247.0))

    # Ambang awal dibuat konservatif dan dapat dikalibrasi dengan contoh foto.
    if sharpness < 40.0:
        reasons.append(
            "Foto terindikasi kurang tajam atau blur. Pegang kamera lebih stabil, "
            "fokuskan kamera pada area kulit, lalu ambil foto kembali."
        )

    if contrast < 10.0:
        reasons.append(
            "Kontras foto terlalu rendah sehingga detail kulit sulit terlihat. "
            "Gunakan pencahayaan yang lebih baik dan hindari kabut/kotoran pada lensa."
        )

    if brightness < 20.0 or dark_fraction > 0.80:
        reasons.append(
            "Foto terlalu gelap. Ambil gambar di tempat dengan pencahayaan cukup, "
            "tanpa membelakangi sumber cahaya."
        )
    elif brightness > 240.0 or bright_fraction > 0.80:
        reasons.append(
            "Foto terlalu terang atau overexposed. Kurangi cahaya langsung/flash "
            "dan ambil foto kembali."
        )

    metrics = {
        "width": width,
        "height": height,
        "sharpness": sharpness,
        "contrast": contrast,
        "brightness": brightness,
    }
    return len(reasons) == 0, reasons, metrics


def read_test_report():
    """Baca ringkasan evaluasi terakhir jika file tersedia."""
    if not TEST_REPORT_PATH.is_file():
        return None
    try:
        with TEST_REPORT_PATH.open("r", encoding="utf-8") as file:
            return json.load(file)
    except (OSError, json.JSONDecodeError):
        return None


# =========================================================
# 7. SIDEBAR / NAVIGASI
# =========================================================

with st.sidebar:

    render_html("""
    <div style="padding:22px 8px 24px 8px;">
        <div style="display:flex;align-items:center;gap:12px;">
            <div style="width:48px;height:48px;display:flex;align-items:center;justify-content:center;
                        border-radius:15px;background:linear-gradient(135deg,#21b7aa,#147e84);
                        font-size:26px;box-shadow:0 9px 22px rgba(19,168,158,.22);">
                🩺
            </div>
            <div>
                <div style="font-family:Manrope,sans-serif;font-size:21px;font-weight:800;color:#ffffff;letter-spacing:-.5px;">
                    SkinCare <span style="color:#6de0d1;">AI</span>
                </div>
                <div style="font-size:10px;color:#b8d1db;letter-spacing:.35px;margin-top:2px;">
                    SKIN DISEASE DETECTION
                </div>
            </div>
        </div>
        <div style="margin-top:19px;padding:10px 12px;border:1px solid rgba(255,255,255,.10);
                    border-radius:11px;background:rgba(255,255,255,.055);">
            <div style="font-size:10px;color:#89dcd3;font-weight:800;letter-spacing:1px;">
                PROTOTIPE AKADEMIK
            </div>
            <div style="font-size:11px;color:#deebef;margin-top:4px;">
                MobileNetV2 • 15 Kelas
            </div>
        </div>
    </div>
    """)

    st.divider()

    st.markdown("### MENU UTAMA")

    menu = {
        "Beranda": "🏠",
        "Deteksi Kulit": "🔍",
        "Informasi Penyakit": "📚",
        "Tentang Aplikasi": "ℹ️"
    }

    for item, emoji in menu.items():

        if st.button(
            f"{emoji}  {item}",
            key=f"menu_{item}",
            use_container_width=True,
            type="primary" if item == st.session_state.page else "secondary"
        ):
            st.session_state.page = item
            st.rerun()

    st.divider()

    render_html("""
    <div style="padding:7px 2px 12px 2px;color:#9fb8c4;font-size:10px;line-height:1.8;">
        <div style="font-weight:700;color:#d7e6eb;">SkinCare AI · Version 1.0</div>
        <div>© 2026 • Academic Prototype</div>
    </div>
    """)


# =========================================================
# 8. HEADER UTAMA
# =========================================================

render_html("""
<div class="brand-line">
    <div class="brand">SkinCare <span>AI</span></div>
    <div class="brand-badge"><i></i> PROTOTIPE AI</div>
</div>
<div class="subtitle">
    Sistem Informasi Deteksi Penyakit Kulit Berbasis Artificial Intelligence
</div>
""")


# =========================================================
# FUNGSI KARTU INFORMASI PENYAKIT
# =========================================================

def render_disease_cards(items):
    """Menampilkan daftar kategori penyakit dalam susunan dua kolom."""
    cards = list(items.items())

    if not cards:
        st.info("Kategori penyakit yang dicari tidak ditemukan.")
        return

    for i in range(0, len(cards), 2):
        col1, col2 = st.columns(2, gap="medium")

        for col, (code, data) in zip([col1, col2], cards[i:i + 2]):
            with col:
                safe_code = escape(code)
                safe_name = escape(data["name"])
                safe_description = escape(data["description"])

                render_html(f"""
                <div class="disease-card">
                    <div class="code">KODE: {safe_code}</div>
                    <h4>{safe_name}</h4>
                    <p>{safe_description}</p>
                </div>
                """)

                with st.expander("Lihat gejala dan saran"):
                    st.markdown("**Gejala umum**")
                    st.write(data["symptoms"])
                    st.markdown("**Saran umum**")
                    st.write(data["advice"])


# =========================================================
# 9. HALAMAN BERANDA
# =========================================================

if st.session_state.page == "Beranda":

    render_html("""
    <div class="hero">
        <div class="small-kicker" style="color:#9de7df;">SKINCARE AI • PROTOTIPE AKADEMIK</div>
        <h1>Kenali Kondisi Kulit Anda</h1>
        <p>
            SkinCare AI merupakan prototipe aplikasi yang dirancang
            untuk membantu pengguna mengenal berbagai jenis penyakit
            kulit melalui pengembangan teknologi Artificial Intelligence
            berbasis Deep Learning.
        </p>
    </div>
    """)

    col1, col2, col3 = st.columns(3, gap="medium")
    metrics = [
        (col1, "15", "Kategori penyakit kulit", "🧬", "DATA KLASIFIKASI"),
        (col2, "CNN", "Metode Deep Learning", "🧠", "ARSITEKTUR MODEL"),
        (col3, "AI", "Kecerdasan Buatan", "✨", "TEKNOLOGI")
    ]

    for col, number, label, icon, kicker in metrics:
        with col:
            render_html(f"""
            <div class="metric-card">
                <div class="metric-top">
                    <div class="small-kicker">{escape(kicker)}</div>
                    <div class="metric-icon">{escape(icon)}</div>
                </div>
                <div class="metric-number">{escape(number)}</div>
                <div class="metric-label">{escape(label)}</div>
            </div>
            """)

    render_html('<div class="section-title">Fitur Utama Aplikasi</div>')

    c1, c2 = st.columns(2, gap="medium")
    with c1:
        render_html("""
        <div class="info-card">
            <div class="small-kicker">FITUR 01</div>
            <h3 style="margin-top:9px;">📷 Deteksi Melalui Foto</h3>
            <p>Unggah foto dari perangkat atau ambil gambar langsung menggunakan kamera. Sistem memeriksa kualitas foto sebelum menjalankan prediksi eksperimental.</p>
        </div>
        """)
    with c2:
        render_html("""
        <div class="info-card">
            <div class="small-kicker">FITUR 02</div>
            <h3 style="margin-top:9px;">📚 Informasi Penyakit</h3>
            <p>Telusuri informasi umum mengenai enam subkategori jerawat dan sembilan kategori penyakit kulit lainnya, lengkap dengan kode kelas.</p>
        </div>
        """)

    render_html("""
    <div class="warning">
        <b>Catatan pengembangan:</b> Model MobileNetV2 sudah dihubungkan untuk demonstrasi prediksi eksperimental. Dataset dan evaluasi masih terbatas, sehingga keluaran model belum layak digunakan sebagai diagnosis medis.
    </div>
    """)

    st.write("")
    if st.button("🔍 Mulai Deteksi Kulit", type="primary", use_container_width=True):
        st.session_state.page = "Deteksi Kulit"
        st.rerun()


# =========================================================
# 10. HALAMAN DETEKSI KULIT
# =========================================================

elif st.session_state.page == "Deteksi Kulit":

    st.markdown('<div class="page-heading">🔍 Deteksi Penyakit Kulit</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="page-description">Unggah foto atau gunakan kamera. Sistem memeriksa kualitas gambar terlebih dahulu, kemudian menjalankan prediksi eksperimental MobileNetV2 untuk 15 kelas.</div>',
        unsafe_allow_html=True
    )

    render_html("""
    <div class="upload-panel">
        <div class="small-kicker">LANGKAH 1</div>
        <h3 style="color:#17344b;margin:7px 0;">Pilih sumber foto</h3>
        <p style="color:#718096;font-size:13px;margin:0;">
            Format gambar yang didukung: JPG, JPEG, dan PNG.
        </p>
    </div>
    """)

    source = st.radio(
        "Sumber gambar",
        ["Unggah Foto", "Kamera"],
        horizontal=True,
        key="photo_source",
        label_visibility="collapsed"
    )

    if st.session_state.last_photo_source is None:
        st.session_state.last_photo_source = source
    elif source != st.session_state.last_photo_source:
        st.session_state.photo_key += 1
        st.session_state.show_result = False
        st.session_state.current_photo_id = None
        st.session_state.prediction_result = None
        st.session_state.last_photo_source = source

    if source == "Unggah Foto":
        uploaded_image = st.file_uploader(
            "Pilih foto kulit",
            type=["jpg", "jpeg", "png"],
            help="Pilih satu gambar dengan format JPG, JPEG, atau PNG.",
            key=f"upload_foto_{st.session_state.photo_key}"
        )
    else:
        uploaded_image = st.camera_input(
            "Ambil foto menggunakan kamera",
            key=f"kamera_foto_{st.session_state.photo_key}"
        )

    if uploaded_image is not None:
        try:
            image_bytes = uploaded_image.getvalue()
            image = ImageOps.exif_transpose(Image.open(uploaded_image)).convert("RGB")
            photo_id = hashlib.sha256(image_bytes).hexdigest()

            if photo_id != st.session_state.current_photo_id:
                st.session_state.current_photo_id = photo_id
                st.session_state.prediction_result = None
                st.session_state.show_result = False

            # Periksa kualitas sebelum tombol analisis ditampilkan.
            quality_ok, quality_reasons, quality_metrics = assess_image_quality(image)

            st.markdown('<div class="section-title">Pratinjau Foto</div>', unsafe_allow_html=True)
            left, right = st.columns([1.05, 0.95], gap="large")

            with left:
                render_html('<div class="small-kicker">FOTO TERPILIH</div>')
                st.image(image, use_container_width=True)
                st.caption(
                    f"Ukuran gambar asli: {image.width} × {image.height} piksel"
                )

                if quality_ok:
                    st.success("Pemeriksaan kualitas awal lolos. Foto dapat dianalisis.")
                else:
                    st.error("Foto belum memenuhi kualitas minimum dan tidak akan dianalisis.")
                    for reason in quality_reasons:
                        st.warning(reason)

                with st.expander("Lihat detail pemeriksaan teknis foto"):
                    st.write(f"Resolusi: {quality_metrics['width']} × {quality_metrics['height']} piksel")
                    st.write(f"Indikator ketajaman (Laplacian): {quality_metrics['sharpness']:.2f}")
                    st.write(f"Kontras (deviasi standar): {quality_metrics['contrast']:.2f}")
                    st.write(f"Rata-rata kecerahan: {quality_metrics['brightness']:.2f} dari 255")
                    st.caption(
                        "Ambang ini merupakan pemeriksaan teknis otomatis dan bukan jaminan "
                        "bahwa foto berisi lesi yang benar atau dapat digunakan untuk diagnosis."
                    )

            with right:
                if quality_ok:
                    render_html("""
                    <div class="upload-panel" style="margin-top:0;">
                        <div class="small-kicker">LANGKAH 2</div>
                        <h3 style="color:#17344b;margin:7px 0;">Analisis dengan MobileNetV2</h3>
                        <p style="color:#718096;font-size:13px;line-height:1.7;">
                            Pemeriksaan teknis foto lolos. Tekan tombol analisis untuk menjalankan
                            model eksperimental. Hasil bukan diagnosis medis.
                        </p>
                    </div>
                    """)

                    if st.button(
                        "🔍 Analisis Foto dengan AI",
                        type="primary",
                        use_container_width=True,
                        key="run_ai_prediction"
                    ):
                        try:
                            with st.spinner("Model sedang menganalisis gambar..."):
                                model, class_names = load_model_assets()
                                input_array = prepare_image_for_model(image)
                                scores = model.predict(input_array, verbose=0)[0]

                                if scores.ndim != 1 or len(scores) != len(class_names):
                                    raise ValueError(
                                        "Bentuk keluaran prediksi model tidak sesuai dengan label kelas."
                                    )

                                top_indices = np.argsort(scores)[::-1][:3]
                                top_predictions = []
                                for class_index in top_indices:
                                    code = class_names[int(class_index)]
                                    top_predictions.append({
                                        "code": code,
                                        "score": float(scores[int(class_index)])
                                    })

                                st.session_state.prediction_result = {
                                    "photo_id": photo_id,
                                    "predictions": top_predictions
                                }
                            st.rerun()
                        except Exception as exc:
                            st.error(
                                "Prediksi belum dapat dijalankan. Pastikan file model dan "
                                "class_names.json tersedia di folder models serta TensorFlow aktif. "
                                f"Detail: {exc}"
                            )
                else:
                    render_html("""
                    <div class="upload-panel" style="margin-top:0;border-color:#f2c7c7;">
                        <div class="small-kicker" style="color:#b54747;">FOTO DITOLAK</div>
                        <h3 style="color:#17344b;margin:7px 0;">Silakan ambil atau unggah ulang</h3>
                        <p style="color:#718096;font-size:13px;line-height:1.7;">
                            Sistem menghentikan proses analisis karena satu atau lebih indikator
                            kualitas foto berada di bawah ambang. Gunakan foto yang fokus, cukup terang,
                            tidak tertutup, dan menampilkan area kulit dengan jelas.
                        </p>
                    </div>
                    """)

            # Hasil hanya ditampilkan untuk foto yang lolos pemeriksaan kualitas.
            result = st.session_state.prediction_result
            if quality_ok and result and result.get("photo_id") == photo_id:
                predictions = result["predictions"]
                best = predictions[0]
                best_code = best["code"]
                best_data = diseases[best_code]

                st.markdown('<div class="section-title">Hasil Prediksi Model</div>', unsafe_allow_html=True)
                render_html(f"""
                <div class="result-box">
                    <div class="result-label">PREDIKSI EKSPERIMENTAL • KODE {escape(best_code)}</div>
                    <div class="result-title">{escape(best_data['name'])}</div>
                    <p class="result-text">{escape(best_data['description'])}</p>
                    <hr>
                    <b style="color:#17344b;">Gejala umum pada kategori ini</b>
                    <p class="result-text">{escape(best_data['symptoms'])}</p>
                    <b style="color:#17344b;">Informasi umum</b>
                    <p class="result-text">{escape(best_data['advice'])}</p>
                </div>
                """)

                st.markdown("**Tiga keluaran skor tertinggi model**")
                for rank, item in enumerate(predictions, start=1):
                    label_data = diseases[item["code"]]
                    col_label, col_score = st.columns([3, 1])
                    with col_label:
                        st.write(f"{rank}. **{label_data['name']}** ({item['code']})")
                    with col_score:
                        st.write(f"**{item['score'] * 100:.2f}%**")
                    st.progress(max(0.0, min(1.0, item["score"])))

                report = read_test_report()
                if report and isinstance(report.get("test_accuracy"), (int, float)):
                    test_acc = float(report["test_accuracy"]) * 100
                    test_n = report.get("test_samples", "tidak diketahui")
                    st.warning(
                        f"Keterbatasan model: evaluasi terakhir menunjukkan test accuracy "
                        f"{test_acc:.2f}% pada {test_n} gambar. Skor keluaran model di atas "
                        "bukan probabilitas diagnosis dan tidak menunjukkan kepastian penyakit. "
                        "Hasil hanya untuk demonstrasi akademik, bukan untuk keputusan medis."
                    )
                else:
                    st.warning(
                        "Model masih eksperimental. Skor keluaran bukan probabilitas diagnosis. "
                        "Hasil ini tidak boleh digunakan untuk keputusan medis."
                    )

            st.divider()
            if st.button("🗑️ Hapus Foto dan Mulai Ulang", use_container_width=True):
                reset_photo()
                st.rerun()

        except (UnidentifiedImageError, OSError, ValueError) as exc:
            st.error(f"Foto tidak dapat dibaca atau diproses: {exc}")
    else:
        render_html("""
        <div class="info-card" style="margin-top:18px;padding:28px;">
            <div style="font-size:34px;margin-bottom:10px;">📸</div>
            <div class="small-kicker">MENUNGGU GAMBAR</div>
            <h3 style="margin-top:8px;">Belum Ada Foto</h3>
            <p>Unggah foto dari perangkat atau gunakan kamera. Pilih gambar yang fokus, cukup terang, dan menampilkan area kulit dengan jelas.</p>
        </div>
        """)
        st.session_state.show_result = False
        st.session_state.current_photo_id = None
        st.session_state.prediction_result = None


# =========================================================
# 11. HALAMAN INFORMASI PENYAKIT
# =========================================================

elif st.session_state.page == "Informasi Penyakit":

    st.markdown('<div class="page-heading">📚 Informasi Penyakit Kulit</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="page-description">Cari dan pelajari informasi umum mengenai kategori penyakit kulit yang tersedia dalam prototipe.</div>',
        unsafe_allow_html=True
    )

    total_acne = sum(1 for code in diseases if code.startswith("AC"))
    total_other = len(diseases) - total_acne
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        render_html(f"""
        <div class="metric-card">
            <div class="metric-number">{total_acne}</div>
            <div class="metric-label">Subkategori Jerawat</div>
        </div>
        """)
    with c2:
        render_html(f"""
        <div class="metric-card">
            <div class="metric-number">{total_other}</div>
            <div class="metric-label">Kategori Penyakit Lainnya</div>
        </div>
        """)

    search = st.text_input(
        "Cari nama penyakit atau kode",
        placeholder="Contoh: blackhead, papula, eksim, AC10..."
    )

    filtered = {
        code: data
        for code, data in diseases.items()
        if search.lower() in data["name"].lower()
        or search.lower() in data["category"].lower()
        or search.lower() in code.lower()
    }

    st.caption(f"Menampilkan {len(filtered)} dari {len(diseases)} kategori.")

    acne_items = {code: data for code, data in filtered.items() if code.startswith("AC")}
    other_items = {code: data for code, data in filtered.items() if not code.startswith("AC")}

    tab_acne, tab_other = st.tabs([f"Jerawat ({len(acne_items)})", f"Penyakit lainnya ({len(other_items)})"])

    with tab_acne:
        render_disease_cards(acne_items)

    with tab_other:
        render_disease_cards(other_items)


# =========================================================
# 12. HALAMAN TENTANG APLIKASI
# =========================================================

elif st.session_state.page == "Tentang Aplikasi":

    st.markdown('<div class="page-heading">ℹ️ Tentang SkinCare AI</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="page-description">Gambaran umum, tujuan, dan teknologi yang digunakan dalam prototipe.</div>',
        unsafe_allow_html=True
    )

    render_html("""
    <div class="about-hero">
        <div class="small-kicker" style="color:#9de7df;">MENGENAL APLIKASI</div>
        <h2>SkinCare AI</h2>
        <p>
            SkinCare AI merupakan prototipe akademik untuk klasifikasi citra penyakit kulit. Antarmuka dibangun menggunakan Streamlit dan model eksperimen MobileNetV2 telah diintegrasikan untuk menghasilkan prediksi dari foto.
        </p>
    </div>
    """)

    st.markdown('<div class="section-title">Teknologi Pengembangan</div>', unsafe_allow_html=True)
    technologies = [
        ("Python", "Bahasa pemrograman utama untuk pengembangan aplikasi."),
        ("Streamlit", "Framework Python untuk membangun antarmuka aplikasi web."),
        ("CNN", "Keluarga metode Deep Learning untuk klasifikasi citra; model yang digunakan pada prototipe ini adalah MobileNetV2."),
        ("MobileNetV2", "Arsitektur CNN dengan transfer learning yang sudah dilatih pada dataset tahap awal."),
        ("TensorFlow", "Framework yang digunakan untuk melatih dan menjalankan model MobileNetV2.")
    ]

    tech_cols = st.columns(2, gap="medium")
    for index, (name, description) in enumerate(technologies):
        with tech_cols[index % 2]:
            with st.expander(f"{name}"):
                st.write(description)

    st.markdown('<div class="section-title">Tujuan Aplikasi</div>', unsafe_allow_html=True)
    goals = [
        "Mengembangkan prototipe deteksi penyakit kulit melalui foto.",
        "Memperkenalkan pemanfaatan Artificial Intelligence dalam pengolahan citra.",
        "Menyediakan informasi umum mengenai kategori penyakit kulit.",
        "Menjadi dasar pengembangan sistem klasifikasi citra berbasis Deep Learning."
    ]
    for goal in goals:
        st.markdown(f"- {goal}")

    render_html("""
    <div class="warning">
        <b>Disclaimer:</b> Model MobileNetV2 yang terintegrasi masih bersifat eksperimental. Evaluasi terakhir pada dataset uji awal menunjukkan akurasi 40% pada 50 gambar. Prediksi dan skor model tidak menggantikan pemeriksaan atau diagnosis dari dokter maupun tenaga kesehatan.
    </div>
    """)


# =========================================================
# 13. FOOTER
# =========================================================

render_html("""
<div class="footer">

    <b>SkinCare AI</b><br>

    Prototipe Sistem Informasi Deteksi Penyakit Kulit<br>

    Dikembangkan untuk keperluan akademik

</div>
""")
