"""Tahap 4 - Interpreter: parse tree DSL -> objek aturan (dict)."""
from lark import Transformer


class Interpreter(Transformer):
    def parameters_count(self, a):
        return {"type": "params_count", "count": int(a[0])}

    def parameter_type(self, a):
        return {"type": "param_type", "param": str(a[0]), "tipe": str(a[1])}

    def return_type(self, a):
        return {"type": "return_type", "tipe": str(a[0])}

    def require_return(self, a):
        return {"type": "require_return"}

    def consistent(self, a):
        return {"type": "consistent", "var": str(a[0])}

    def call_rule(self, a):
        return {"type": "argument", "pos": int(a[0]), "tipe": str(a[1])}

    def check_function(self, a):
        return {"kind": "function", "name": str(a[0]), "rules": list(a[1:])}

    def check_call(self, a):
        return {"kind": "call", "name": str(a[0]), "rules": list(a[1:])}

    def start(self, a):
        return list(a)


def execute_rules(dsl_tree):
    return Interpreter().transform(dsl_tree)
