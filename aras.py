"""Perhitungan Additive Ratio Assessment (ARAS) murni (tanpa Streamlit).

Langkah sesuai checklist kelompok:
1. Matriks keputusan X (alternatif x kriteria).
2. A0: Benefit = nilai terbesar, Cost = nilai terkecil.
3. Normalisasi: Benefit = nilai / A0, Cost = A0 / nilai.
4. Normalisasi dikalikan bobot kriteria.
5. Si = jumlah nilai terbobot tiap alternatif; S0 = jumlah untuk A0.
6. Ki = Si / S0. Ki terbesar adalah peringkat 1.
"""


def hitung_aras(matrix, kinds, weights):
    """Hitung ARAS.

    matrix: list[list[float]]  ukuran m x n (baris=alternatif, kolom=kriteria)
    kinds:  list[str]          "Benefit" atau "Cost" untuk tiap kolom
    weights: list[float]       bobot desimal per kriteria (mis. 0.20 untuk 20%)

    Mengembalikan dict berisi A0, normalised, weighted, Si, S0, Ki, ranking.
    """
    if not matrix or not matrix[0]:
        raise ValueError("Matriks keputusan kosong.")
    m = len(matrix)
    n = len(matrix[0])
    if any(len(row) != n for row in matrix):
        raise ValueError("Semua baris matriks harus memiliki jumlah kriteria yang sama.")
    if len(kinds) != n or len(weights) != n:
        raise ValueError("Jumlah sifat/bobot kriteria harus sama dengan jumlah kolom matriks.")
    for j in range(n):
        if kinds[j] not in ("Benefit", "Cost"):
            raise ValueError(f"Sifat kriteria ke-{j + 1} harus Benefit atau Cost.")
        if weights[j] < 0:
            raise ValueError("Bobot kriteria tidak boleh negatif.")
        for i in range(m):
            if matrix[i][j] <= 0:
                raise ValueError(
                    "Semua nilai kriteria harus > 0 untuk normalisasi ARAS "
                    f"(baris {i + 1}, kolom {j + 1} bernilai {matrix[i][j]})."
                )

    # Alternatif optimal A0
    a0 = []
    for j in range(n):
        kolom = [matrix[i][j] for i in range(m)]
        a0.append(max(kolom) if kinds[j] == "Benefit" else min(kolom))

    # Normalisasi
    normalised = []
    for i in range(m):
        baris = []
        for j in range(n):
            if kinds[j] == "Benefit":
                baris.append(matrix[i][j] / a0[j])
            else:
                baris.append(a0[j] / matrix[i][j])
        normalised.append(baris)

    # Terbobot dan Si
    weighted = [[normalised[i][j] * weights[j] for j in range(n)] for i in range(m)]
    si = [sum(baris) for baris in weighted]

    # S0: jumlah terbobot untuk baris optimal A0 (semua ternormalisasi = 1)
    s0 = sum(weights)
    if s0 <= 0:
        raise ValueError("Total bobot harus lebih dari 0.")
    ki = [s / s0 for s in si]

    urutan = sorted(range(m), key=lambda i: ki[i], reverse=True)
    ranking = [
        {"peringkat": r + 1, "indeks": i, "Si": si[i], "Ki": ki[i]}
        for r, i in enumerate(urutan)
    ]

    return {
        "A0": a0,
        "normalised": normalised,
        "weighted": weighted,
        "Si": si,
        "S0": s0,
        "Ki": ki,
        "ranking": ranking,
    }
