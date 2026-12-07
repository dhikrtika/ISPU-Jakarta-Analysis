"""Pohon keputusan Iterative Dichotomiser 3 (ID3) untuk klasifikasi kategori ISPU."""

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from src import config
from src.utils import simpan_tabel, simpan_teks, split_acak

TARGET = config.KOLOM_KATEGORI
ATRIBUT = config.POLUTAN


@dataclass
class Node:
    atribut: str | None = None   # atribut pemisah (None jika daun)
    label: str | None = None     # kelas hasil (hanya untuk daun)
    mayoritas: str | None = None # kelas mayoritas, dipakai jika nilai cabang tidak dikenal
    cabang: dict = field(default_factory=dict)

    @property
    def daun(self) -> bool:
        return self.label is not None


def diskretisasi(df: pd.DataFrame) -> pd.DataFrame:
    """Ubah nilai ISPU tiap polutan menjadi Rendah/Sedang/Tinggi."""
    hasil = pd.DataFrame({
        a: pd.cut(df[a], bins=config.BATAS_DISKRET, labels=config.LABEL_DISKRET).astype(str)
        for a in ATRIBUT
    })
    hasil[TARGET] = df[TARGET].to_numpy()
    return hasil


# Perhitungan ID3
def entropy(y: pd.Series) -> float:
    """Entropy(S) = -Σ p_i log2(p_i)"""
    p = y.value_counts(normalize=True)
    return float(-(p * np.log2(p)).sum()) + 0.0  # + 0.0 menghindari tampilan -0.0


def information_gain(df: pd.DataFrame, atribut: str) -> float:
    """Gain(S, A) = Entropy(S) - Σ (|Sv|/|S|) · Entropy(Sv)"""
    sisa = sum(len(sub) / len(df) * entropy(sub[TARGET]) for _, sub in df.groupby(atribut))
    return entropy(df[TARGET]) - sisa


def tabel_gain(df: pd.DataFrame, atribut: list[str]) -> pd.DataFrame:
    """Rincian per nilai atribut: jumlah data, sebaran kelas, entropy, dan gain atribut."""
    rows = []
    for a in atribut:
        gain = round(information_gain(df, a), 4)
        for nilai, sub in df.groupby(a):
            rows.append({
                "atribut": a,
                "nilai": nilai,
                "jumlah": len(sub),
                **sub[TARGET].value_counts().to_dict(),
                "entropy": round(entropy(sub[TARGET]), 4),
                "gain": gain,
            })
    kelas = sorted(df[TARGET].unique())
    hasil = pd.DataFrame(rows)
    hasil[kelas] = hasil[kelas].fillna(0).astype(int)
    return hasil[["atribut", "nilai", "jumlah", *kelas, "entropy", "gain"]].sort_values(
        ["gain", "atribut"], ascending=[False, True], kind="stable"
    )


def bangun_pohon(df: pd.DataFrame, atribut: list[str]) -> Node:
    mayoritas = df[TARGET].mode()[0]
    if df[TARGET].nunique() == 1:
        return Node(label=df[TARGET].iat[0], mayoritas=mayoritas)
    if not atribut:
        return Node(label=mayoritas, mayoritas=mayoritas)

    terbaik = max(atribut, key=lambda a: information_gain(df, a))
    sisa = [a for a in atribut if a != terbaik]
    node = Node(atribut=terbaik, mayoritas=mayoritas)
    for nilai, sub in df.groupby(terbaik):
        node.cabang[nilai] = bangun_pohon(sub, sisa)
    return node


def prediksi_satu(node: Node, baris: pd.Series) -> str:
    while not node.daun:
        anak = node.cabang.get(baris[node.atribut])
        if anak is None:
            return node.mayoritas
        node = anak
    return node.label


def prediksi(node: Node, df: pd.DataFrame) -> pd.Series:
    return df.apply(lambda baris: prediksi_satu(node, baris), axis=1)


# Representasi pohon
def pohon_ke_teks(node: Node, indent: str = "") -> str:
    if node.daun:
        return f"{indent}→ {node.label}\n"
    teks = ""
    for nilai in config.LABEL_DISKRET:
        if nilai in node.cabang:
            anak = node.cabang[nilai]
            if anak.daun:
                teks += f"{indent}{node.atribut} = {nilai} → {anak.label}\n"
            else:
                teks += f"{indent}{node.atribut} = {nilai}\n" + pohon_ke_teks(anak, indent + "    ")
    return teks


def ekstrak_aturan(node: Node, syarat: tuple = ()) -> list[dict]:
    if node.daun:
        return [{"aturan": " DAN ".join(syarat) or "(semua)", "kelas": node.label}]
    aturan = []
    for nilai, anak in node.cabang.items():
        aturan += ekstrak_aturan(anak, (*syarat, f"{node.atribut}={nilai}"))
    return aturan


def jalankan(harian: pd.DataFrame) -> dict:
    train_raw, test_raw = split_acak(harian, config.TEST_SIZE, config.SEED, stratify=TARGET)
    train, test = diskretisasi(train_raw), diskretisasi(test_raw)

    pohon = bangun_pohon(train, ATRIBUT)
    pred = prediksi(pohon, test)
    akurasi = float((pred == test[TARGET]).mean())
    confusion = pd.crosstab(test[TARGET], pred, rownames=["aktual"], colnames=["prediksi"])
    aturan = pd.DataFrame(ekstrak_aturan(pohon))
    gain_akar = tabel_gain(train, ATRIBUT)

    simpan_tabel(diskretisasi(harian)[ATRIBUT].apply(pd.Series.value_counts).fillna(0).astype(int),
                 "id3_distribusi_diskretisasi", index=True)
    simpan_tabel(gain_akar, "id3_gain_akar")
    simpan_tabel(aturan, "id3_aturan")
    simpan_tabel(confusion, "id3_confusion_matrix", index=True)
    simpan_teks(pohon_ke_teks(pohon), "id3_pohon")

    # Sampel seimbang per kelas untuk perhitungan manual
    sampel_raw = harian.groupby(TARGET, group_keys=False).sample(
        config.N_SAMPEL_ID3_PER_KELAS, random_state=config.SEED
    )
    sampel = diskretisasi(sampel_raw)
    sampel.insert(0, "tanggal", sampel_raw["tanggal"].dt.date.to_numpy())
    for a in ATRIBUT:
        sampel.insert(sampel.columns.get_loc(a), f"{a}_nilai", sampel_raw[a].to_numpy())
    sampel.to_csv(config.SAMPEL_DIR / "sampel_id3.csv", index=False)
    pohon_sampel = bangun_pohon(sampel, ATRIBUT)
    simpan_tabel(tabel_gain(sampel, ATRIBUT), "sampel_id3_gain_akar")
    simpan_teks(pohon_ke_teks(pohon_sampel), "sampel_id3_pohon")

    return {
        "pohon": pohon,
        "akurasi": akurasi,
        "confusion": confusion,
        "aturan": aturan,
        "gain_akar": gain_akar,
        "n_train": len(train),
        "n_test": len(test),
        "entropy_awal": entropy(train[TARGET]),
    }
