"""Menjalankan seluruh skenario uji pipeline dan membandingkan dengan ekspektasi.

Jalankan dari folder dsl_code_analyzer:   python uji/jalankan_uji.py
"""
import contextlib
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from main import jalankan, main  # noqa: E402

P = lambda f: os.path.join(HERE, f)

# (nama, file .py, file .dsl, status yang diharapkan berurutan)
UJI_HASIL = [
    ("1. Program benar", "benar.py", "benar.dsl", ["PASS"] * 12),
    ("2. Tipe/operator salah", "tipe_salah.py", "tipe_salah.dsl",
     ["PASS", "FAIL", "FAIL"]),
    ("3. Return hilang", "return_hilang.py", "return_hilang.dsl",
     ["PASS", "FAIL", "FAIL"]),
    ("4. Parameter salah", "parameter_salah.py", "parameter_salah.dsl",
     ["FAIL", "FAIL", "ERROR", "PASS"]),
    ("5. Fungsi/panggilan tidak ada", "parameter_salah.py", "tidak_ditemukan.dsl",
     ["ERROR", "ERROR"]),
    ("6. Argumen pemanggilan salah", "argumen_salah.py", "argumen_salah.dsl",
     ["FAIL", "PASS"]),
]

# (nama, file .py, file .dsl, kode keluar yang diharapkan dari main())
UJI_ERROR = [
    ("7. DSL tidak valid", "benar.py", "dsl_rusak.dsl", 4),
    ("8. Python tidak valid", "python_rusak.py", "benar.dsl", 3),
    ("9. File tidak ada", "tidak_ada.py", "benar.dsl", 2),
]


def senyap(fn, *a):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        hasil = fn(*a)
    return hasil, buf.getvalue()


def main_uji():
    cocok = 0
    total = len(UJI_HASIL) + len(UJI_ERROR)
    for nama, py, dsl, harap in UJI_HASIL:
        hasil, _ = senyap(jalankan, P(py), P(dsl), None)
        aktual = [r["status"] for r in hasil]
        ok = aktual == harap
        cocok += ok
        print(f"[{'OK' if ok else 'BEDA'}] {nama}")
        if not ok:
            print("   harapan:", harap)
            print("   aktual :", aktual)
            for r in hasil:
                print(f"     {r['status']:5} {r['rule']} ({r['detail']})")
    for nama, py, dsl, kode in UJI_ERROR:
        aktual, keluaran = senyap(main, ["main.py", P(py), P(dsl), os.devnull])
        ok = aktual == kode
        cocok += ok
        print(f"[{'OK' if ok else 'BEDA'}] {nama} -> kode {aktual}: {keluaran.strip()}")
    print(f"\n{cocok}/{total} skenario sesuai ekspektasi")
    return 0 if cocok == total else 1


if __name__ == "__main__":
    sys.exit(main_uji())
