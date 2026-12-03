import sys
from lark import Lark, Transformer, v_args
from lark.exceptions import LarkError

parser = Lark(open("grammar.lark").read(), parser="lalr", propagate_positions=True)


class Pengecek(Transformer):
    """Menghitung tipe tiap node dari bawah ke atas."""

    def __init__(self):
        super().__init__()
        self.simbol = {}
        self.error = []

    def int_lit(self, a):
        return "int"

    def float_lit(self, a):
        return "float"

    def str_lit(self, a):
        return "str"

    def variabel(self, a):
        return self.simbol.get(str(a[0]), "tidak_dikenal")

    def _hitung(self, kiri, kanan, op):
        if "tidak_dikenal" in (kiri, kanan):
            return "tidak_dikenal"
        if kiri in ("int", "float") and kanan in ("int", "float"):
            if op == "/":
                return "float"
            return "float" if "float" in (kiri, kanan) else "int"
        self.error.append(f"operator {op} tidak valid untuk {kiri} dan {kanan}")
        return "error"

    def tambah(self, a): return self._hitung(a[0], a[1], "+")
    def kurang(self, a): return self._hitung(a[0], a[1], "-")
    def kali(self, a): return self._hitung(a[0], a[1], "*")
    def bagi(self, a): return self._hitung(a[0], a[1], "/")


def periksa(sumber):
    hasil = []
    try:
        pohon = parser.parse(sumber)
    except LarkError as e:
        return [f"sintaks: {str(e).splitlines()[0]}"]
    t = Pengecek()
    for st in pohon.children:
        nama, tipe, expr = str(st.children[0]), str(st.children[1]), st.children[2]
        baris = st.meta.line
        t.error = []
        diberi = t.transform(expr)
        for e in t.error:
            hasil.append(f"baris {baris}: [tipe] {e}")
        if diberi == "tidak_dikenal":
            hasil.append(f"baris {baris}: [scope] ada nama yang belum didefinisikan")
        elif diberi != "error" and not (diberi == tipe or (diberi == "int" and tipe == "float")):
            hasil.append(f"baris {baris}: [tipe] '{nama}' bertipe {tipe}, diisi {diberi}")
        t.simbol[nama] = tipe
    return hasil or ["tidak ada error"]


if __name__ == "__main__":
    print("\n".join(periksa(open(sys.argv[1]).read())))