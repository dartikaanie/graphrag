"""Setiap token angka di LAPORAN_HASIL.md harus dapat ditelusuri ke sel CSV (csv/*.csv, konfirmasi_angka.csv, daftar run)."""
import csv, re, json
from pathlib import Path
OUT = Path(__file__).resolve().parent
vals = set()
files = list((OUT / "csv").glob("*.csv")) + [OUT / "konfirmasi_angka.csv"]
def nums(text):
    return [float(x.replace(",", ".")) for x in re.findall(r"-?\d+(?:[.,]\d+)?", str(text))]
for f in files:
    for row in csv.reader(open(f)):
        for cell in row:
            for v in nums(cell): vals.add(v)
vlist = sorted(vals)
from decimal import Decimal, ROUND_HALF_UP, ROUND_HALF_EVEN
def found(tok):
    d = len(tok.split(",")[1]) if "," in tok else 0
    x = Decimal(tok.replace(",", "."))
    q = Decimal(1).scaleb(-d)
    for v in vals:
        for scale in (1, 100):
            y = Decimal(repr(v)) * scale
            if d == 0 and y == x: return True
            if d > 0 and (y.quantize(q, ROUND_HALF_UP) == x or y.quantize(q, ROUND_HALF_EVEN) == x): return True
    return False
text = (OUT / "LAPORAN_HASIL.md").read_text()
text = re.sub(r"`[^`]*`", " ", text)                       # kode/path inline
text = re.sub(r"\d{4}-\d{2}-\d{2}T[\d:.+\-]+", " ", text)   # timestamp
text = re.sub(r"(?m)^#+ .*$", lambda m: re.sub(r"\d", "", m.group(0)), text)  # nomor heading
text = re.sub(r"^\s*\d+\.\s", " ", text, flags=re.M)         # nomor daftar
text = re.sub(r"\b[Ss]ource\b|\b[0-9a-f]{10}\b", " ", text)
toks = re.findall(r"(?<![\w.])\d+(?:,\d+)?(?![\w])", text)
miss = sorted({t for t in toks if not found(t)}, key=lambda s: float(s.replace(",", ".")))
print(f"{len(toks)} token angka diperiksa; tidak ditemukan di CSV: {len(miss)}")
print(miss)
