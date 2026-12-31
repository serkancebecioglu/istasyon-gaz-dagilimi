#!/usr/bin/env python3
"""Son anın alanlarından LFL bulutunun özetini çıkarır. Kullanım: python3 araclar/ozet.py dagilim cikti_klasoru

Okunan dosyalar (OpenFOAM metin biçimi): <son an>/C (hücre merkezleri), V (hücre hacimleri), C3H8 (kütle kesri).
Kütle kesri hacim kesrine çevrilir: X = (Y/M_yakıt) / (Y/M_yakıt + (1-Y)/M_hava).
"""
import os, re, sys
import numpy as np

M_YAKIT, M_HAVA = 44.097, 28.96
LFL = 0.017          # propan, hacimce %1,7
KAYNAK = (15.5, 20.0)


def son_an(d):
    z = [x for x in os.listdir(d) if re.fullmatch(r"\d+(\.\d+)?", x) and float(x) > 0]
    if not z: raise SystemExit("sonuç anı yok")
    return max(z, key=float)


def alan(yol, n=None):
    s = open(yol).read()
    m = re.search(r"internalField\s+uniform\s+([^;]+);", s)
    if m:
        v = m.group(1).strip()
        if n is None: raise SystemExit(yol + ": tekdüze alan, boyut bilinmiyor")
        return np.full((n,) + ((3,) if v.startswith("(") else ()), 0.0) + np.array([float(x) for x in v.strip("()").split()]).squeeze()
    m = re.search(r"internalField\s+nonuniform\s+List<(\w+)>\s*(\d+)\s*\(", s)
    if not m: raise SystemExit(yol + ": okunamadı")
    adet = int(m.group(2)); g = s[m.end():]
    if m.group(1) == "vector":
        a = np.array(re.findall(r"\(\s*([^\s()]+)\s+([^\s()]+)\s+([^\s()]+)\s*\)", g)[:adet], dtype=float)
    else:
        a = np.array(g.split(")")[0].split()[:adet], dtype=float)
    if len(a) != adet: raise SystemExit(yol + ": %d bekleniyordu, %d okundu" % (adet, len(a)))
    return a


def main(d, cikti):
    t = son_an(d); k = os.path.join(d, t)
    C = alan(os.path.join(k, "C")); n = len(C); V = alan(os.path.join(k, "V"), n); Y = alan(os.path.join(k, "C3H8"), n)
    Y = np.clip(Y, 0, 1); X = (Y / M_YAKIT) / (Y / M_YAKIT + (1 - Y) / M_HAVA)
    os.makedirs(cikti, exist_ok=True)
    sat = ["## Ağır gaz dağılımı — özet (t = %s s)" % t, "", "| Büyüklük | Değer |", "|---|---|",
           "| Hücre sayısı | %d |" % n, "| En yüksek hacim kesri | %% %.2f |" % (100 * X.max()), "| Alandaki yakıt kütlesi (yaklaşık) | %.2f kg |" % float((Y * V).sum() * 1.2)]
    for ad, esik in (("LFL (%% %.1f)" % (100 * LFL), LFL), ("LFL / 2", LFL / 2)):
        i = X >= esik
        if not i.any():
            sat.append("| %s bulutu | yok |" % ad); continue
        dx = C[i, 0] - KAYNAK[0]; dy = np.abs(C[i, 1] - KAYNAK[1])
        sat += ["| %s: rüzgâr yönünde en uzak nokta | %.1f m |" % (ad, dx.max()), "| %s: rüzgâra karşı en uzak nokta | %.1f m |" % (ad, max(0.0, -dx.min())),
                "| %s: yanlara en uzak nokta | %.1f m |" % (ad, dy.max()), "| %s: en yüksek nokta | %.2f m |" % (ad, C[i, 2].max()), "| %s: bulut hacmi | %.1f m³ |" % (ad, V[i].sum())]
    sat += ["", "Rüzgâr 1 m/s, salım 0,1 kg/s propan (zeminde 1 m² yüzey). Sonuç doğrulanmamış bir yöntem denemesidir."]
    open(os.path.join(cikti, "ozet.md"), "w").write("\n".join(sat) + "\n"); print("\n".join(sat))
    try:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        zmin = C[:, 2].min(); i = C[:, 2] <= zmin + 1e-6
        fig, ax = plt.subplots(figsize=(10, 6.5), dpi=130)
        c = ax.tricontourf(C[i, 0], C[i, 1], 100 * X[i], levels=[0.1, 0.425, 0.85, 1.7, 3, 5, 10, 100], cmap="YlOrRd", norm=matplotlib.colors.LogNorm(vmin=0.1, vmax=100))
        ax.tricontour(C[i, 0], C[i, 1], 100 * X[i], levels=[0.85, 1.7], colors=["#1e3a8a", "#000000"], linewidths=[1.2, 2.0])
        fig.colorbar(c, label="Propan, hacimce %"); ax.plot(*KAYNAK, "k^"); ax.set_aspect("equal"); ax.set_xlabel("x (m) — rüzgâr yönü →"); ax.set_ylabel("y (m)")
        ax.set_title("Zemine en yakın katmanda derişim, t = %s s (siyah: LFL, mavi: LFL/2)" % t)
        fig.savefig(os.path.join(cikti, "zemin_derisim.png"), bbox_inches="tight")
    except Exception as e:
        print("görsel üretilemedi:", e)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
