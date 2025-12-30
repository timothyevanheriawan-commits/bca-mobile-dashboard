import streamlit as st

COLORS = {
    "primary": "#005E9C",
    "primary_dark": "#004A7C",
    "secondary": "#0E1117",
    "accent": "#00A8E8",
    "success": "#1B7F4E",
    "danger": "#A83232",
    "warning": "#B8860B",
    "text_primary": "#FFFFFF",
    "text_secondary": "#A0AEC0",
    "text_muted": "#718096",
    "card_bg": "#161B22",
    "card_border": "#30363D",
}

CHART_COLORS = [
    "#005E9C", "#00A8E8", "#1B7F4E", "#A83232", "#B8860B",
    "#6B5B95", "#88B04B", "#F7CAC9", "#92A8D1", "#955251",
]

def apply_custom_css():
    st.markdown(f"""
    <style>
        /* Sembunyikan elemen bawaan Streamlit */
        #MainMenu {{visibility: hidden;}}
        footer {{visibility: hidden;}}
        .stDeployButton {{display: none;}}
        .viewerBadge_container__r5tak {{display: none;}}
        .styles_viewerBadge__CvC9N {{display: none;}}
        
        /* PADDING & CONTAINER */
        .block-container {{
            padding: 2rem 3rem 2rem 3rem;
            max-width: 1400px;
        }}
        
        section[data-testid="stSidebar"] > div {{
            padding-top: 1rem;
            background-color: {COLORS["secondary"]};
        }}
        
        /* BACKGROUND */
        .stApp {{
            background-color: {COLORS["secondary"]};
        }}
        
        /* TYPOGRAPHY */
        h1 {{
            font-size: 2rem !important;
            font-weight: 700 !important;
            color: {COLORS["text_primary"]} !important;
            letter-spacing: -0.5px;
        }}
        
        h2, .stSubheader {{
            font-size: 1.4rem !important;
            font-weight: 600 !important;
            color: {COLORS["text_primary"]} !important;
            margin-top: 1.5rem !important;
        }}
        
        h3 {{
            font-size: 1.1rem !important;
            font-weight: 600 !important;
            color: {COLORS["text_secondary"]} !important;
        }}
        
        p, .stMarkdown {{
            color: {COLORS["text_secondary"]} !important;
            line-height: 1.6;
        }}
        
        /* METRIC CARDS */
        .metric-card {{
            background: {COLORS["card_bg"]};
            border: 1px solid {COLORS["card_border"]};
            border-radius: 12px;
            padding: 1.25rem 1.5rem;
            height: 100%;
            transition: all 0.2s ease;
        }}
        
        .metric-card:hover {{
            border-color: {COLORS["primary"]};
            box-shadow: 0 4px 20px rgba(0, 94, 156, 0.15);
        }}
        
        .metric-card.blue {{ border-left: 4px solid {COLORS["primary"]}; }}
        .metric-card.green {{ border-left: 4px solid {COLORS["success"]}; }}
        .metric-card.red {{ border-left: 4px solid {COLORS["danger"]}; }}
        .metric-card.gold {{ border-left: 4px solid {COLORS["warning"]}; }}
        
        .metric-label {{
            font-size: 0.75rem;
            color: {COLORS["text_muted"]};
            text-transform: uppercase;
            letter-spacing: 0.8px;
            margin-bottom: 0.5rem;
            font-weight: 500;
        }}
        
        .metric-value {{
            font-size: 1.5rem;
            font-weight: 700;
            color: {COLORS["text_primary"]};
            line-height: 1.3;
            word-wrap: break-word;
            margin-bottom: 0.25rem;
        }}
        
        .metric-delta {{
            font-size: 0.85rem;
            color: {COLORS["text_secondary"]};
        }}
        
        .metric-delta.positive {{ color: {COLORS["success"]}; }}
        .metric-delta.negative {{ color: {COLORS["danger"]}; }}
        
        /* HEADER BANNER */
        .header-container {{
            background: linear-gradient(135deg, {COLORS["primary"]} 0%, {COLORS["primary_dark"]} 100%);
            border-radius: 12px;
            padding: 2rem 2.5rem;
            margin-bottom: 2rem;
            border: 1px solid rgba(255,255,255,0.1);
        }}
        
        .header-title {{
            font-size: 1.75rem;
            font-weight: 700;
            color: #FFFFFF;
            margin: 0 0 0.5rem 0;
        }}
        
        .header-subtitle {{
            font-size: 0.95rem;
            color: rgba(255,255,255,0.75);
            margin: 0;
        }}
        
        /* TABS */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 0;
            background-color: {COLORS["card_bg"]};
            border-radius: 10px;
            padding: 6px;
            border: 1px solid {COLORS["card_border"]};
        }}
        
        .stTabs [data-baseweb="tab"] {{
            border-radius: 8px;
            padding: 0.75rem 1.5rem;
            color: {COLORS["text_secondary"]};
            font-weight: 500;
            font-size: 0.9rem;
        }}
        
        .stTabs [data-baseweb="tab"]:hover {{
            color: {COLORS["text_primary"]};
            background-color: rgba(255,255,255,0.05);
        }}
        
        .stTabs [aria-selected="true"] {{
            background: {COLORS["primary"]} !important;
            color: #FFFFFF !important;
            border-bottom-color: {COLORS["primary"]} !important;
        }}
        
        /* ALERT BOXES */
        .alert-box {{
            border-radius: 8px;
            padding: 1rem 1.25rem;
            margin: 1rem 0;
            border-left: 4px solid;
        }}
        
        .alert-info {{ background: rgba(0, 94, 156, 0.1); border-color: {COLORS["primary"]}; }}
        .alert-success {{ background: rgba(27, 127, 78, 0.1); border-color: {COLORS["success"]}; }}
        .alert-danger {{ background: rgba(168, 50, 50, 0.1); border-color: {COLORS["danger"]}; }}
        
        /* SIDEBAR */
        .sidebar-header {{
            text-align: center;
            padding: 1rem 0 1.5rem 0;
            border-bottom: 1px solid {COLORS["card_border"]};
            margin-bottom: 1.5rem;
        }}
        
        .sidebar-label {{
            font-size: 0.7rem;
            color: {COLORS["text_muted"]};
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 0.75rem;
            font-weight: 600;
        }}
        
        /* BUTTONS */
        .stButton > button {{
            background: {COLORS["card_bg"]};
            border: 1px solid {COLORS["card_border"]};
            color: {COLORS["text_secondary"]};
            font-weight: 500;
            border-radius: 8px;
            transition: all 0.2s ease;
        }}
        
        .stButton > button:hover {{
            background: {COLORS["primary"]};
            border-color: {COLORS["primary"]};
            color: #FFFFFF;
        }}
        
        /* TABLE & EXPANDER */
        .stDataFrame {{
            border: 1px solid {COLORS["card_border"]};
            border-radius: 10px;
            overflow: hidden;
        }}
        
        .streamlit-expanderHeader {{
            background: {COLORS["card_bg"]};
            border: 1px solid {COLORS["card_border"]};
            border-radius: 8px;
            color: {COLORS["text_secondary"]} !important;
        }}
        
        /* Mengatur container TAG biru */
        span[data-baseweb="tag"] {{
            height: auto !important;        /* Tinggi otomatis menyesuaikan teks */
            padding: 8px 10px !important;   /* Beri ruang napas */
            white-space: normal !important; /* Izinkan teks turun baris */
            background-color: {COLORS["primary_dark"]} !important; /* Jadi Biru BCA */

        }}
        
        /* Mengatur TEKS di dalam tag */
        span[data-baseweb="tag"] span {{
            white-space: normal !important; /* Paksa text wrapping */
            max-width: 100% !important;     /* Gunakan lebar penuh */
            overflow: visible !important;   /* Jangan sembunyikan teks */
            line-height: 1.4 !important;    /* Jarak antar baris */
            background-color: {COLORS["primary_dark"]} !important; /* Jadi Biru BCA */

        }}

        li[aria-selected="false"]:hover {{
            background-color: rgba(0, 96, 175, 0.1) !important;
            color: {COLORS["primary"]} !important;
        }}

        div[data-baseweb="select"] > div:focus-within {{
            border-color: {COLORS["primary"]} !important;
        }}
        
        hr {{
            border: none;
            height: 1px;
            background: {COLORS["card_border"]};
            margin: 2rem 0;
        }}

        /* Garis indikator aktif (yang tadinya merah) */
        div[data-baseweb="tab-highlight"] {{
            background-color: {COLORS["primary_dark"]} !important; /* Jadi Biru BCA */
        }}

  
        
        /* Garis fokus saat diklik */
        button[data-baseweb="tab"]:focus {{
            background-color: transparent !important;
        }}

        /* ========================================
           FIX 3: DROPDOWN MENU LIST (Saat diklik)
           Agar pilihan di list tidak terpotong juga
           ======================================== */
        ul[data-baseweb="menu"] li {{
            white-space: normal !important;
            height: auto !important;
            padding-top: 10px;
            padding-bottom: 10px;
        }}

        .priority-container {{
            background-color: #161B22; /* Background Gelap */
            border: 1px solid #30363D;
            border-radius: 12px;
            padding: 20px;
            height: 100%;
        }}
        
        .priority-header {{
            color: #FFFFFF;
            font-size: 18px;
            font-weight: 700;
            margin-bottom: 20px;
            border-bottom: 1px solid #30363D;
            padding-bottom: 10px;
        }}

        .priority-item {{
            background-color: #0D1117; /* Lebih gelap dari container */
            border-left: 4px solid #A83232; /* Garis Merah di kiri */
            border-radius: 6px;
            padding: 12px 15px;
            margin-bottom: 12px;
            transition: transform 0.2s;
        }}
        
        .priority-item:hover {{
            transform: translateX(5px); /* Efek gerak dikit pas hover */
            border-left-color: #FF6B6B;
        }}

        .priority-rank {{
            font-size: 11px;
            color: #8B949E;
            text-transform: uppercase;
            letter-spacing: 1px;
            font-weight: 600;
            margin-bottom: 4px;
        }}

        .priority-topic {{
            font-size: 15px;
            color: #E6EDF3;
            font-weight: 600;
            margin-bottom: 4px;
            white-space: normal; /* Agar teks panjang turun ke bawah */
        }}

        .priority-score {{
            font-size: 13px;
            color: #FF7B72; /* Warna Merah Muda */
            font-weight: 500;
        }}

        /* ========================================
           STYLE BARU: FOOTER
           ======================================== */
        .custom-footer {{
            margin-top: 50px;
            padding-top: 20px;
            border-top: 1px solid #30363D;
            text-align: center;
            color: #8B949E;
            font-size: 12px;
        }}
        
        .custom-footer b {{
            color: #005E9C; /* Biru BCA */
        }}

        .metric-card {{
    padding: 1.25rem;
    border-radius: 12px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.06);
}}

        /* ========================================
           STYLE: REVIEW CARDS (Tab 4)
           ======================================== */
        .review-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 16px;
        }}
        
        .review-count {{
            color: {COLORS["text_secondary"]};
            font-size: 14px;
        }}
        
        .review-count b {{
            color: {COLORS["text_primary"]};
        }}
        
        .review-badge {{
            background: rgba(0, 94, 156, 0.2);
            color: {COLORS["accent"]};
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: 500;
        }}
        
        .review-card {{
            background: {COLORS["card_bg"]};
            border: 1px solid {COLORS["card_border"]};
            border-radius: 8px;
            padding: 16px 20px;
            margin-bottom: 12px;
            transition: all 0.2s ease;
        }}
        
        .review-card:hover {{
            border-color: {COLORS["primary"]};
            transform: translateX(4px);
        }}
        
        .review-card.negative {{
            border-left: 4px solid {COLORS["danger"]};
        }}
        
        .review-card.positive {{
            border-left: 4px solid {COLORS["success"]};
        }}
        
        .review-card.neutral {{
            border-left: 4px solid {COLORS["warning"]};
        }}
        
        .review-meta {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 12px;
        }}
        
        .review-date {{
            color: {COLORS["text_muted"]};
            font-size: 12px;
            font-weight: 500;
        }}
        
        .sentiment-badge {{
            padding: 4px 10px;
            border-radius: 6px;
            font-size: 11px;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        
        .sentiment-badge.negative {{
            background: rgba(168, 50, 50, 0.15);
            color: #FF7B72;
        }}
        
        .sentiment-badge.positive {{
            background: rgba(27, 127, 78, 0.15);
            color: #7EE2A8;
        }}
        
        .sentiment-badge.neutral {{
            background: rgba(184, 134, 11, 0.15);
            color: #D4A84B;
        }}
        
        .review-text {{
            color: #E6EDF3;
            font-size: 14px;
            line-height: 1.6;
            font-style: italic;
        }}
        
        .review-empty {{
            background: rgba(0, 94, 156, 0.1);
            border: 1px solid {COLORS["card_border"]};
            border-left: 4px solid {COLORS["primary"]};
            border-radius: 8px;
            padding: 20px;
            text-align: center;
            color: {COLORS["text_secondary"]};
        }}
        
        .review-warning {{
            background: rgba(184, 134, 11, 0.1);
            border: 1px solid {COLORS["card_border"]};
            border-left: 4px solid {COLORS["warning"]};
            border-radius: 8px;
            padding: 20px;
            text-align: center;
            color: #D4A84B;
        }}
    </style>
    """, unsafe_allow_html=True)