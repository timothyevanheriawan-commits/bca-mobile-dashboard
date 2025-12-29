import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
import os

# Import file styles.py yang baru dibuat
from styles import apply_custom_css, COLORS, CHART_COLORS

# 1. PAGE CONFIG
st.set_page_config(
    page_title="BCA Mobile Intelligence",
    page_icon="B",
    layout="wide",
    initial_sidebar_state="expanded"
)


apply_custom_css()


# 2. TOPIC LABELS

CUSTOM_LABELS = {
    -1: "Outlier (Keluhan Campuran)",
    0:  "BCA Mobile Mantap/Stabil",
    1:  "Indikator Merah/Koneksi",
    2:  "Error Setelah Update",
    3:  "Review Umum (Buka Aplikasi)",
    4:  "Bug Scroll dan Cari Nama",
    5:  "Gagal QRIS dan Saldo Terpotong",
    6:  "Pujian Umum (Bagus/Baik)",
    7:  "Kemudahan Transaksi",
    8:  "Reputasi Bank BCA",
    9:  "Masalah SMS dan OTP",
    10: "Gagal Verifikasi Wajah",
    11: "UI Simple dan Praktis",
    12: "Sangat Membantu",
    13: "Kualitas Aplikasi (Good)",
    14: "Pelayanan CS Ramah",
    15: "Masalah Bukti Transfer",
    16: "Pindah HP/Ganti Device",
    17: "Cek Mutasi dan Saldo",
    18: "Isu Data Nasabah Prioritas",
    19: "Force Close / Aplikasi Keluar",
    20: "Error Terus-Menerus",
    21: "Verifikasi Ulang Terus",
    22: "Privasi dan Data Nasabah",
    23: "Masalah Sim Card",
    24: "Aplikasi Lambat/Lemot",
    25: "Susah Login",
    26: "Koneksi Wifi/Internet",
    27: "Bertransaksi Mudah",
    28: "Terima Kasih BCA",
    29: "Kode OTP Tidak Masuk",
    30: "Isu Aksesibilitas",
    31: "Keamanan dan Kenyamanan",
    32: "Cepat dan Akurat",
    33: "Topik Rekening Terbaru",
    34: "Kepuasan Nasabah (Puas)",
    35: "BCA is The Best",
    36: "Fitur Inbox/Hapus Pesan",
    37: "Masalah Buka Aplikasi",
    38: "Kasih Bintang Dulu",
    39: "Biaya Admin/Potongan",
    40: "Pujian Luar Biasa",
}


# 5. HELPER FUNCTIONS

def clean_topic_name(raw_name):
    if pd.isna(raw_name):
        return "Unknown Topic"
    raw_name = str(raw_name)
    try:
        if '_' in raw_name:
            parts = raw_name.split('_')
            topic_id = int(parts[0])
            if topic_id in CUSTOM_LABELS:
                return CUSTOM_LABELS[topic_id]
        topic_id = int(float(raw_name))
        if topic_id in CUSTOM_LABELS:
            return CUSTOM_LABELS[topic_id]
    except (ValueError, IndexError):
        pass
    if raw_name in CUSTOM_LABELS.values():
        return raw_name
    return raw_name


def clean_percentage(value):
    if pd.isna(value):
        return 0.0
    str_val = str(value).strip().lower()
    if 'inf' in str_val:
        return 0.0
    cleaned = str_val.replace('+', '').replace('%', '').replace(',', '.').strip()
    try:
        result = float(cleaned)
        if np.isinf(result) or result > 10000:
            return 0.0
        return result
    except ValueError:
        return 0.0


def render_metric_card(label, value, delta=None, delta_type="neutral", card_type="blue"):
    delta_class = ""
    if delta_type == "positive":
        delta_class = "positive"
    elif delta_type == "negative":
        delta_class = "negative"
    
    delta_html = f'<div class="metric-delta {delta_class}">{delta}</div>' if delta else ""
    
    return f"""
        <div class="metric-card {card_type}">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            {delta_html}
        </div>
    """


def render_priority_item(rank, name, score):
    return f"""
        <div class="priority-item">
            <div class="priority-rank">Prioritas #{rank}</div>
            <div class="priority-name">{name}</div>
            <div class="priority-score">Impact Score: {score:.2f}</div>
        </div>
    """


# 6. DATA LOADING

@st.cache_data
def load_data():
    df_trend = pd.DataFrame()
    df_impact = pd.DataFrame()
    df_spike = pd.DataFrame()
    df_sent = pd.DataFrame()

    if os.path.exists('dashboard_trend.csv'):
        try:
            df_trend = pd.read_csv('dashboard_trend.csv')
            if not df_trend.empty:
                df_trend['Timestamp'] = pd.to_datetime(df_trend['Timestamp'])
                topic_col = 'Topic' if 'Topic' in df_trend.columns else 'Topic_Name'
                if topic_col in df_trend.columns:
                    df_trend['Topic_Label'] = df_trend[topic_col].apply(clean_topic_name)
        except Exception as e:
            st.error(f"Error loading Trend: {e}")

    if os.path.exists('dashboard_impact.csv'):
        try:
            df_impact = pd.read_csv('dashboard_impact.csv')
            if not df_impact.empty:
                topic_col = 'Topic_ID' if 'Topic_ID' in df_impact.columns else 'Topic_Name'
                if topic_col in df_impact.columns:
                    df_impact['Topic_Label'] = df_impact[topic_col].apply(clean_topic_name)
        except Exception as e:
            st.error(f"Error loading Impact: {e}")

    if os.path.exists('dashboard_spike.csv'):
        try:
            if os.path.getsize('dashboard_spike.csv') > 0:
                df_spike = pd.read_csv('dashboard_spike.csv')
                if not df_spike.empty:
                    if 'Masalah (Topik)' in df_spike.columns:
                        df_spike['Topic_Label'] = df_spike['Masalah (Topik)'].apply(clean_topic_name)
                    if 'Kenaikan (%)' in df_spike.columns:
                        df_spike['Kenaikan_Numeric'] = df_spike['Kenaikan (%)'].apply(clean_percentage)
                        df_spike = df_spike[df_spike['Kenaikan_Numeric'] > 0]
                        df_spike['Kenaikan_Display'] = df_spike['Kenaikan_Numeric'].apply(lambda x: f"+{x:.1f}%")
        except Exception as e:
            df_spike = pd.DataFrame()

    if os.path.exists('dashboard_sentiment.csv'):
        try:
            df_sent = pd.read_csv('dashboard_sentiment.csv')
            if not df_sent.empty:
                if 'Topic_Name' in df_sent.columns:
                    df_sent['Topic_Label'] = df_sent['Topic_Name'].apply(clean_topic_name)
                elif 'Topic' in df_sent.columns:
                    df_sent['Topic_Label'] = df_sent['Topic'].apply(clean_topic_name)
        except Exception as e:
            df_sent = pd.DataFrame()
    
    return df_trend, df_impact, df_spike, df_sent

df_trend, df_impact, df_spike, df_sent = load_data()

if df_trend.empty:
    st.error("Data Trend kosong atau tidak dapat dimuat.")
    st.stop()


# 7. SIDEBAR

with st.sidebar:
    st.markdown("""
        <div class="sidebar-header">
            <img src="https://upload.wikimedia.org/wikipedia/commons/5/5c/Bank_Central_Asia.svg" 
                 width="100" style="filter: brightness(1.2); margin-bottom: 0.5rem;">
            <div style="color: #A0AEC0; font-size: 0.8rem; margin-top: 0.5rem;">
                Product Intelligence
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown('<div class="sidebar-label">Filter Topik</div>', unsafe_allow_html=True)
    
    if 'Topic_Label' in df_trend.columns:
        topic_volumes = df_trend.groupby('Topic_Label')['Frequency'].sum().sort_values(ascending=False)
        all_topics = topic_volumes.index.tolist()
        top_5_topics = all_topics[:5]
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Top 5", use_container_width=True, key="btn_top5"):
                st.session_state.selected = top_5_topics
        with col2:
            if st.button("Semua", use_container_width=True, key="btn_all"):
                st.session_state.selected = all_topics
        
        default_selection = st.session_state.get('selected', top_5_topics)
        selected_topics = st.multiselect(
            "Pilih topik:",
            options=all_topics,
            default=[t for t in default_selection if t in all_topics],
            format_func=lambda x: f"{x} ({topic_volumes.get(x, 0):,})",
            label_visibility="collapsed"
        )
        
        if not selected_topics:
            st.warning("Pilih minimal 1 topik.")
            st.stop()
        
        df_trend_filtered = df_trend[df_trend['Topic_Label'].isin(selected_topics)]
    else:
        st.error("Kolom Topic tidak ditemukan.")
        st.stop()
    
    st.markdown("---")
    st.markdown("""
        <div style="padding: 1rem; background: rgba(0,94,156,0.1); border-radius: 8px; border-left: 3px solid #005E9C;">
            <div style="font-size: 0.75rem; color: #A0AEC0; margin-bottom: 0.5rem; font-weight: 600;">TIPS</div>
            <div style="font-size: 0.85rem; color: #718096;">
                Pilih 3-5 topik untuk visualisasi optimal.
            </div>
        </div>
    """, unsafe_allow_html=True)


# 8. MAIN DASHBOARD


# Header
st.markdown("""
    <div class="header-container">
        <div class="header-title">Product Intelligence: BCA Mobile</div>
        <div class="header-subtitle">
            Analisis ulasan pengguna menggunakan Natural Language Processing
        </div>
    </div>
""", unsafe_allow_html=True)

# Calculate metrics
# 1. Hitung Total Reviews
if not df_trend_filtered.empty:
    total_reviews = int(df_trend_filtered['Frequency'].sum())
else:
    total_reviews = 0

try:
    monthly_data = df_trend_filtered.groupby('Timestamp')['Frequency'].sum()
    
    # Ambil index (tanggal) dengan nilai tertinggi
    peak_raw = monthly_data.idxmax()
    
    # PERBAIKAN: Paksa ubah ke format datetime dulu baru di-format string
    # Ini mengatasi error "str object has no attribute strftime"
    peak_month = pd.to_datetime(peak_raw).strftime('%B %Y')
    
    peak_value = int(monthly_data.max())
except Exception as e:
    # Optional: Print error di console biar tau kalau ada apa-apa
    # print(f"Error calculating peak: {e}") 
    peak_month, peak_value = "-", 0

try:
    if not df_impact.empty:
        worst_row = df_impact.sort_values('Impact_Score').iloc[0]
        worst_topic = worst_row['Topic_Label']
        worst_score = float(worst_row['Impact_Score'])
    else:
        worst_topic, worst_score = "-", 0
except:
    worst_topic, worst_score = "-", 0

try:
    if not df_spike.empty and 'Topic_Label' in df_spike.columns:
        spike_row = df_spike.sort_values('Kenaikan_Numeric', ascending=False).iloc[0]
        spike_topic = spike_row['Topic_Label']
        spike_pct = spike_row['Kenaikan_Numeric']
    else:
        spike_topic, spike_pct = "Tidak Ada", 0
except:
    spike_topic, spike_pct = "Tidak Ada", 0

# KPI Cards
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(render_metric_card(
        "Total Ulasan Terpilih", f"{total_reviews:,}", 
        "Dari topik yang dipilih", card_type="blue"
    ), unsafe_allow_html=True)

with col2:
    st.markdown(render_metric_card(
        "Puncak Keluhan", peak_month, 
        f"{peak_value:,} ulasan", card_type="green"
    ), unsafe_allow_html=True)

with col3:
    st.markdown(render_metric_card(
        "Isu Paling Kritis", worst_topic, 
        f"Score: {worst_score:.2f}", delta_type="negative", card_type="red"
    ), unsafe_allow_html=True)

with col4:
    if spike_pct > 0:
        st.markdown(render_metric_card(
            "Lonjakan Terbaru", spike_topic, 
            f"+{spike_pct:.1f}%", delta_type="negative", card_type="gold"
        ), unsafe_allow_html=True)
    else:
        st.markdown(render_metric_card(
            "Lonjakan Terbaru", "Sistem Stabil", 
            "Tidak ada anomali", delta_type="positive", card_type="gold"
        ), unsafe_allow_html=True)

st.markdown("<div style='height: 2rem;'></div>", unsafe_allow_html=True)


# 9. TABS

tab1, tab2, tab3, tab4 = st.tabs(["Tren Waktu", "Analisis Sentimen", "Dampak Rating", "Deteksi Anomali"])

# --- TAB 1: TRENDS ---
with tab1:
    st.markdown("### Dinamika Masalah Seiring Waktu")
    st.markdown('<p style="color: #718096; margin-bottom: 1.5rem;">Visualisasi tren volume keluhan berdasarkan periode waktu.</p>', unsafe_allow_html=True)
    
    fig_line = px.line(
        df_trend_filtered, x='Timestamp', y='Frequency', color='Topic_Label',
        markers=True, color_discrete_sequence=CHART_COLORS,
        labels={'Timestamp': 'Periode', 'Frequency': 'Jumlah Ulasan', 'Topic_Label': 'Topik'}
    )
    fig_line.update_traces(line=dict(width=2.5), marker=dict(size=7))
    fig_line.update_layout(
        height=480, plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color=COLORS["text_secondary"]),
        legend=dict(orientation="h", yanchor="bottom", y=-0.3, xanchor="center", x=0.5, font=dict(size=11)),
        xaxis=dict(gridcolor='rgba(48,54,61,0.5)', linecolor='rgba(48,54,61,0.5)'),
        yaxis=dict(gridcolor='rgba(48,54,61,0.5)', linecolor='rgba(48,54,61,0.5)'),
        margin=dict(l=20, r=20, t=30, b=100), hovermode='x unified'
    )
    st.plotly_chart(fig_line, use_container_width=True)
    
    with st.expander("Heatmap Intensitas"):
        heatmap_data = df_trend_filtered.pivot_table(index='Topic_Label', columns='Timestamp', values='Frequency', aggfunc='sum').fillna(0)
        heatmap_data.columns = pd.to_datetime(heatmap_data.columns).strftime('%b %Y')
        fig_heat = px.imshow(heatmap_data, aspect="auto", color_continuous_scale=[[0, '#0E1117'], [0.5, '#005E9C'], [1, '#A83232']])
        fig_heat.update_layout(height=max(350, len(heatmap_data) * 30), plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font=dict(color=COLORS["text_secondary"]))
        st.plotly_chart(fig_heat, use_container_width=True)

# --- TAB 2: SENTIMENT ---
with tab2:
    st.markdown("### Analisis Sentimen per Topik")
    st.markdown('<p style="color: #718096; margin-bottom: 1.5rem;">Distribusi sentimen untuk setiap topik.</p>', unsafe_allow_html=True)
    
    if not df_sent.empty:
        id_col = 'Topic_Label' if 'Topic_Label' in df_sent.columns else 'Topic_Name'
        if id_col in df_sent.columns:
            df_sent = df_sent[~df_sent[id_col].str.contains("Lainnya|Outlier", case=False, na=False)]
        if 'Topic_ID' in df_sent.columns:
            df_sent = df_sent[df_sent['Topic_ID'] != -1]
        
        sentiment_cols = [col for col in ['negative', 'neutral', 'positive', 'Negative', 'Neutral', 'Positive'] if col in df_sent.columns]
        
        if len(sentiment_cols) >= 2 and not df_sent.empty:
            neg_col = 'negative' if 'negative' in df_sent.columns else 'Negative'
            df_sent_sorted = df_sent.sort_values('Negative_Pct', ascending=True) if 'Negative_Pct' in df_sent.columns else df_sent.sort_values(neg_col, ascending=False) if neg_col in df_sent.columns else df_sent
            
            df_melt = df_sent_sorted.melt(id_vars=[id_col], value_vars=sentiment_cols, var_name='Sentimen', value_name='Jumlah Review')
            df_melt['Sentimen'] = df_melt['Sentimen'].str.lower()

            fig_sent = px.bar(df_melt, x="Jumlah Review", y=id_col, color="Sentimen", orientation='h',
                color_discrete_map={'negative': COLORS["danger"], 'neutral': '#4A5568', 'positive': COLORS["success"]})
            fig_sent.update_layout(barmode='stack', height=max(500, len(df_sent_sorted) * 28),
                plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font=dict(color=COLORS["text_secondary"]),
                xaxis_title="Jumlah Ulasan", yaxis_title="", legend=dict(orientation="h", y=-0.15, x=0.5, xanchor="center"))
            st.plotly_chart(fig_sent, use_container_width=True)
            
            if 'Negative_Pct' in df_sent.columns and not df_sent.empty:
                top_hated = df_sent.sort_values('Negative_Pct', ascending=False).iloc[0]
                st.markdown(f'<div class="alert-box alert-info"><strong>Insight:</strong> Topik "<strong>{top_hated[id_col]}</strong>" memiliki sentimen negatif tertinggi (<strong>{top_hated["Negative_Pct"]:.1f}%</strong>).</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="alert-box alert-warning">Kolom sentimen tidak lengkap.</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="alert-box alert-warning">File sentiment tidak tersedia.</div>', unsafe_allow_html=True)

    st.markdown("---")
    
    # ==========================================
    # VISUALISASI TAMBAHAN: SCATTER PLOT MATRIX
    # ==========================================
    col_scatter_left, col_scatter_right = st.columns([3, 1])
    
    with col_scatter_left:
        # ==========================================
    # VISUALISASI TAMBAHAN: SCATTER PLOT MATRIX (FULL WIDTH)
    # ==========================================
     st.subheader("Matriks Prioritas: Volume vs Kebencian")
    
    # Pindahkan Penjelasan ke dalam Expander agar Hemat Tempat & Grafik Lebar
    with st.expander("Klik untuk melihat Cara Baca Matriks Kuadran"):
        st.markdown("""
        <div style="display: flex; gap: 20px; flex-wrap: wrap;">
            <div style="flex: 1; min-width: 200px; border-left: 3px solid #EA5455; padding-left: 10px;">
                <strong>1. Pojok Kanan Atas (BAHAYA 🚨)</strong><br>
                <span style="font-size: 12px; color: #aaa;">Volume Tinggi + Sangat Negatif. Wajib fix sekarang.</span>
            </div>
            <div style="flex: 1; min-width: 200px; border-left: 3px solid #FF9F43; padding-left: 10px;">
                <strong>2. Pojok Kanan Bawah (FOKUS)</strong><br>
                <span style="font-size: 12px; color: #aaa;">Volume Rendah + Sangat Negatif. Masalah teknis spesifik.</span>
            </div>
            <div style="flex: 1; min-width: 200px; border-left: 3px solid #28C76F; padding-left: 10px;">
                <strong>3. Pojok Kiri Atas (POPULER)</strong><br>
                <span style="font-size: 12px; color: #aaa;">Volume Tinggi + Sentimen Baik. Fitur unggulan.</span>
            </div>
            <div style="flex: 1; min-width: 200px; border-left: 3px solid #A0AEC0; padding-left: 10px;">
                <strong>4. Pojok Kiri Bawah (AMAN)</strong><br>
                <span style="font-size: 12px; color: #aaa;">Volume Rendah + Sentimen Baik. Jarang dibahas.</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    if not df_sent.empty:
        # 1. Persiapan Data
        cols = [c for c in ['negative', 'neutral', 'positive'] if c in df_sent.columns]
        df_sent['Total_Reviews'] = df_sent[cols].sum(axis=1)
        
        if 'negative' in df_sent.columns:
            df_sent['Neg_Pct'] = (df_sent['negative'] / df_sent['Total_Reviews']) * 100
        else:
            df_sent['Neg_Pct'] = 0

        # FITUR RAPI 1: TEXT WRAPPING
        import textwrap
        def wrap_labels(text, width=20): 
            return "<br>".join(textwrap.wrap(str(text), width=width))
        
        # 1. DEFINISIKAN DULU (Pindahkan ke atas)
        id_col = 'Topic_Label' if 'Topic_Label' in df_sent.columns else 'Topic_Name'
        
        # 2. BARU GUNAKAN (Di bawahnya)
        df_sent['Label_Wrapped'] = df_sent[id_col].apply(lambda x: wrap_labels(x))


        # FITUR RAPI 2: SELECTIVE LABELING
        avg_vol = df_sent['Total_Reviews'].median()
        avg_neg = df_sent['Neg_Pct'].median()

        df_sent['Text_Display'] = df_sent.apply(
            lambda row: row['Label_Wrapped'] if (row['Total_Reviews'] > avg_vol or row['Neg_Pct'] > avg_neg) else "", 
            axis=1
        )

        # 2. Buat Scatter Plot
        fig_scatter = px.scatter(
            df_sent,
            x="Neg_Pct",
            y="Total_Reviews",
            size="Total_Reviews",
            color="Neg_Pct",
            text="Text_Display", # Gunakan label yang sudah difilter
            hover_name=id_col,
            color_continuous_scale="Reds",
            labels={"Neg_Pct": "Persentase Negatif (%)", "Total_Reviews": "Volume"}
        )

        # 3. Styling Grafik
        fig_scatter.update_traces(
            textposition='top center',
            textfont=dict(size=11),
            marker=dict(line=dict(width=1, color='DarkSlateGrey'), opacity=0.8)
        )
        
        # Garis Kuadran
        fig_scatter.add_vline(x=avg_neg, line_width=1, line_dash="dash", line_color="grey")
        fig_scatter.add_hline(y=avg_vol, line_width=1, line_dash="dash", line_color="grey")

        # Layout Full Width
        fig_scatter.update_layout(
            height=700, # Makin tinggi makin jelas
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#FAFAFA'),
            showlegend=False,
            margin=dict(l=40, r=40, t=40, b=40)
        )
        
        # Render Full Width (Tanpa Kolom)
        st.plotly_chart(fig_scatter, use_container_width=True)

# --- TAB 3: IMPACT ---
with tab3:
    st.markdown("### Analisis Dampak terhadap Rating")
    st.markdown('<p style="color: #718096; margin-bottom: 1.5rem;">Pengaruh setiap topik terhadap rating aplikasi.</p>', unsafe_allow_html=True)
    
    if not df_impact.empty:
        col_chart, col_info = st.columns([3, 1], gap="large")
        
        with col_chart:
            df_impact_sorted = df_impact.sort_values('Impact_Score', ascending=True).copy()
            df_impact_sorted['Kategori'] = df_impact_sorted['Impact_Score'].apply(lambda x: 'Merusak Rating' if x < 0 else 'Meningkatkan Rating')
            
            fig_bar = px.bar(df_impact_sorted, x='Impact_Score', y='Topic_Label', color='Kategori', orientation='h',
                color_discrete_map={'Merusak Rating': COLORS["danger"], 'Meningkatkan Rating': COLORS["success"]}, text='Impact_Score')
            fig_bar.update_traces(texttemplate='%{text:.2f}', textposition='outside', textfont=dict(size=10, color=COLORS["text_secondary"]))
            fig_bar.update_layout(height=max(500, len(df_impact_sorted) * 30), plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color=COLORS["text_secondary"]), xaxis=dict(title="Impact Score", gridcolor='rgba(48,54,61,0.5)'), yaxis=dict(title=""),
                legend=dict(orientation="h", y=-0.12, x=0.5, xanchor="center"), margin=dict(l=20, r=100, t=20, b=80))
            fig_bar.add_vline(x=0, line_dash="dash", line_color=COLORS["card_border"], line_width=2)
            st.plotly_chart(fig_bar, use_container_width=True)
        
        with col_info:
            st.markdown("#### Panduan")
            st.markdown(f'<div class="alert-box alert-info"><strong>Cara Membaca:</strong><br><br><span style="color: {COLORS["danger"]};">Merah</span> = Menurunkan rating<br><span style="color: {COLORS["success"]};">Hijau</span> = Meningkatkan rating</div>', unsafe_allow_html=True)
            st.markdown("#### Top 3 Prioritas")
            for idx, (_, row) in enumerate(df_impact_sorted.head(3).iterrows(), 1):
                st.markdown(render_priority_item(idx, row['Topic_Label'], row['Impact_Score']), unsafe_allow_html=True)
    else:
        st.markdown('<div class="alert-box alert-warning">Data Impact tidak tersedia.</div>', unsafe_allow_html=True)

# --- TAB 4: ANOMALY ---
with tab4:
    st.markdown("### Sistem Deteksi Anomali")
    st.markdown('<p style="color: #718096; margin-bottom: 1.5rem;">Topik dengan lonjakan lebih dari 50% dari bulan sebelumnya.</p>', unsafe_allow_html=True)
    
    with st.expander("Panduan Interpretasi"):
        st.markdown("""
            **KRITIS:** Topik berkaitan dengan Error, Gagal, Bug. Perlu tindakan segera.
            
            **TREN NAIK:** Topik umum atau positif yang meningkat. Monitor saja.
        """)

    if not df_spike.empty:
        negative_keywords = ["gagal", "error", "bug", "masalah", "sulit", "susah", "lambat", "lemot", "rusak", "gangguan", "merah", "potong", "force close", "otp", "verifikasi"]
        
        def get_status(topic_name):
            topic_lower = str(topic_name).lower()
            if any(k in topic_lower for k in negative_keywords):
                return "KRITIS"
            elif "outlier" in topic_lower:
                return "INFO"
            return "TREN NAIK"

        df_spike['Status'] = df_spike['Topic_Label'].apply(get_status)
        total_critical = df_spike[df_spike['Status'] == "KRITIS"].shape[0]
        max_increase = df_spike['Kenaikan_Numeric'].max()
        
        col_m1, col_m2, col_m3 = st.columns(3)
        with col_m1:
            st.markdown(render_metric_card("Total Anomali", f"{len(df_spike)} Topik", "Terdeteksi", card_type="blue"), unsafe_allow_html=True)
        with col_m2:
            st.markdown(render_metric_card("Isu Kritis", f"{total_critical} Topik", "Perlu perhatian", delta_type="negative", card_type="red"), unsafe_allow_html=True)
        with col_m3:
            st.markdown(render_metric_card("Lonjakan Tertinggi", f"+{max_increase:,.0f}%", "Maksimum", card_type="gold"), unsafe_allow_html=True)
        
        st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)
        st.markdown("#### Detail Anomali")
        
        df_spike_sorted = df_spike.sort_values(by=['Status', 'Kenaikan_Numeric'], ascending=[True, False])
        display_df = df_spike_sorted[['Bulan', 'Status', 'Topic_Label', 'Kenaikan_Display']].copy()
        display_df.columns = ['Periode', 'Status', 'Topik', 'Kenaikan']

        def style_status(val):
            if val == "KRITIS":
                return 'background-color: rgba(168, 50, 50, 0.3); color: #FF6B6B; font-weight: 600;'
            elif val == "TREN NAIK":
                return 'background-color: rgba(27, 127, 78, 0.3); color: #68D391; font-weight: 600;'
            return ''

        st.dataframe(
            # Ganti .applymap menjadi .map
            display_df.style.map(style_status, subset=['Status']), 
            use_container_width=True, 
            height=400
        )
    else:
        st.markdown('<div class="alert-box alert-success"><strong>Sistem Stabil</strong><br>Tidak ada anomali terdeteksi.</div>', unsafe_allow_html=True)


# 10. FOOTER

st.markdown("""
<div class="custom-footer">
    Developed for Text Web Mining Final Project<br>
    Product Intelligence Dashboard • v1.0
</div>
""", unsafe_allow_html=True)