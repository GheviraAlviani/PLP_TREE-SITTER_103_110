"""Tahap 5 - Rule Evaluation Engine: aturan vs informasi program -> PASS/FAIL/ERROR."""


def cocok(aktual, harapan):
    """Tipe aktual boleh dipakai untuk tipe harapan? (int boleh jadi float)"""
    return aktual == harapan or (aktual == "int" and harapan == "float")


def _hasil(rule, status, detail):
    return {"rule": rule, "status": status, "detail": detail}


def _eval_function(check, info):
    nama = check["name"]
    daftar = info["functions"].get(nama)
    if not daftar:
        return [_hasil(f"{nama}", "ERROR", "fungsi tidak ditemukan di source")]
    fn = daftar[0]
    out = []
    for r in check["rules"]:
        t = r["type"]
        if t == "params_count":
            n = len(fn["params"])
            label = f"{nama}: PARAMETERS COUNT {r['count']}"
            out.append(_hasil(label, "PASS" if n == r["count"] else "FAIL",
                              f"jumlah parameter = {n}"))
        elif t == "param_type":
            label = f"{nama}: PARAMETER {r['param']} TYPE {r['tipe']}"
            tipe = dict(fn["params"]).get(r["param"])
            if tipe is None:
                out.append(_hasil(label, "ERROR", "parameter tidak ada"))
            else:
                out.append(_hasil(label, "PASS" if tipe == r["tipe"] else "FAIL",
                                  f"anotasi = {tipe}"))
        elif t == "require_return":
            out.append(_hasil(f"{nama}: REQUIRE RETURN",
                              "PASS" if fn["has_return"] else "FAIL", ""))
        elif t == "return_type":
            label = f"{nama}: RETURN TYPE {r['tipe']}"
            if not fn["returns"]:
                out.append(_hasil(label, "FAIL", "tidak ada return bernilai"))
            for tipe, baris in fn["returns"]:
                if tipe == "unknown":
                    out.append(_hasil(label, "ERROR",
                                      f"baris {baris}: tipe tidak dapat ditentukan"))
                elif tipe == "invalid":
                    out.append(_hasil(label, "FAIL",
                                      f"baris {baris}: operasi tidak valid (mis. str + int)"))
                else:
                    ok = cocok(tipe, r["tipe"])
                    out.append(_hasil(label, "PASS" if ok else "FAIL",
                                      f"baris {baris}: mengembalikan {tipe}"))
        elif t == "consistent":
            label = f"{nama}: CONSISTENT VARIABLE {r['var']}"
            tugas = fn["assigns"].get(r["var"], [])
            if not tugas:
                out.append(_hasil(label, "ERROR", "variabel tidak ditemukan"))
                continue
            deklarasi = tugas[0][0]
            salah = [(t2, b) for t2, b in tugas[1:]
                     if t2 != "unknown" and not cocok(t2, deklarasi)]
            if salah:
                rinci = "; ".join(f"baris {b}: diisi {t2}" for t2, b in salah)
                out.append(_hasil(label, "FAIL",
                                  f"bertipe {deklarasi} (baris {tugas[0][1]}), {rinci}"))
            else:
                out.append(_hasil(label, "PASS", f"selalu {deklarasi}"))
    return out


def _eval_call(check, info):
    nama = check["name"]
    panggilan = [c for c in info["calls"] if c["name"] == nama]
    if not panggilan:
        return [_hasil(nama, "ERROR", "pemanggilan tidak ditemukan di source")]
    out = []
    for c in panggilan:
        for r in check["rules"]:
            label = f"CALL {nama} (baris {c['line']}): ARGUMENT {r['pos']} TYPE {r['tipe']}"
            if r["pos"] > len(c["args"]):
                out.append(_hasil(label, "ERROR", "argumen tidak ada"))
                continue
            aktual = c["args"][r["pos"] - 1]
            if aktual == "unknown":
                out.append(_hasil(label, "ERROR", "tipe argumen tidak dapat ditentukan"))
            else:
                out.append(_hasil(label, "PASS" if cocok(aktual, r["tipe"]) else "FAIL",
                                  f"argumen bertipe {aktual}"))
    return out


def evaluate_all(rules, info):
    hasil = []
    for check in rules:
        fn = _eval_function if check["kind"] == "function" else _eval_call
        hasil.extend(fn(check, info))
    return hasil
