"""Tahap 1 - Tree-sitter: teks Python -> CST."""
import tree_sitter_python as tspython
from tree_sitter import Language, Parser

_parser = Parser(Language(tspython.language()))


def read_source(path):
    with open(path, "rb") as f:
        return f.read()


def parse_source(source: bytes):
    tree = _parser.parse(source)
    if tree.root_node.has_error:
        raise SyntaxError("Source Python punya error sintaks (ada node ERROR)")
    return tree.root_node
