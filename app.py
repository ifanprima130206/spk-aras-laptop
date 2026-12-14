"""Sistem Pendukung Keputusan Pemilihan Laptop Mahasiswa Informatika
menggunakan metode Additive Ratio Assessment (ARAS).

Kelompok 4 - Sistem Pendukung Keputusan.
Data awal pada program ini adalah snapshot resmi 13 Desember 2026 dari
LIST LAPTOP & SPESIFIKASI.txt (pool kandidat video DKID 7-<10 jt,
https://youtu.be/EsQm09-UwW0) dan sama dengan hitungan manual di
Hasil-Hitungan-Manual-ARAS.txt.
"""

import copy
import json
from pathlib import Path

import pandas as pd
import streamlit as st

from aras import hitung_aras

st.set_page_config(page_title="SPK ARAS - Pemilihan Laptop", layout="wide")

KRITERIA_DEFAULT = [
    {"Kode": "C1", "Kriteria": "Harga", "Sifat": "Cost", "Bobot (%)": 25.0},
    {"Kode": "C2", "Kriteria": "Core", "Sifat": "Benefit", "Bobot (%)": 10.0},
    {"Kode": "C3", "Kriteria": "Thread", "Sifat": "Benefit", "Bobot (%)": 10.0},
    {"Kode": "C4", "Kriteria": "RAM", "Sifat": "Benefit", "Bobot (%)": 20.0},
    {"Kode": "C5", "Kriteria": "Storage", "Sifat": "Benefit", "Bobot (%)": 15.0},
    {"Kode": "C6", "Kriteria": "Baterai", "Sifat": "Benefit", "Bobot (%)": 20.0},
]

ALTERNATIF_DEFAULT = [
    "ASUS ExpertBook P1 P1403CVA-S63822WS",
    "Acer Aspire Go 14 AG14-72P-571C",
    "Axioo Hype 5 AMD X6 (16/256)",
    "Polytron Luxia R5 PL14H1R5B G82H",
    "Advan Workplus Heritage (8/512)",
    "HP 14-ep0321TU (varian 8 GB)",
]

# Urutan kolom mengikuti KRITERIA_DEFAULT:
# Harga (Rp), Core (core), Thread (thread), RAM (GB), Storage (GB), Baterai (Wh)
MATRIKS_DEFAULT = [
    [9_000_000, 6, 8, 8, 256, 42.0],    # ASUS ExpertBook P1 P1403CVA-S63822WS (Core 3 100U)
    [9_900_000, 10, 12, 8, 512, 53.0],  # Acer Aspire Go 14 AG14-72P-571C (Core 5 120U)
    [9_250_000, 6, 12, 16, 256, 58.0],  # Axioo Hype 5 AMD X6 (16/256) (Ryzen 5 6600H)
    [7_199_000, 6, 12, 8, 256, 52.2],   # Polytron Luxia R5 PL14H1R5B G82H (Ryzen 5 7430U)
    [7_674_100, 6, 12, 8, 512, 60.0],   # Advan Workplus Heritage (8/512) (Ryzen 5 7535HS)
    [8_400_000, 6, 8, 8, 512, 41.0],    # HP 14-ep0321TU (varian 8 GB) (Core i3-1315U)
]

DATA_FILE = Path(__file__).with_name("data_spk.json")


def _muat_data_tersimpan():
    """Muat kriteria + alternatif + matriks dari data_spk.json bila valid."""
    try:
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        alts = data["alternatif"]
        mat = data["matriks"]
        krit = data["kriteria"]
        if not alts or not krit or len(mat) != len(alts):
            return None
        if any(len(baris) != len(krit) for baris in mat):
            return None
        return krit, alts, mat
    except Exception:
        return None


def simpan_data():
    """Simpan keadaan saat ini ke data_spk.json agar tambahan/edit permanen."""
    payload = {
        "kriteria": st.session_state["kriteria"],
        "alternatif": st.session_state["alternatif"],
        "matriks": st.session_state["matriks"],
    }
    try:
        DATA_FILE.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception as exc:
        st.warning(f"Data tidak dapat disimpan ke {DATA_FILE.name}: {exc}")


def init_state():
    tersimpan = _muat_data_tersimpan()
    if tersimpan is not None:
        krit, alts, mat = tersimpan
        st.session_state["kriteria"] = copy.deepcopy(krit)
        st.session_state["alternatif"] = list(alts)
        st.session_state["matriks"] = copy.deepcopy(mat)
        return
    if "kriteria" not in st.session_state:
        st.session_state["kriteria"] = copy.deepcopy(KRITERIA_DEFAULT)
    if "alternatif" not in st.session_state:
        st.session_state["alternatif"] = list(ALTERNATIF_DEFAULT)
    if "matriks" not in st.session_state:
        st.session_state["matriks"] = copy.deepcopy(MATRIKS_DEFAULT)


def sinkronkan_ukuran_matriks():
    """Sesuaikan ukuran matriks dengan jumlah alternatif dan kriteria."""
    alts = st.session_state["alternatif"]
    krit = st.session_state["kriteria"]
    mat = st.session_state["matriks"]
    n_kol = len(krit)
    for baris in mat:
        while len(baris) < n_kol:
            baris.append(1.0)
        del baris[n_kol:]
    baris_default = [1.0] * n_kol
    while len(mat) < len(alts):
        mat.append(list(baris_default))
    del mat[len(alts):]
    st.session_state["matriks"] = mat


def hitung():
    krit = st.session_state["kriteria"]
    kinds = [str(k["Sifat"]) for k in krit]
    weights = [float(k["Bobot (%)"]) / 100.0 for k in krit]
    mat = [[float(x) for x in baris] for baris in st.session_state["matriks"]]
    return hitung_aras(mat, kinds, weights)


def unit_hint(nama):
    n = str(nama).lower()
    if "harga" in n:
        return "Rp"
    if "core" in n:
        return "core"
    if "thread" in n:
        return "thread"
    if "ram" in n:
        return "GB"
    if "storage" in n:
        return "GB"
    if "baterai" in n:
        return "Wh"
    return "-"


def reset_semua_default():
    st.session_state["kriteria"] = copy.deepcopy(KRITERIA_DEFAULT)
    st.session_state["alternatif"] = list(ALTERNATIF_DEFAULT)
    st.session_state["matriks"] = copy.deepcopy(MATRIKS_DEFAULT)
    simpan_data()


init_state()

st.sidebar.title("SPK ARAS - Laptop")
st.sidebar.caption(
    "SPK pemilihan laptop mahasiswa Informatika untuk kebutuhan coding "
    "dasar-menengah, budget maksimal Rp10 juta (pool DKID 7-<10 jt)."
)
halaman = st.sidebar.radio(
    "Menu",
    ["Dashboard & Hasil", "Data Laptop & Kriteria", "Perhitungan ARAS"],
)
st.sidebar.caption(
    "Data 13 Des 2026 tersimpan otomatis di data_spk.json. "
    "Harga marketplace bisa berubah sewaktu-waktu."
)

kriteria = st.session_state["kriteria"]
alternatif = st.session_state["alternatif"]
total_bobot = sum(float(k["Bobot (%)"]) for k in kriteria if str(k.get("Bobot (%)", "")).strip() != "")

# ---------------- 1. Dashboard & Hasil ----------------
if halaman == "Dashboard & Hasil":
    st.title("Dashboard & Hasil")
    st.write(
        "Sistem pendukung keputusan pemilihan laptop mahasiswa Informatika untuk kebutuhan coding dasar-menengah "
        "(budget maksimal Rp10 juta), membandingkan **6 kandidat laptop** pada **6 kriteria teknis objektif** "
        "(Harga, Core, Thread, RAM, Storage, Baterai) dengan metode **ARAS**."
    )

    c1, c2, c3 = st.columns(3)
    c1.metric("Jumlah Alternatif", f"{len(alternatif)} Laptop")
    c2.metric("Jumlah Kriteria", f"{len(kriteria)} Kriteria")
    c3.metric("Total Bobot", f"{total_bobot:.0f}%")

    if abs(total_bobot - 100.0) > 0.01:
        st.error(f"Total bobot saat ini {total_bobot:.1f}%. Harus 100% di menu Data Laptop & Kriteria.")

    sinkronkan_ukuran_matriks()
    try:
        hasil = hitung()
    except Exception as exc:
        st.error(f"Perhitungan belum dapat dilakukan: {exc}")
        st.stop()

    baris = [
        {
            "Peringkat": r["peringkat"],
            "Alternatif": alternatif[r["indeks"]],
            "Si": r["Si"],
            "Ki": r["Ki"],
        }
        for r in hasil["ranking"]
    ]
    df_rank = pd.DataFrame(baris)
    juara = df_rank.iloc[0]

    st.success(f"Peringkat 1: {juara['Alternatif']} (Ki = {juara['Ki']:.4f})")
    idx_juara = hasil["ranking"][0]["indeks"]
    nama_kolom = [str(k["Kriteria"]) for k in kriteria]
    unggul = [
        nama_kolom[j]
        for j in range(len(nama_kolom))
        if float(st.session_state["matriks"][idx_juara][j]) == float(hasil["A0"][j])
    ]
    if unggul:
        st.info(
            f"Kenapa {juara['Alternatif']} peringkat 1? Laptop ini paling unggul pada: "
            f"{', '.join(unggul)}. Pada kriteria lain nilainya kompetitif dan seimbang, sehingga total skornya tertinggi."
        )

    st.subheader("Hasil Perangkingan & Grafik Utility Degree (Ki)")
    col_tbl, col_chart = st.columns([1.25, 1.0])
    with col_tbl:
        st.dataframe(df_rank.round(4), width="stretch", hide_index=True)
    with col_chart:
        st.bar_chart(df_rank.set_index("Alternatif")["Ki"], height=260)

    with st.expander("Panduan demo singkat (3 menu)"):
        st.write(
            "1. **Dashboard & Hasil** - tunjukkan ringkasan 6 laptop, 6 kriteria, bobot 100%, pemenang utama, dan grafik Ki.\n"
            "2. **Data Laptop & Kriteria** - edit nilai/harga langsung di tabel atau buka form Tambah Laptop Baru, lalu tunjukkan tab Kriteria & Bobot.\n"
            "3. **Perhitungan ARAS** - tunjukkan tahapan Matriks X, nilai terbaik A0, Normalisasi, Matriks Terbobot, dan Si/Ki.\n"
            "4. Tutup dengan klik **Reset ke Data Resmi Snapshot 13 Des 2026** di menu Data Laptop & Kriteria bila data diubah saat demo."
        )

# ---------------- 2. Data Laptop & Kriteria ----------------
elif halaman == "Data Laptop & Kriteria":
    st.title("Data Laptop & Kriteria")
    sinkronkan_ukuran_matriks()

    tab_data, tab_kriteria = st.tabs(["Data Laptop & Penilaian", "Kriteria & Bobot"])

    with tab_data:
        satuan_ringkas = ", ".join(
            f"{k['Kriteria']} ({k['Sifat']}: {unit_hint(k['Kriteria'])})"
            for k in st.session_state["kriteria"]
        )
        st.write("Seluruh kolom pada tabel di bawah langsung masuk ke perhitungan ARAS. Edit angka (termasuk harga) secara langsung; perubahan tersimpan otomatis.")
        st.caption(f"Satuan: {satuan_ringkas}")

        nama_kolom = [str(k["Kriteria"]) for k in st.session_state["kriteria"]]
        df_mat = pd.DataFrame(
            st.session_state["matriks"],
            index=st.session_state["alternatif"],
            columns=nama_kolom,
        )
        edited = st.data_editor(df_mat, width="stretch", key="editor_penilaian")
        st.session_state["matriks"] = edited.astype(float).values.tolist()
        simpan_data()

        if len(st.session_state["alternatif"]) != len(set(st.session_state["alternatif"])):
            st.warning("Ada nama alternatif yang sama. Buat nama tiap alternatif unik.")

        with st.expander("Tambah Laptop Baru (klik untuk membuka form)"):
            st.caption(
                "Contoh pengisian saat demo: Nama: Lenovo IdeaPad Slim 3, Harga: 8500000, "
                "Core: 6, Thread: 12, RAM: 16, Storage: 512, Baterai: 50."
            )
            with st.form("form_tambah_laptop"):
                nama_baru = st.text_input("Nama laptop (model persis, cth. Lenovo IdeaPad Slim 3 14ABR8)")
                krit_list = st.session_state["kriteria"]
                nilai_baru = [0.0] * len(krit_list)
                for mulai in range(0, len(krit_list), 2):
                    kolom_pasangan = st.columns(2)
                    for j in range(2):
                        i = mulai + j
                        if i >= len(krit_list):
                            break
                        k = krit_list[i]
                        satuan = unit_hint(k["Kriteria"])
                        label = f"{k['Kriteria']} ({k['Sifat']}) [{satuan}]"
                        kwargs = {"min_value": 0.0, "key": f"tambah_nilai_{i}"}
                        if satuan == "Rp":
                            kwargs = {"min_value": 0, "step": 50000, "format": "%d", "key": f"tambah_nilai_{i}"}
                        elif satuan in ("core", "thread", "GB"):
                            kwargs = {"min_value": 0, "step": 1, "format": "%d", "key": f"tambah_nilai_{i}"}
                        else:
                            kwargs.update(step=1.0, format="%.1f")
                        with kolom_pasangan[j]:
                            nilai_baru[i] = st.number_input(label, **kwargs)
                submitted = st.form_submit_button("Tambah Laptop")

        if submitted:
            nama_baru = nama_baru.strip()
            sudah_ada = {str(x).strip().lower() for x in st.session_state["alternatif"]}
            if not nama_baru:
                st.error("Nama laptop wajib diisi.")
            elif nama_baru.lower() in sudah_ada:
                st.error("Nama laptop tersebut sudah ada. Gunakan nama model yang unik.")
            elif any(float(v) <= 0 for v in nilai_baru):
                st.error("Semua nilai kriteria harus lebih dari 0 agar laptop dapat dihitung ARAS.")
            else:
                st.session_state["alternatif"].append(nama_baru)
                st.session_state["matriks"].append([float(v) for v in nilai_baru])
                simpan_data()
                try:
                    hasil_baru = hitung()
                    idx_baru = len(st.session_state["alternatif"]) - 1
                    peringkat_baru = next(r["peringkat"] for r in hasil_baru["ranking"] if r["indeks"] == idx_baru)
                    st.success(
                        f"Laptop '{nama_baru}' ditambahkan dan tersimpan. Ki = {hasil_baru['Ki'][idx_baru]:.4f} "
                        f"(peringkat {peringkat_baru} dari {len(st.session_state['alternatif'])} alternatif). "
                        "Lihat menu Dashboard & Hasil untuk urutan lengkap."
                    )
                except Exception as exc:
                    st.success(f"Laptop '{nama_baru}' ditambahkan dan tersimpan. (Pratinjau Ki belum dapat dihitung: {exc})")

        st.subheader("Hapus Laptop atau Reset Data")
        col_hapus, col_reset = st.columns([1.4, 1.0])
        with col_hapus:
            if len(st.session_state["alternatif"]) <= 2:
                st.warning("Minimal harus ada 2 alternatif untuk perangkingan; penghapusan dinonaktifkan.")
            else:
                dipilih = st.selectbox(
                    "Pilih laptop yang akan dihapus",
                    options=st.session_state["alternatif"],
                    key="pilih_hapus_laptop",
                )
                if st.button(f"Hapus '{dipilih}'"):
                    idx = st.session_state["alternatif"].index(dipilih)
                    del st.session_state["alternatif"][idx]
                    del st.session_state["matriks"][idx]
                    simpan_data()
                    st.success(f"Laptop '{dipilih}' dihapus dan tersimpan.")
                    st.rerun()
        with col_reset:
            st.write("Kembalikan seluruh data ke snapshot laporan:")
            if st.button("Reset ke Data Resmi Snapshot 13 Des 2026"):
                reset_semua_default()
                st.rerun()

    with tab_kriteria:
        st.write(
            "Ubah kriteria, sifat (Benefit/Cost), dan bobot pada tabel. "
            "Total bobot wajib 100%. Harga bersifat Cost, sedangkan Core, Thread, RAM, Storage, dan Baterai bersifat Benefit."
        )
        edited_krit = st.data_editor(
            pd.DataFrame(st.session_state["kriteria"]),
            num_rows="dynamic",
            width="stretch",
            hide_index=True,
            key="editor_kriteria",
            column_config={
                "Sifat": st.column_config.SelectboxColumn(
                    "Sifat", options=["Benefit", "Cost"], required=True
                ),
                "Bobot (%)": st.column_config.NumberColumn(
                    "Bobot (%)", min_value=0.0, max_value=100.0, format="%.1f"
                ),
            },
        )
        st.session_state["kriteria"] = edited_krit.to_dict("records")
        simpan_data()
        total_krit = sum(
            float(k["Bobot (%)"])
            for k in st.session_state["kriteria"]
            if str(k.get("Bobot (%)", "")).strip() != ""
        )
        st.markdown(f"#### Total Bobot: {total_krit:.1f}%")
        if abs(total_krit - 100.0) > 0.01:
            st.warning("Total bobot belum 100%. Sesuaikan bobot sebelum perhitungan final.")
        else:
            st.success("Total bobot sudah 100%.")
        if st.button("Reset ke Kriteria & Bobot Final Kelompok"):
            st.session_state["kriteria"] = copy.deepcopy(KRITERIA_DEFAULT)
            sinkronkan_ukuran_matriks()
            simpan_data()
            st.rerun()

# ---------------- 3. Perhitungan ARAS ----------------
elif halaman == "Perhitungan ARAS":
    st.title("Perhitungan ARAS")
    st.write("Di sini terlihat langkah hitungnya: data laptop, nilai terbaik setiap kriteria (A0), lalu skor tiap laptop.")
    sinkronkan_ukuran_matriks()
    nama_kolom = [str(k["Kriteria"]) for k in st.session_state["kriteria"]]
    alts = st.session_state["alternatif"]
    try:
        hasil = hitung()
    except Exception as exc:
        st.error(f"Perhitungan belum dapat dilakukan: {exc}")
        st.stop()
    if abs(total_bobot - 100.0) > 0.01:
        st.warning(f"Total bobot {total_bobot:.1f}% (belum 100%). Ki tetap dihitung relatif terhadap S0.")

    st.subheader("1. Matriks Keputusan (X) dan Alternatif Optimal (A0)")
    st.latex(r"A_{0j} = \max_i x_{ij}\ \text{(Benefit)}, \qquad A_{0j} = \min_i x_{ij}\ \text{(Cost)}")
    st.dataframe(
        pd.DataFrame([hasil["A0"]] + st.session_state["matriks"], index=["A0 (Optimal)"] + alts, columns=nama_kolom),
        width="stretch",
    )
    st.subheader("2. Matriks Normalisasi")
    st.latex(
        r"\bar{x}_{ij} = \frac{x_{ij}}{\sum_{i=0}^{m} x_{ij}}\ \text{(Benefit)}, \qquad "
        r"x^*_{ij} = \frac{1}{x_{ij}},\ \bar{x}_{ij} = \frac{x^*_{ij}}{\sum_{i=0}^{m} x^*_{ij}}\ \text{(Cost)}"
    )
    st.dataframe(
        pd.DataFrame(
            [hasil["normalised_a0"]] + hasil["normalised"],
            index=["A0 (Optimal)"] + alts,
            columns=nama_kolom,
        ).round(4),
        width="stretch",
    )
    st.subheader("3. Matriks Normalisasi Terbobot (D)")
    st.latex(r"\hat{x}_{ij} = \bar{x}_{ij} \cdot w_j, \qquad w_j = \frac{W_j}{\sum_{k=1}^{n} W_k}")
    st.dataframe(
        pd.DataFrame(
            [hasil["weighted_a0"]] + hasil["weighted"],
            index=["A0 (Optimal)"] + alts,
            columns=nama_kolom,
        ).round(4),
        width="stretch",
    )
    st.subheader("4. Nilai Optimalisasi (Si), S0, dan Tingkat Peringkat (Ki)")
    st.latex(r"S_i = \sum_{j=1}^{n} \hat{x}_{ij}, \qquad K_i = \frac{S_i}{S_0}")
    st.write(f"Nilai S0 (A0) = **{hasil['S0']:.6f}**")
    df_si = pd.DataFrame({"Alternatif": alts, "Si": hasil["Si"], "Ki": hasil["Ki"]})
    st.dataframe(df_si.round(6), width="stretch", hide_index=True)
