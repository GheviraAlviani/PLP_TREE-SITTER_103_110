"""Orchestrator pipeline: Python source + DSL rules -> laporan PASS/FAIL.

Pemakaian:
    python main.py [source.py] [rules.dsl] [laporan.txt]

Kode keluar: 0 sukses, 2 file tidak ditemukan, 3 sintaks Python salah,
4 sintaks DSL salah.
"""
import sys

from lark.exceptions import LarkError

from treesitter.parser import read_source, parse_source
from treesitter.extractor import extract_info
from dsl.parser import read_rules, parse_dsl
from dsl.interpreter import execute_rules
from dsl.evaluator import evaluate_all
from reports.result import generate_report


def jalankan(src, dsl, out=None):
    """Menjalankan seluruh pipeline dan mengembalikan daftar hasil aturan."""
    source = read_source(src)
    cst = parse_source(source)                   # 1. Tree-sitter
    program_info = extract_info(cst, source)     # 2. CST extractor
    dsl_code = read_rules(dsl)
    dsl_tree = parse_dsl(dsl_code)               # 3. Lark
    rules = execute_rules(dsl_tree)              # 4. Interpreter
    results = evaluate_all(rules, program_info)  # 5. Evaluator
    generate_report(results, out)                # 6. Report
    return results


def main(argv):
    src = argv[1] if len(argv) > 1 else "source/order_app.py"
    dsl = argv[2] if len(argv) > 2 else "rules/order.dsl"
    out = argv[3] if len(argv) > 3 else "hasil_dsl.txt"
    try:
        jalankan(src, dsl, out)
    except FileNotFoundError as e:
        print(f"ERROR: file tidak ditemukan: {e.filename}")
        return 2
    except SyntaxError as e:
        print(f"ERROR sintaks Python: {e}")
        return 3
    except LarkError as e:
        print("ERROR sintaks DSL: " + str(e).splitlines()[0])
        return 4
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
