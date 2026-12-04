def hitung_luas(panjang: float, lebar: float) -> float:
    luas = panjang * lebar
    return luas


def hitung_diskon(harga: int, persen: float) -> float:
    potongan = harga * persen / 100
    return harga - potongan


def main():
    x = hitung_luas(2, 3.5)
