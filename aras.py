"""Perhitungan Additive Ratio Assessment (ARAS) murni (tanpa Streamlit).

Langkah metode ARAS standar (normalisasi jumlah kolom):
1. Menentukan kriteria, bobot (total = 1), dan matriks keputusan X (m x n).
2. Menentukan alternatif optimal A0: Benefit = max, Cost = min.
3. Normalisasi matriks (dengan baris A0 sebagai i = 0):
   - Benefit: x_bar_ij = x_ij / sum(x_ij untuk i = 0..m)
   - Cost:    x*_ij = 1 / x_ij, lalu x_bar_ij = x*_ij / sum(x*_ij untuk i = 0..m)
4. Matriks normalisasi terbobot: D_ij = x_bar_ij * w_j.
5. Nilai fungsi optimalisasi: Si = sum(D_ij), termasuk S0 untuk A0.
6. Nilai tingkat peringkat / utilitas: Ki = Si / S0.
7. Perangkingan berdasarkan Ki terbesar (rentang 0..1).
"""


def hitung_aras(matrix, kinds, weights):
    """Hitung ARAS.

    matrix: list[list[float]]  ukuran m x n (baris=alternatif, kolom=kriteria)
    kinds:  list[str]          "Benefit" atau "Cost" untuk tiap kolom
    weights: list[float]       bobot desimal per kriteria (mis. 0.20 untuk 20%)

    Mengembalikan dict berisi A0, normalised, normalised_a0, weighted, weighted_a0,
    Si, S0, Ki, ranking.
    """
    if not matrix or not matrix[0]:
        raise ValueError("Matriks keputusan kosong.")
    m = len(matrix)
    n = len(matrix[0])
    if any(len(row) != n for row in matrix):
        raise ValueError("Semua baris matriks harus memiliki jumlah kriteria yang sama.")
    if len(kinds) != n or len(weights) != n:
        raise ValueError("Jumlah sifat/bobot kriteria harus sama dengan jumlah kolom matriks.")
    total_w = sum(weights)
    if total_w <= 0:
        raise ValueError("Total bobot harus lebih dari 0.")
    norm_weights = [w / total_w for w in weights]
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

    # Gabungkan A0 (indeks 0) dan seluruh alternatif (indeks 1..m)
    semua_baris = [a0] + [list(row) for row in matrix]

    # Normalisasi berbasis jumlah kolom (termasuk A0)
    semua_norm = [[0.0] * n for _ in range(m + 1)]
    for j in range(n):
        if kinds[j] == "Benefit":
            total_kolom = sum(semua_baris[i][j] for i in range(m + 1))
            for i in range(m + 1):
                semua_norm[i][j] = semua_baris[i][j] / total_kolom
        else:
            invers = [1.0 / semua_baris[i][j] for i in range(m + 1)]
            total_invers = sum(invers)
            for i in range(m + 1):
                semua_norm[i][j] = invers[i] / total_invers

    normalised_a0 = semua_norm[0]
    normalised = semua_norm[1:]

    # Matriks terbobot D_ij = x_bar_ij * w_j
    weighted_a0 = [normalised_a0[j] * norm_weights[j] for j in range(n)]
    weighted = [[normalised[i][j] * norm_weights[j] for j in range(n)] for i in range(m)]

    s0 = sum(weighted_a0)
    si = [sum(baris) for baris in weighted]
    if s0 <= 0:
        raise ValueError("Nilai optimal S0 harus lebih dari 0.")
    ki = [s / s0 for s in si]

    urutan = sorted(range(m), key=lambda i: ki[i], reverse=True)
    ranking = [
        {"peringkat": r + 1, "indeks": i, "Si": si[i], "Ki": ki[i]}
        for r, i in enumerate(urutan)
    ]

    return {
        "A0": a0,
        "normalised_a0": normalised_a0,
        "normalised": normalised,
        "weighted_a0": weighted_a0,
        "weighted": weighted,
        "Si": si,
        "S0": s0,
        "Ki": ki,
        "ranking": ranking,
    }
