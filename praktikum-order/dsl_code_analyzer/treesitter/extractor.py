"""Tahap 2 - CST Extractor: menelusuri CST, mengambil informasi program
(fungsi, parameter, assignment, return, pemanggilan) beserta tipe numeriknya."""

NUM = ("int", "float")


def _teks(node):
    return node.text.decode()


def gabung(op, a, b):
    """Tipe hasil operasi biner a op b."""
    if "unknown" in (a, b):
        return "unknown"
    if a in NUM and b in NUM:
        if op == "/":
            return "float"
        return "float" if "float" in (a, b) else "int"
    if op == "+" and a == "str" and b == "str":
        return "str"
    return "invalid"          # misalnya str + int


def tipe_ekspresi(node, env):
    t = node.type
    if t == "integer":
        return "int"
    if t == "float":
        return "float"
    if t == "string":
        return "str"
    if t == "identifier":
        return env.get(_teks(node), "unknown")
    if t == "parenthesized_expression":
        return tipe_ekspresi(node.named_children[0], env)
    if t == "binary_operator":
        op = _teks(node.child_by_field_name("operator"))
        kiri = tipe_ekspresi(node.child_by_field_name("left"), env)
        kanan = tipe_ekspresi(node.child_by_field_name("right"), env)
        return gabung(op, kiri, kanan)
    return "unknown"          # call, attribute, dll. tidak ditebak


def _tipe_anotasi(teks):
    return teks if teks in ("int", "float", "str") else "unknown"


def _ambil_parameter(func):
    hasil = []
    for p in func.child_by_field_name("parameters").named_children:
        if p.type == "typed_parameter":
            nama = _teks(p.named_children[0])
            tipe = _tipe_anotasi(_teks(p.child_by_field_name("type")))
        elif p.type == "identifier":
            nama, tipe = _teks(p), "unknown"
        else:
            continue
        if nama != "self":
            hasil.append((nama, tipe))
    return hasil


def _telusuri(node, env, fn, info):
    """DFS sesuai urutan kode. Tidak masuk ke fungsi bersarang."""
    if node.type == "function_definition":
        return
    if node.type == "assignment":
        kiri = node.child_by_field_name("left")
        kanan = node.child_by_field_name("right")
        if kanan is not None:
            _telusuri(kanan, env, fn, info)
            if kiri.type == "identifier":
                nama = _teks(kiri)
                tipe = tipe_ekspresi(kanan, env)
                fn["assigns"].setdefault(nama, []).append(
                    (tipe, node.start_point[0] + 1))
                env.setdefault(nama, tipe)     # tipe "deklarasi" = tugas pertama
        return
    if node.type == "return_statement":
        fn["has_return"] = True
        if node.named_children:
            fn["returns"].append((tipe_ekspresi(node.named_children[0], env),
                                  node.start_point[0] + 1))
    if node.type == "call":
        f = node.child_by_field_name("function")
        if f.type == "identifier":
            nama = _teks(f)
        elif f.type == "attribute":
            nama = _teks(f.child_by_field_name("attribute"))
        else:
            nama = None
        if nama:
            args = [tipe_ekspresi(a, env)
                    for a in node.child_by_field_name("arguments").named_children
                    if a.type != "keyword_argument"]
            info["calls"].append({"name": nama, "args": args,
                                  "line": node.start_point[0] + 1})
    for anak in node.named_children:
        _telusuri(anak, env, fn, info)


def _fungsi(node, info):
    nama = _teks(node.child_by_field_name("name"))
    params = _ambil_parameter(node)
    fn = {"name": nama, "line": node.start_point[0] + 1, "params": params,
          "assigns": {}, "returns": [], "has_return": False}
    env = dict(params)
    _telusuri(node.child_by_field_name("body"), env, fn, info)
    info["functions"].setdefault(nama, []).append(fn)


def _cari_fungsi(node, info):
    if node.type == "function_definition":
        _fungsi(node, info)
    for anak in node.named_children:
        _cari_fungsi(anak, info)


def extract_info(root, source=None):
    info = {"functions": {}, "calls": []}
    _cari_fungsi(root, info)
    return info
