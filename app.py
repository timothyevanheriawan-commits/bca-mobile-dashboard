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
    page_icon="https://www.bca.co.id/favicon.ico",
    layout="wide",
    initial_sidebar_state="collapsed"
)

apply_custom_css()


# 2. TOPIC LABELS

CUSTOM_LABELS = {
    -1: "Outlier (Keluhan Campuran)",
    0: "Ulasan Umum (Campuran)",
    1: "Masalah Indikator Merah/Koneksi",
    2: "Review Aplikasi Umum",
    3: "Gagal QRIS & Saldo Terpotong",
    4: "Error Setelah Update Aplikasi",
    5: "Bug Scroll & Cari Daftar Transfer",
    6: "Pujian Umum (Bagus/Bermanfaat)",
    7: "Kemudahan Transaksi",
    8: "Reputasi Bank BCA",
    9: "Gagal Verifikasi Wajah (Biometrik)",
    10: "Masalah SMS & Pulsa Verifikasi",
    11: "UI Simple & Mudah Digunakan",
    12: "Aplikasi Sangat Membantu",
    13: "Kualitas Aplikasi (Good)",
    14: "Masalah Bukti Transfer",
    15: "Pindah HP / Ganti Device",
    16: "Cek Mutasi & Saldo",
    17: "Layanan Customer Service",
    18: "Isu Data & Nasabah Prioritas",
    19: "Verifikasi Berulang (Sedot Pulsa)",
    20: "Masalah Deteksi SIM Card",
    21: "Aplikasi Sering Error/Crash",
    22: "Force Close / Keluar Sendiri",
    23: "Privasi & Keamanan Data",
    24: "Koneksi Internet/Wifi Terputus",
    25: "Susah Login",
    26: "Isu Izin Aksesibilitas (Accessibility)",
    27: "Kode OTP Tidak Masuk",
    28: "Pengalaman Transaksi (Positif)",
    29: "Rasa Aman & Nyaman",
    30: "Ucapan Terima Kasih",
    31: "Gagal Buka Aplikasi (Stuck)",
    32: "Kinerja Cepat & Responsif",
    33: "Topik Lainnya (Noise)",
    34: "Kepuasan Nasabah (Puas)",
    35: "BCA Terbaik (General)",
    36: "Aplikasi Lag/Lambat",
    37: "Fitur Inbox & Hapus Pesan",
    38: "Delay Transaksi",
    39: "Biaya Admin & Potongan",
    40: "Rating Bintang (Meta)",
}


# 3. HELPER FUNCTIONS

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


# 4. DATA LOADING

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

    if os.path.exists('dashboard_reviews.csv'):
        df_reviews = pd.read_csv('dashboard_reviews.csv')
        df_reviews['Topic_Name'] = df_reviews['Topic_ID'].apply(clean_topic_name)
    else:
        df_reviews = pd.DataFrame()
        
    return df_trend, df_impact, df_spike, df_sent, df_reviews        

df_trend, df_impact, df_spike, df_sent, df_reviews = load_data()

if df_trend.empty:
    st.error("Data Trend kosong atau tidak dapat dimuat.")
    st.stop()


# 5. MAIN DASHBOARD - HEADER

st.markdown("""
    <div class="header-container">
        <div class="header-title">Product Intelligence: BCA Mobile</div>
        <div class="header-subtitle">
            Analisis ulasan pengguna menggunakan Natural Language Processing
        </div>
    </div>
""", unsafe_allow_html=True)


# 6. CALCULATE METRICS (menggunakan data FULL)

total_reviews_all = int(df_trend['Frequency'].sum())

try:
    monthly_data = df_trend.groupby('Timestamp')['Frequency'].sum()
    peak_raw = monthly_data.idxmax()
    peak_month = pd.to_datetime(peak_raw).strftime('%B %Y')
    peak_value = int(monthly_data.max())
except Exception:
    peak_month, peak_value = "-", 0

try:
    if not df_impact.empty:
        worst_row = df_impact.sort_values('Impact_Score').iloc[0]
        worst_topic = worst_row['Topic_Label']
        worst_score = float(worst_row['Impact_Score'])
    else:
        worst_topic, worst_score = "-", 0
except Exception:
    worst_topic, worst_score = "-", 0

try:
    if not df_spike.empty and 'Topic_Label' in df_spike.columns:
        spike_row = df_spike.sort_values('Kenaikan_Numeric', ascending=False).iloc[0]
        spike_topic = spike_row['Topic_Label']
        spike_pct = spike_row['Kenaikan_Numeric']
    else:
        spike_topic, spike_pct = "Tidak Ada", 0
except Exception:
    spike_topic, spike_pct = "Tidak Ada", 0


# 7. KPI CARDS

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(render_metric_card(
        "Total Ulasan", f"{total_reviews_all:,}", 
        "Seluruh periode", card_type="blue"
    ), unsafe_allow_html=True)

with col2:
    st.markdown(render_metric_card(
        "Puncak Keluhan", peak_month, 
        f"{peak_value:,} ulasan", card_type="blue"
    ), unsafe_allow_html=True)

with col3:
    st.markdown(render_metric_card(
        "Isu Paling Kritis", worst_topic, 
        f"Score: {worst_score:.2f}", delta_type="negative", card_type="blue"
    ), unsafe_allow_html=True)

with col4:
    if spike_pct > 0:
        st.markdown(render_metric_card(
            "Lonjakan Terbaru", spike_topic, 
            f"+{spike_pct:.1f}%", delta_type="negative", card_type="blue"
        ), unsafe_allow_html=True)
    else:
        st.markdown(render_metric_card(
            "Lonjakan Terbaru", "Sistem Stabil", 
            "Tidak ada anomali", delta_type="positive", card_type="blue"
        ), unsafe_allow_html=True)

st.markdown("<div style='height: 2rem;'></div>", unsafe_allow_html=True)


# 8. TABS

tab1, tab2, tab3, tab4 = st.tabs(["Tren Waktu", "Analisis Sentimen", "Dampak Rating", "Suara Nasabah"])


# --- TAB 1: TRENDS ---
with tab1:
    st.markdown("### Dinamika Masalah Seiring Waktu")
    st.markdown(
        '<p style="color: #718096; margin-bottom: 1rem;">'
        'Visualisasi tren volume keluhan berdasarkan periode waktu.'
        '</p>', 
        unsafe_allow_html=True
    )
    
    # FILTER SECTION
    st.markdown("#### Filter Topik")
    
    if 'Topic_Label' in df_trend.columns:
        topic_volumes = df_trend.groupby('Topic_Label')['Frequency'].sum().sort_values(ascending=False)
        all_topics = topic_volumes.index.tolist()
        top_5_topics = all_topics[:5]
        
        # Quick Select Buttons
        col_btn1, col_btn2, col_spacer = st.columns([1, 1, 4])
        with col_btn1:
            if st.button("Top 5 Topik", use_container_width=True, key="btn_top5"):
                st.session_state.selected = top_5_topics
        with col_btn2:
            if st.button("Semua Topik", use_container_width=True, key="btn_all"):
                st.session_state.selected = all_topics
        
        # Multiselect
        default_selection = st.session_state.get('selected', top_5_topics)
        selected_topics = st.multiselect(
            "Pilih topik yang ingin ditampilkan:",
            options=all_topics,
            default=[t for t in default_selection if t in all_topics],
            format_func=lambda x: f"{x} ({topic_volumes.get(x, 0):,} ulasan)",
            help="Pilih 3-5 topik untuk visualisasi optimal"
        )
        
        if not selected_topics:
            st.warning("Pilih minimal 1 topik untuk menampilkan grafik.")
            st.stop()
        
        df_trend_filtered = df_trend[df_trend['Topic_Label'].isin(selected_topics)]
        
        # Info Box
        total_selected = int(df_trend_filtered['Frequency'].sum())
        st.markdown(
            f'<div class="filter-info-box">'
            f'<strong>{len(selected_topics)}</strong> topik terpilih &nbsp;|&nbsp; '
            f'Total <strong>{total_selected:,}</strong> ulasan'
            f'</div>',
            unsafe_allow_html=True
        )
        
    else:
        st.error("Kolom Topic tidak ditemukan.")
        st.stop()
    
    st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)
    
    # LINE CHART
    fig_line = px.line(
        df_trend_filtered, 
        x='Timestamp', 
        y='Frequency', 
        color='Topic_Label',
        markers=True, 
        color_discrete_sequence=CHART_COLORS,
        labels={'Timestamp': 'Periode', 'Frequency': 'Jumlah Ulasan', 'Topic_Label': 'Topik'}
    )
    fig_line.update_traces(line=dict(width=2.5), marker=dict(size=7))
    fig_line.update_layout(
        height=480, 
        plot_bgcolor='rgba(0,0,0,0)', 
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color=COLORS["text_secondary"]),
        legend=dict(
            orientation="h", 
            yanchor="bottom", 
            y=-0.3, 
            xanchor="center", 
            x=0.5, 
            font=dict(size=11)
        ),
        xaxis=dict(gridcolor='rgba(48,54,61,0.5)', linecolor='rgba(48,54,61,0.5)'),
        yaxis=dict(gridcolor='rgba(48,54,61,0.5)', linecolor='rgba(48,54,61,0.5)'),
        margin=dict(l=20, r=20, t=30, b=100), 
        hovermode='x unified'
    )
    st.plotly_chart(fig_line, use_container_width=True)
    
    # HEATMAP
    with st.expander("Lihat Heatmap Intensitas"):
        heatmap_data = df_trend_filtered.pivot_table(
            index='Topic_Label', 
            columns='Timestamp', 
            values='Frequency', 
            aggfunc='sum'
        ).fillna(0)
        heatmap_data.columns = pd.to_datetime(heatmap_data.columns).strftime('%b %Y')
        
        fig_heat = px.imshow(
            heatmap_data, 
            aspect="auto", 
            color_continuous_scale=[
                [0.0, "#B5E5F9"],
                [0.3, '#4FC3F7'],
                [0.7, '#0288D1'],
                [1.0, '#01579B']
            ],
        )
        fig_heat.update_layout(
            height=max(350, len(heatmap_data) * 30), 
            plot_bgcolor='rgba(0,0,0,0)', 
            paper_bgcolor='rgba(0,0,0,0)', 
            font=dict(color=COLORS["text_secondary"])
        )
        st.plotly_chart(fig_heat, use_container_width=True)


# --- TAB 2: SENTIMENT ---
with tab2:
    st.markdown("### Analisis Sentimen per Topik")
    st.markdown(
        '<p style="color: #718096; margin-bottom: 1.5rem;">'
        'Distribusi sentimen untuk setiap topik.'
        '</p>', 
        unsafe_allow_html=True
    )
    
    if not df_sent.empty:
        id_col = 'Topic_Label' if 'Topic_Label' in df_sent.columns else 'Topic_Name'
        
        # Filter outliers
        if id_col in df_sent.columns:
            df_sent = df_sent[~df_sent[id_col].str.contains("Lainnya|Outlier", case=False, na=False)]
        if 'Topic_ID' in df_sent.columns:
            df_sent = df_sent[df_sent['Topic_ID'] != -1]
        
        sentiment_cols = [col for col in ['negative', 'neutral', 'positive', 'Negative', 'Neutral', 'Positive'] if col in df_sent.columns]
        
        if len(sentiment_cols) >= 2 and not df_sent.empty:
            neg_col = 'negative' if 'negative' in df_sent.columns else 'Negative'
            
            if 'Negative_Pct' in df_sent.columns:
                df_sent_sorted = df_sent.sort_values('Negative_Pct', ascending=True)
            elif neg_col in df_sent.columns:
                df_sent_sorted = df_sent.sort_values(neg_col, ascending=False)
            else:
                df_sent_sorted = df_sent
            
            df_melt = df_sent_sorted.melt(
                id_vars=[id_col], 
                value_vars=sentiment_cols, 
                var_name='Sentimen', 
                value_name='Jumlah Review'
            )
            df_melt['Sentimen'] = df_melt['Sentimen'].str.lower()

            fig_sent = px.bar(
                df_melt, 
                x="Jumlah Review", 
                y=id_col, 
                color="Sentimen", 
                orientation='h',
                color_discrete_map={
                    'negative': COLORS["danger"], 
                    'neutral': '#4A5568', 
                    'positive': COLORS["success"]
                }
            )
            fig_sent.update_layout(
                barmode='stack', 
                height=max(500, len(df_sent_sorted) * 28),
                plot_bgcolor='rgba(0,0,0,0)', 
                paper_bgcolor='rgba(0,0,0,0)', 
                font=dict(color=COLORS["text_secondary"]),
                xaxis_title="Jumlah Ulasan", 
                yaxis_title="", 
                legend=dict(orientation="h", y=-0.15, x=0.5, xanchor="center")
            )
            st.plotly_chart(fig_sent, use_container_width=True)
            
            # Insight Box
            if 'Negative_Pct' in df_sent.columns and not df_sent.empty:
                top_hated = df_sent.sort_values('Negative_Pct', ascending=False).iloc[0]
                st.markdown(
                    f'<div class="alert-box alert-info">'
                    f'<strong>Insight:</strong> Topik "<strong>{top_hated[id_col]}</strong>" '
                    f'memiliki sentimen negatif tertinggi (<strong>{top_hated["Negative_Pct"]:.1f}%</strong>).'
                    f'</div>', 
                    unsafe_allow_html=True
                )
        else:
            st.markdown(
                '<div class="alert-box alert-warning">Kolom sentimen tidak lengkap.</div>', 
                unsafe_allow_html=True
            )
    else:
        st.markdown(
            '<div class="alert-box alert-warning">File sentiment tidak tersedia.</div>', 
            unsafe_allow_html=True
        )

    st.markdown("---")
    
    # SCATTER PLOT MATRIX
    st.markdown("#### Matriks Prioritas: Volume vs Sentimen Negatif")
    
    with st.expander("Cara Membaca Matriks Kuadran"):
        col_info1, col_info2 = st.columns(2)
        with col_info1:
            st.markdown(
                f'<div style="border-left: 3px solid {COLORS["danger"]}; padding-left: 12px; margin-bottom: 12px;">'
                '<strong>Kanan Atas - KRITIS</strong><br>'
                '<span style="font-size: 13px; color: #718096;">Volume tinggi + sentimen negatif tinggi. Prioritas utama.</span>'
                '</div>',
                unsafe_allow_html=True
            )
            st.markdown(
                '<div style="border-left: 3px solid #FF9F43; padding-left: 12px; margin-bottom: 12px;">'
                '<strong>Kanan Bawah - PERHATIAN</strong><br>'
                '<span style="font-size: 13px; color: #718096;">Volume rendah + sentimen negatif tinggi. Masalah spesifik.</span>'
                '</div>',
                unsafe_allow_html=True
            )
        with col_info2:
            st.markdown(
                f'<div style="border-left: 3px solid {COLORS["success"]}; padding-left: 12px; margin-bottom: 12px;">'
                '<strong>Kiri Atas - POPULER</strong><br>'
                '<span style="font-size: 13px; color: #718096;">Volume tinggi + sentimen positif. Fitur unggulan.</span>'
                '</div>',
                unsafe_allow_html=True
            )
            st.markdown(
                '<div style="border-left: 3px solid #A0AEC0; padding-left: 12px; margin-bottom: 12px;">'
                '<strong>Kiri Bawah - STABIL</strong><br>'
                '<span style="font-size: 13px; color: #718096;">Volume rendah + sentimen baik. Tidak perlu tindakan.</span>'
                '</div>',
                unsafe_allow_html=True
            )

    if not df_sent.empty:
        cols = [c for c in ['negative', 'neutral', 'positive'] if c in df_sent.columns]
        df_sent['Total_Reviews'] = df_sent[cols].sum(axis=1)
        
        if 'negative' in df_sent.columns:
            df_sent['Neg_Pct'] = (df_sent['negative'] / df_sent['Total_Reviews']) * 100
        else:
            df_sent['Neg_Pct'] = 0

        import textwrap
        def wrap_labels(text, width=20): 
            return "<br>".join(textwrap.wrap(str(text), width=width))
        
        id_col = 'Topic_Label' if 'Topic_Label' in df_sent.columns else 'Topic_Name'
        df_sent['Label_Wrapped'] = df_sent[id_col].apply(lambda x: wrap_labels(x))

        avg_vol = df_sent['Total_Reviews'].median()
        avg_neg = df_sent['Neg_Pct'].median()

        df_sent['Text_Display'] = df_sent.apply(
            lambda row: row['Label_Wrapped'] if (row['Total_Reviews'] > avg_vol or row['Neg_Pct'] > avg_neg) else "", 
            axis=1
        )

        fig_scatter = px.scatter(
            df_sent,
            x="Neg_Pct",
            y="Total_Reviews",
            size="Total_Reviews",
            color="Neg_Pct",
            text="Text_Display",
            hover_name=id_col,
            color_continuous_scale="Reds",
            labels={"Neg_Pct": "Persentase Negatif (%)", "Total_Reviews": "Volume"}
        )

        fig_scatter.update_traces(
            textposition='top center',
            textfont=dict(size=11),
            marker=dict(line=dict(width=1, color='DarkSlateGrey'), opacity=0.8)
        )
        
        fig_scatter.add_vline(x=avg_neg, line_width=1, line_dash="dash", line_color="grey")
        fig_scatter.add_hline(y=avg_vol, line_width=1, line_dash="dash", line_color="grey")

        fig_scatter.update_layout(
            height=600,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#FAFAFA'),
            showlegend=False,
            margin=dict(l=40, r=40, t=40, b=40)
        )
        
        st.plotly_chart(fig_scatter, use_container_width=True)


# --- TAB 3: IMPACT ---
with tab3:
    st.markdown("### Analisis Dampak terhadap Rating")
    st.markdown(
        '<p style="color: #718096; margin-bottom: 1.5rem;">'
        'Pengaruh setiap topik terhadap rating aplikasi.'
        '</p>', 
        unsafe_allow_html=True
    )
    
    if not df_impact.empty:
        col_chart, col_info = st.columns([3, 1], gap="large")
        
        with col_chart:
            df_impact_sorted = df_impact.sort_values('Impact_Score', ascending=True).copy()
            df_impact_sorted['Kategori'] = df_impact_sorted['Impact_Score'].apply(
                lambda x: 'Merusak Rating' if x < 0 else 'Meningkatkan Rating'
            )
            
            fig_bar = px.bar(
                df_impact_sorted, 
                x='Impact_Score', 
                y='Topic_Label', 
                color='Kategori', 
                orientation='h',
                color_discrete_map={
                    'Merusak Rating': COLORS["danger"], 
                    'Meningkatkan Rating': COLORS["success"]
                }, 
                text='Impact_Score'
            )
            fig_bar.update_traces(
                texttemplate='%{text:.2f}', 
                textposition='outside', 
                textfont=dict(size=10, color=COLORS["text_secondary"])
            )
            fig_bar.update_layout(
                height=max(500, len(df_impact_sorted) * 30), 
                plot_bgcolor='rgba(0,0,0,0)', 
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color=COLORS["text_secondary"]), 
                xaxis=dict(title="Impact Score", gridcolor='rgba(48,54,61,0.5)'), 
                yaxis=dict(title=""),
                legend=dict(orientation="h", y=-0.12, x=0.5, xanchor="center"), 
                margin=dict(l=20, r=100, t=20, b=80)
            )
            fig_bar.add_vline(x=0, line_dash="dash", line_color=COLORS["card_border"], line_width=2)
            st.plotly_chart(fig_bar, use_container_width=True)
        
        with col_info:
            st.markdown("#### Panduan")
            st.markdown(
                f'<div class="alert-box alert-info">'
                f'<strong>Cara Membaca:</strong><br><br>'
                f'<span style="color: {COLORS["danger"]};">Merah</span> = Menurunkan rating<br>'
                f'<span style="color: {COLORS["success"]};">Hijau</span> = Meningkatkan rating'
                f'</div>', 
                unsafe_allow_html=True
            )
            
            st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)
            st.markdown("#### Top 3 Prioritas")
            
            for idx, (_, row) in enumerate(df_impact_sorted.head(3).iterrows(), 1):
                st.markdown(
                    render_priority_item(idx, row['Topic_Label'], row['Impact_Score']), 
                    unsafe_allow_html=True
                )
    else:
        st.markdown(
            '<div class="alert-box alert-warning">Data Impact tidak tersedia.</div>', 
            unsafe_allow_html=True
        )


# --- TAB 4: SUARA NASABAH ---
with tab4:
    st.markdown("### Suara Nasabah")
    st.markdown(
        '<p style="color: #718096; margin-bottom: 1.5rem;">'
        'Baca ulasan asli pengguna untuk memahami konteks masalah secara mendalam.'
        '</p>', 
        unsafe_allow_html=True
    )

    if not df_reviews.empty:
        # Filter Section
        col_f1, col_f2 = st.columns(2)
        
        with col_f1:
            topic_choice = st.selectbox(
                "Pilih Topik:",
                options=df_reviews['Topic_Name'].unique(),
                index=0
            )
        
        with col_f2:
            sentiment_choice = st.selectbox(
                "Filter Sentimen:",
                options=["Semua", "Negatif", "Positif", "Netral"],
                index=1
            )

        # Filter DataFrame
        df_show = df_reviews[df_reviews['Topic_Name'] == topic_choice]
        
        if sentiment_choice != "Semua":
            df_show = df_show[df_show['Sentimen'].str.contains(sentiment_choice, case=False)]

        st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)
        
        # Result Header
        st.markdown(
            f'<div class="review-header">'
            f'<span class="review-count">Menampilkan <strong>{min(len(df_show), 10)}</strong> dari <strong>{len(df_show)}</strong> ulasan</span>'
            f'</div>',
            unsafe_allow_html=True
        )

        st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)

        # Review Cards
        if not df_show.empty:
            for i, row in df_show.head(10).iterrows():
                sent = str(row['Sentimen']).lower()
                if 'negatif' in sent:
                    card_class = "negative"
                elif 'positif' in sent:
                    card_class = "positive"
                else:
                    card_class = "neutral"
                
                st.markdown(
                    f'<div class="review-card {card_class}">'
                    f'<div class="review-meta">'
                    f'<span class="review-date">{row["Tanggal"]}</span>'
                    f'<span class="sentiment-badge {card_class}">{row["Sentimen"]}</span>'
                    f'</div>'
                    f'<div class="review-text">"{row["Ulasan"]}"</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )
        else:
            st.markdown(
                '<div class="review-empty">'
                'Tidak ada ulasan yang cocok dengan filter ini.'
                '</div>',
                unsafe_allow_html=True
            )
            
    else:
        st.markdown(
            '<div class="alert-box alert-warning">'
            'Data review (dashboard_reviews.csv) belum tersedia.'
            '</div>',
            unsafe_allow_html=True
        )


# 9. FOOTER

st.markdown("<div style='height: 2rem;'></div>", unsafe_allow_html=True)
st.markdown("""
<div class="custom-footer">
    Developed for Text Web Mining Final Project<br>
    Product Intelligence Dashboard v1.0
</div>
""", unsafe_allow_html=True)