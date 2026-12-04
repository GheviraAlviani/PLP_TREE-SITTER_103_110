def pajak(total: float, tarif: float) -> float:
    return total * tarif


def main():
    pajak(100.0, "0.11")
    pajak(100, 0.11)
