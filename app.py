import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import io
import os

# ========== KONFIGURASI ==========
st.set_page_config(
    page_title="Dashboard Perikanan Maluku Utara",
    page_icon="🐟",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# CSS Styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        padding: 20px;
        text-align: center;
        background: linear-gradient(90deg, #3B82F6 0%, #06B6D4 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 30px;
        font-weight: bold;
    }
    @media (max-width: 768px) {
        .main-header { font-size: 1.5rem; padding: 15px; }
        .stButton > button { width: 100%; padding: 15px; font-size: 16px; }
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# ========== PENYIMPANAN CSV ==========
DATA_DIR = "data"
EKOLOGI_FILE = os.path.join(DATA_DIR, "data_ekologi.csv")
SOSEK_FILE = os.path.join(DATA_DIR, "data_sosek.csv")

KOLOM_EKOLOGI = [
    'tanggal', 'lokasi', 'koordinat_lat', 'koordinat_lon',
    'suhu_air', 'salinitas', 'bod', 'cod', 'kecepatan_arus',
    'kedalaman', 'spesies', 'panjang_ikan', 'berat_ikan',
    'jenis_kelamin', 'tkg', 'jumlah_tangkapan', 'biomassa'
]

KOLOM_SOSEK = [
    'id_responden', 'tanggal_survey', 'lokasi', 'umur',
    'jenis_kelamin', 'pendidikan', 'pengalaman_kerja',
    'anggota_kelompok', 'nama_kelompok',
    'biaya_tetap', 'biaya_variabel', 'volume_produksi',
    'harga_jual', 'pendapatan_kotor', 'pendapatan_bersih',
    'akses_tpi', 'akses_cold_storage', 'akses_listrik'
]

def ensure_data_dir():
    """Buat folder data jika belum ada."""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)

def load_data(filepath, kolom):
    """Muat data dari CSV, kembalikan DataFrame kosong jika belum ada."""
    if os.path.exists(filepath):
        try:
            df = pd.read_csv(filepath)
            # Pastikan semua kolom ada
            for col in kolom:
                if col not in df.columns:
                    df[col] = np.nan
            return df[kolom]
        except Exception:
            return pd.DataFrame(columns=kolom)
    return pd.DataFrame(columns=kolom)

def save_data(df, filepath):
    """Simpan DataFrame ke CSV."""
    ensure_data_dir()
    df.to_csv(filepath, index=False)

def append_and_save(df_existing, new_row_dict, filepath, kolom):
    """Tambah baris baru dan simpan ke CSV."""
    new_df = pd.DataFrame([new_row_dict])
    # Pastikan kolom lengkap
    for col in kolom:
        if col not in new_df.columns:
            new_df[col] = np.nan
    combined = pd.concat([df_existing, new_df[kolom]], ignore_index=True)
    save_data(combined, filepath)
    return combined

# ========== LOAD DATA KE SESSION STATE ==========
ensure_data_dir()

if 'data_ekologi' not in st.session_state:
    st.session_state.data_ekologi = load_data(EKOLOGI_FILE, KOLOM_EKOLOGI)
if 'data_sosek' not in st.session_state:
    st.session_state.data_sosek = load_data(SOSEK_FILE, KOLOM_SOSEK)

# ========== HEADER ==========
st.markdown("""
<div class="main-header">
    🐟 DASHBOARD MONITORING PERIKANAN<br>
    <small style="font-size: 0.6em;">MALUKU UTARA</small>
</div>
""", unsafe_allow_html=True)

# ========== SIDEBAR MENU ==========
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/2933/2933245.png", width=100)
    st.title("📊 Menu Navigasi")

    menu = st.radio(
        "Pilih Menu:",
        ["🏠 Home",
         "📝 Entry Data Ekologi",
         "📝 Entry Data Sosial-Ekonomi",
         "📊 Tabulasi Data",
         "📈 Analisis & Visualisasi",
         "📄 Laporan & Kesimpulan"]
    )

    st.markdown("---")
    st.info(f"""
    **Status Survey:**

    📊 Data Ekologi: {len(st.session_state.data_ekologi)}

    👥 Data Sosek: {len(st.session_state.data_sosek)}
    """)

    # Tombol refresh data dari file
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.session_state.data_ekologi = load_data(EKOLOGI_FILE, KOLOM_EKOLOGI)
        st.session_state.data_sosek = load_data(SOSEK_FILE, KOLOM_SOSEK)
        st.success("Data diperbarui!")
        st.rerun()

# ========== MENU HOME ==========
if menu == "🏠 Home":
    col1, col2, col3 = st.columns(3)

    n_eko = len(st.session_state.data_ekologi)
    n_sosek = len(st.session_state.data_sosek)
    TARGET = 100
    progress = min(100, round((n_eko + n_sosek) / (TARGET * 2) * 100))

    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <h2>🌊</h2>
            <h3>Data Ekologi</h3>
            <h1>{n_eko}</h1>
            <p>Total Entri</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="metric-card" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
            <h2>👥</h2>
            <h3>Data Sosial-Ekonomi</h3>
            <h1>{n_sosek}</h1>
            <p>Total Responden</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="metric-card" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);">
            <h2>📊</h2>
            <h3>Progress Survey</h3>
            <h1>{progress}%</h1>
            <p>Target: {TARGET} data/kategori</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("""
    ## 📋 Tentang Dashboard

    Dashboard ini dirancang untuk monitoring komprehensif perikanan di **Maluku Utara**
    yang mencakup aspek ekologi dan sosial-ekonomi.

    ### 🎯 Fitur Utama:
    ✅ **Entry Data Real-time** — Input data langsung dari lapangan via HP/Laptop

    ✅ **Penyimpanan Permanen** — Data tersimpan ke CSV, tidak hilang saat refresh

    ✅ **Analisis Otomatis** — Statistik deskriptif dan visualisasi interaktif

    ✅ **Export Data** — Download dalam format Excel

    ✅ **Mobile-Friendly** — Akses dari smartphone dengan tampilan optimal

    ### 📍 Wilayah Survey:
    - Kab. Halmahera Utara
    - Kab. Halmahera Selatan
    - Kota Ternate
    - Kota Tidore Kepulauan

    ### 📞 Kontak:
    📧 Email: met.pukat@gmail.com
    📱 WhatsApp: 08114313624
    🌐 Website: https://pukatmalut.org
    """)

    with st.expander("📖 Panduan Cepat Penggunaan"):
        st.markdown("""
        **Untuk Surveyor Lapangan:**
        1. Pilih menu **Entry Data** (Ekologi atau Sosial-Ekonomi)
        2. Isi formulir dengan lengkap
        3. Klik tombol **SIMPAN DATA**
        4. Data otomatis tersimpan permanen ke file CSV

        **Untuk Melihat Hasil:**
        1. Buka menu **Tabulasi Data** untuk melihat semua data
        2. Buka menu **Analisis** untuk melihat grafik
        3. Download laporan di menu **Laporan & Kesimpulan**

        **Tips:**
        - Data tersimpan permanen — aman meski halaman di-refresh
        - Klik tombol **Refresh Data** di sidebar jika data belum muncul
        - Download backup Excel secara berkala
        """)

# ========== MENU ENTRY DATA EKOLOGI ==========
elif menu == "📝 Entry Data Ekologi":
    st.header("📝 Form Entry Data Ekologi")

    with st.form("form_ekologi", clear_on_submit=True):
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("📍 Informasi Lokasi")
            tanggal = st.date_input("Tanggal Sampling", value=datetime.now())
            lokasi = st.text_input("Lokasi Sampling", placeholder="Contoh: Teluk Dodinga")
            lat = st.number_input("Koordinat Latitude", format="%.6f", value=0.0)
            lon = st.number_input("Koordinat Longitude", format="%.6f", value=0.0)

            st.subheader("🌡️ Parameter Air")
            suhu = st.number_input("Suhu Air (°C)", 0.0, 50.0, 28.0, 0.1)
            salinitas = st.number_input("Salinitas (ppt)", 0.0, 50.0, 30.0, 0.1)
            bod = st.number_input("BOD (mg/L)", 0.0, 100.0, 5.0, 0.1)
            cod = st.number_input("COD (mg/L)", 0.0, 200.0, 10.0, 0.1)
            arus = st.number_input("Kecepatan Arus (m/s)", 0.0, 5.0, 0.5, 0.01)
            kedalaman = st.number_input("Kedalaman (m)", 0.0, 1000.0, 10.0, 0.5)

        with col2:
            st.subheader("🐟 Data Biologi")
            spesies = st.text_input("Nama Spesies", placeholder="Contoh: Cakalang")
            panjang = st.number_input("Panjang Ikan (cm)", 0.0, 500.0, 25.0, 0.1)
            berat = st.number_input("Berat Ikan (gram)", 0.0, 50000.0, 500.0, 1.0)

            st.subheader("🔬 Reproduksi")
            kelamin = st.selectbox("Jenis Kelamin", ["Jantan", "Betina", "Tidak Diketahui"])
            tkg = st.selectbox("TKG", ["I", "II", "III", "IV", "V"])

            st.subheader("📊 Kelimpahan")
            jumlah = st.number_input("Jumlah Tangkapan (ekor)", 0, 10000, 10, 1)
            biomassa = st.number_input("Biomassa (kg)", 0.0, 10000.0, 5.0, 0.1)

        submitted = st.form_submit_button("💾 SIMPAN DATA", use_container_width=True)

        if submitted:
            if not lokasi.strip():
                st.error("⚠️ Lokasi tidak boleh kosong!")
            else:
                new_row = {
                    'tanggal': str(tanggal), 'lokasi': lokasi,
                    'koordinat_lat': lat, 'koordinat_lon': lon,
                    'suhu_air': suhu, 'salinitas': salinitas,
                    'bod': bod, 'cod': cod, 'kecepatan_arus': arus,
                    'kedalaman': kedalaman, 'spesies': spesies,
                    'panjang_ikan': panjang, 'berat_ikan': berat,
                    'jenis_kelamin': kelamin, 'tkg': tkg,
                    'jumlah_tangkapan': jumlah, 'biomassa': biomassa
                }
                st.session_state.data_ekologi = append_and_save(
                    st.session_state.data_ekologi, new_row,
                    EKOLOGI_FILE, KOLOM_EKOLOGI
                )
                st.success("✅ Data ekologi berhasil disimpan!")
                st.balloons()

# ========== MENU ENTRY DATA SOSIAL-EKONOMI ==========
elif menu == "📝 Entry Data Sosial-Ekonomi":
    st.header("📝 Form Entry Data Sosial-Ekonomi")

    with st.form("form_sosek", clear_on_submit=True):
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("👤 Identitas Responden")
            id_resp = st.text_input("ID Responden", placeholder="Contoh: NLY001")
            tanggal_survey = st.date_input("Tanggal Survey", value=datetime.now())
            lokasi_sosek = st.text_input("Lokasi", placeholder="Desa/Kelurahan")

            st.subheader("📊 Demografi")
            umur = st.number_input("Umur (tahun)", 15, 100, 35, 1)
            jk = st.selectbox("Jenis Kelamin", ["Laki-laki", "Perempuan"])
            pendidikan = st.selectbox("Pendidikan",
                ["Tidak Sekolah", "SD", "SMP", "SMA", "Diploma", "S1", "S2/S3"])
            pengalaman = st.number_input("Pengalaman (tahun)", 0, 50, 10, 1)

            st.subheader("🏛️ Kelembagaan")
            anggota_kelompok = st.selectbox("Anggota Kelompok?", ["Ya", "Tidak"])
            nama_kelompok = st.text_input("Nama Kelompok")

        with col2:
            st.subheader("💰 Ekonomi")
            biaya_tetap = st.number_input("Biaya Tetap/bulan (Rp)",
                0, 100000000, 500000, 50000)
            biaya_variabel = st.number_input("Biaya Variabel/bulan (Rp)",
                0, 100000000, 1000000, 50000)
            volume = st.number_input("Produksi (kg/bulan)",
                0.0, 50000.0, 100.0, 10.0)
            harga_jual = st.number_input("Harga Jual (Rp/kg)",
                0, 1000000, 50000, 1000)
            pendapatan_kotor = st.number_input("Pendapatan Kotor (Rp)",
                0, 500000000, 5000000, 100000)
            pendapatan_bersih = st.number_input("Pendapatan Bersih (Rp)",
                0, 500000000, 3000000, 100000)

            st.subheader("🏗️ Infrastruktur")
            akses_tpi = st.selectbox("Akses TPI", ["Ya", "Tidak"])
            akses_cold = st.selectbox("Akses Cold Storage", ["Ya", "Tidak"])
            akses_listrik = st.selectbox("Akses Listrik", ["Ya", "Tidak"])

        submitted_sosek = st.form_submit_button("💾 SIMPAN DATA", use_container_width=True)

        if submitted_sosek:
            if not id_resp.strip():
                st.error("⚠️ ID Responden tidak boleh kosong!")
            else:
                new_row = {
                    'id_responden': id_resp, 'tanggal_survey': str(tanggal_survey),
                    'lokasi': lokasi_sosek, 'umur': umur, 'jenis_kelamin': jk,
                    'pendidikan': pendidikan, 'pengalaman_kerja': pengalaman,
                    'anggota_kelompok': anggota_kelompok, 'nama_kelompok': nama_kelompok,
                    'biaya_tetap': biaya_tetap, 'biaya_variabel': biaya_variabel,
                    'volume_produksi': volume, 'harga_jual': harga_jual,
                    'pendapatan_kotor': pendapatan_kotor,
                    'pendapatan_bersih': pendapatan_bersih,
                    'akses_tpi': akses_tpi, 'akses_cold_storage': akses_cold,
                    'akses_listrik': akses_listrik
                }
                st.session_state.data_sosek = append_and_save(
                    st.session_state.data_sosek, new_row,
                    SOSEK_FILE, KOLOM_SOSEK
                )
                st.success("✅ Data sosial-ekonomi berhasil disimpan!")
                st.balloons()

# ========== MENU TABULASI ==========
elif menu == "📊 Tabulasi Data":
    st.header("📊 Tabulasi Data Survey")

    # Selalu load ulang dari file agar data terbaru tampil
    df_eko_fresh = load_data(EKOLOGI_FILE, KOLOM_EKOLOGI)
    df_sosek_fresh = load_data(SOSEK_FILE, KOLOM_SOSEK)

    tab1, tab2 = st.tabs(["🌊 Data Ekologi", "👥 Data Sosial-Ekonomi"])

    with tab1:
        if len(df_eko_fresh) > 0:
            st.subheader(f"Total Data: {len(df_eko_fresh)} entri")
            st.dataframe(df_eko_fresh, use_container_width=True)

            st.subheader("📈 Statistik Deskriptif")
            numeric_cols = df_eko_fresh.select_dtypes(include=[np.number]).columns
            st.dataframe(df_eko_fresh[numeric_cols].describe(), use_container_width=True)

            buffer = io.BytesIO()
            with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                df_eko_fresh.to_excel(writer, index=False, sheet_name="Data Ekologi")
            st.download_button(
                "📥 Download Excel",
                buffer.getvalue(),
                f"data_ekologi_{datetime.now().strftime('%Y%m%d')}.xlsx",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
        else:
            st.info("📭 Belum ada data ekologi. Silakan input data terlebih dahulu.")

    with tab2:
        if len(df_sosek_fresh) > 0:
            st.subheader(f"Total Data: {len(df_sosek_fresh)} responden")
            st.dataframe(df_sosek_fresh, use_container_width=True)

            st.subheader("📈 Statistik Deskriptif")
            numeric_cols = df_sosek_fresh.select_dtypes(include=[np.number]).columns
            st.dataframe(df_sosek_fresh[numeric_cols].describe(), use_container_width=True)

            buffer2 = io.BytesIO()
            with pd.ExcelWriter(buffer2, engine='openpyxl') as writer:
                df_sosek_fresh.to_excel(writer, index=False, sheet_name="Data Sosek")
            st.download_button(
                "📥 Download Excel",
                buffer2.getvalue(),
                f"data_sosek_{datetime.now().strftime('%Y%m%d')}.xlsx",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
        else:
            st.info("📭 Belum ada data sosial-ekonomi. Silakan input data terlebih dahulu.")

# ========== MENU ANALISIS ==========
elif menu == "📈 Analisis & Visualisasi":
    st.header("📈 Analisis Data & Visualisasi")

    analisis_type = st.selectbox("Pilih Jenis Analisis:",
        ["Analisis Ekologi", "Analisis Sosial-Ekonomi", "Analisis Terintegrasi"])

    if analisis_type == "Analisis Ekologi":
        df = load_data(EKOLOGI_FILE, KOLOM_EKOLOGI)
        if len(df) > 0:
            tab1, tab2, tab3 = st.tabs(["📊 Bar Chart", "🥧 Pie Chart", "📈 Line Chart"])

            with tab1:
                st.subheader("📊 Rata-rata Parameter Kualitas Air")
                params = ['suhu_air', 'salinitas', 'bod', 'cod']
                avg_data = df[params].mean()
                fig = go.Figure(data=[go.Bar(
                    x=[p.replace('_', ' ').title() for p in avg_data.index],
                    y=avg_data.values,
                    marker_color=['#3B82F6', '#10B981', '#F59E0B', '#EF4444'],
                    text=[f'{v:.2f}' for v in avg_data.values],
                    textposition='outside'
                )])
                fig.update_layout(title="Rata-rata Parameter Kualitas Air",
                    xaxis_title="Parameter", yaxis_title="Nilai", height=500)
                st.plotly_chart(fig, use_container_width=True)
                st.info(f"""
                - Suhu: {avg_data['suhu_air']:.2f}°C {'✅ Optimal' if 28 <= avg_data['suhu_air'] <= 32 else '⚠️ Perlu perhatian'}
                - Salinitas: {avg_data['salinitas']:.2f} ppt {'✅ Normal' if 30 <= avg_data['salinitas'] <= 35 else '⚠️ Perlu perhatian'}
                - BOD: {avg_data['bod']:.2f} mg/L {'✅ Baik' if avg_data['bod'] < 10 else '⚠️ Tercemar'}
                - COD: {avg_data['cod']:.2f} mg/L {'✅ Baik' if avg_data['cod'] < 20 else '⚠️ Tercemar'}
                """)

            with tab2:
                st.subheader("🥧 Distribusi Spesies Ikan")
                if df['spesies'].notna().any() and df['spesies'].str.strip().ne('').any():
                    spesies_count = df['spesies'].value_counts()
                    fig2 = go.Figure(data=[go.Pie(
                        labels=spesies_count.index,
                        values=spesies_count.values,
                        hole=0.3,
                        marker_colors=px.colors.qualitative.Set3
                    )])
                    fig2.update_layout(title="Distribusi Spesies", height=500)
                    st.plotly_chart(fig2, use_container_width=True)
                    st.success(f"""
                    - Spesies dominan: **{spesies_count.index[0]}** ({spesies_count.values[0]/spesies_count.sum()*100:.1f}%)
                    - Total spesies: **{len(spesies_count)}** spesies
                    - Keanekaragaman: **{'Tinggi' if len(spesies_count) > 5 else 'Sedang' if len(spesies_count) > 2 else 'Rendah'}**
                    """)
                else:
                    st.warning("Data spesies belum tersedia")

            with tab3:
                st.subheader("📈 Tren Suhu Air")
                df_sorted = df.sort_values('tanggal')
                fig3 = go.Figure()
                fig3.add_trace(go.Scatter(
                    x=list(range(len(df_sorted))),
                    y=df_sorted['suhu_air'].values,
                    mode='lines+markers',
                    name='Suhu Air',
                    line=dict(color='#EF4444', width=3),
                    marker=dict(size=8)
                ))
                fig3.add_hline(
                    y=df_sorted['suhu_air'].mean(),
                    line_dash="dash", line_color="blue",
                    annotation_text=f"Rata-rata: {df_sorted['suhu_air'].mean():.2f}°C"
                )
                fig3.update_layout(title="Tren Suhu Air",
                    xaxis_title="Pengamatan ke-", yaxis_title="Suhu (°C)", height=500)
                st.plotly_chart(fig3, use_container_width=True)
                st.info(f"""
                - Suhu min: {df_sorted['suhu_air'].min():.2f}°C
                - Suhu maks: {df_sorted['suhu_air'].max():.2f}°C
                - Rata-rata: {df_sorted['suhu_air'].mean():.2f}°C
                - Std. deviasi: {df_sorted['suhu_air'].std():.2f}°C
                """)
        else:
            st.warning("⚠️ Belum ada data ekologi untuk dianalisis")

    elif analisis_type == "Analisis Sosial-Ekonomi":
        df = load_data(SOSEK_FILE, KOLOM_SOSEK)
        if len(df) > 0:
            tab1, tab2, tab3 = st.tabs(["📊 Bar Chart", "🥧 Pie Chart", "📈 Line Chart"])

            with tab1:
                st.subheader("📊 Distribusi Tingkat Pendidikan")
                edu_count = df['pendidikan'].value_counts()
                fig = go.Figure(data=[go.Bar(
                    x=edu_count.index, y=edu_count.values,
                    marker_color='#10B981',
                    text=edu_count.values, textposition='outside'
                )])
                fig.update_layout(title="Distribusi Pendidikan Responden",
                    xaxis_title="Tingkat Pendidikan", yaxis_title="Jumlah", height=500)
                st.plotly_chart(fig, use_container_width=True)
                st.success(f"""
                - Pendidikan dominan: **{edu_count.index[0]}** ({edu_count.values[0]} orang)
                - Total responden: **{len(df)}** orang
                """)

            with tab2:
                st.subheader("🥧 Keanggotaan Kelompok Nelayan")
                kelompok = df['anggota_kelompok'].value_counts()
                fig2 = go.Figure(data=[go.Pie(
                    labels=kelompok.index,
                    values=kelompok.values,
                    marker_colors=['#10B981', '#EF4444']
                )])
                fig2.update_layout(title="Partisipasi dalam Kelompok", height=500)
                st.plotly_chart(fig2, use_container_width=True)
                partisipasi = kelompok.get('Ya', 0) / len(df) * 100
                st.info(f"""
                - Tingkat partisipasi: **{partisipasi:.1f}%**
                - Status: **{'✅ Baik' if partisipasi > 60 else '⚠️ Perlu ditingkatkan'}**
                """)

            with tab3:
                st.subheader("📈 Distribusi Pendapatan")
                df_sorted = df.sort_values('pendapatan_bersih')
                fig3 = go.Figure()
                fig3.add_trace(go.Scatter(
                    x=list(range(len(df_sorted))),
                    y=df_sorted['pendapatan_bersih'].values,
                    mode='lines+markers',
                    name='Pendapatan',
                    fill='tozeroy',
                    line=dict(color='#10B981', width=2)
                ))
                fig3.add_hline(
                    y=df_sorted['pendapatan_bersih'].mean(),
                    line_dash="dash",
                    annotation_text=f"Rata-rata: Rp {df_sorted['pendapatan_bersih'].mean():,.0f}"
                )
                fig3.update_layout(title="Distribusi Pendapatan Responden",
                    xaxis_title="Responden (urut)", yaxis_title="Pendapatan (Rp)", height=500)
                st.plotly_chart(fig3, use_container_width=True)
                st.info(f"""
                - Pendapatan minimum: Rp {df_sorted['pendapatan_bersih'].min():,.0f}
                - Pendapatan maksimum: Rp {df_sorted['pendapatan_bersih'].max():,.0f}
                - Pendapatan rata-rata: Rp {df_sorted['pendapatan_bersih'].mean():,.0f}
                - Pendapatan median: Rp {df_sorted['pendapatan_bersih'].median():,.0f}
                """)
        else:
            st.warning("⚠️ Belum ada data sosial-ekonomi untuk dianalisis")

    else:
        st.subheader("🔄 Analisis Terintegrasi")
        col1, col2 = st.columns(2)
        df_eko = load_data(EKOLOGI_FILE, KOLOM_EKOLOGI)
        df_sosek = load_data(SOSEK_FILE, KOLOM_SOSEK)

        with col1:
            if len(df_eko) > 0:
                st.success(f"""
                **🌊 Ringkasan Ekologi**
                - Total sampling: {len(df_eko)}
                - Biomassa total: {df_eko['biomassa'].sum():.2f} kg
                """)
            else:
                st.info("Data ekologi belum tersedia")

        with col2:
            if len(df_sosek) > 0:
                st.info(f"""
                **👥 Ringkasan Sosial-Ekonomi**
                - Total responden: {len(df_sosek)}
                - Pendapatan rata-rata: Rp {df_sosek['pendapatan_bersih'].mean():,.0f}
                """)
            else:
                st.info("Data sosial-ekonomi belum tersedia")

# ========== MENU LAPORAN ==========
else:
    st.header("📄 Laporan Survey & Kesimpulan")

    df_eko = load_data(EKOLOGI_FILE, KOLOM_EKOLOGI)
    df_sosek = load_data(SOSEK_FILE, KOLOM_SOSEK)

    st.markdown(f"""
    ## 📋 LAPORAN MONITORING PERIKANAN MALUKU UTARA

    **Periode:** {datetime.now().strftime('%B %Y')}

    **Tanggal Generate:** {datetime.now().strftime('%d %B %Y, %H:%M WIT')}

    ---
    """)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 🌊 ASPEK EKOLOGI")
        if len(df_eko) > 0:
            st.success(f"""
            **A. Kualitas Perairan**
            - Suhu: {df_eko['suhu_air'].mean():.2f}°C
            - Salinitas: {df_eko['salinitas'].mean():.2f} ppt
            - BOD: {df_eko['bod'].mean():.2f} mg/L
            - Status: {'✅ Baik' if df_eko['bod'].mean() < 10 else '⚠️ Perlu perhatian'}

            **B. Sumber Daya Ikan**
            - Total biomassa: {df_eko['biomassa'].sum():.2f} kg
            - Jumlah spesies: {df_eko['spesies'].nunique()}
            """)
        else:
            st.info("Data ekologi belum tersedia")

    with col2:
        st.markdown("### 👥 ASPEK SOSIAL-EKONOMI")
        if len(df_sosek) > 0:
            total_biaya = df_sosek['biaya_tetap'].mean() + df_sosek['biaya_variabel'].mean()
            rc_ratio = df_sosek['pendapatan_kotor'].mean() / total_biaya if total_biaya > 0 else 0
            st.success(f"""
            **A. Profil Responden**
            - Total: {len(df_sosek)} orang
            - Umur rata-rata: {df_sosek['umur'].mean():.1f} tahun

            **B. Kinerja Ekonomi**
            - Pendapatan: Rp {df_sosek['pendapatan_bersih'].mean():,.0f}
            - R/C Ratio: {rc_ratio:.2f}
            - Status: {'✅ Layak' if rc_ratio > 1 else '⚠️ Tidak layak' if rc_ratio > 0 else 'N/A'}
            """)
        else:
            st.info("Data sosial-ekonomi belum tersedia")

    st.markdown("---")
    st.markdown("### 🎯 KESIMPULAN")

    with st.expander("📊 Kesimpulan Ekologi", expanded=True):
        st.markdown("""
        1. **Kualitas Perairan:** Kondisi perairan secara umum masih baik untuk mendukung kehidupan ikan
        2. **Sumber Daya:** Diperlukan monitoring berkelanjutan untuk menjaga keberlanjutan stok
        3. **Rekomendasi:** Penetapan zona konservasi dan pengaturan alat tangkap
        """)

    with st.expander("💰 Kesimpulan Sosial-Ekonomi", expanded=True):
        st.markdown("""
        1. **Kelayakan Usaha:** Usaha perikanan menunjukkan kelayakan ekonomi yang baik
        2. **Kelembagaan:** Perlu penguatan partisipasi dalam kelompok nelayan
        3. **Rekomendasi:** Pengembangan infrastruktur dan akses permodalan
        """)

    st.markdown("---")
    st.markdown("### 📥 DOWNLOAD LAPORAN")

    col1, col2 = st.columns(2)

    with col1:
        if len(df_eko) > 0 or len(df_sosek) > 0:
            buffer_all = io.BytesIO()
            with pd.ExcelWriter(buffer_all, engine='openpyxl') as writer:
                if len(df_eko) > 0:
                    df_eko.to_excel(writer, index=False, sheet_name="Data Ekologi")
                if len(df_sosek) > 0:
                    df_sosek.to_excel(writer, index=False, sheet_name="Data Sosek")
            st.download_button(
                "📊 Download Data Lengkap (Excel)",
                buffer_all.getvalue(),
                f"laporan_perikanan_{datetime.now().strftime('%Y%m%d')}.xlsx",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
        else:
            st.info("Belum ada data untuk didownload")

    with col2:
        if st.button("📄 Cetak Laporan", use_container_width=True):
            st.info("Gunakan Print (Ctrl+P) untuk mencetak laporan ini")

# ========== FOOTER ==========
st.markdown("---")
st.markdown("""
<div style='text-align: center; padding: 20px; background-color: #F3F4F6; border-radius: 10px;'>
    <p style='margin: 0; color: #64748B;'>
        <strong>🐟 Dashboard Monitoring Perikanan Maluku Utara 🌊</strong><br>
        <small>© 2026 PUKAT Maluku Utara | Powered by Streamlit</small>
    </p>
</div>
""", unsafe_allow_html=True)
