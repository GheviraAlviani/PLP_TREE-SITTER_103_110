"""Tahap 6 - Report generator."""


def generate_report(results, path=None):
    baris = ["STATIC CODE ANALYSIS", "=" * 20]
    for r in results:
        d = f"  ({r['detail']})" if r["detail"] else ""
        baris.append(f"[{r['status']:5}] {r['rule']}{d}")
    lulus = sum(1 for r in results if r["status"] == "PASS")
    baris.append("")
    baris.append(f"Final result: {lulus}/{len(results)} rules passed")
    teks = "\n".join(baris)
    print(teks)
    if path:
        with open(path, "w", encoding="utf-8") as f:
            f.write(teks + "\n")
