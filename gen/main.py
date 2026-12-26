#!/usr/bin/env python3
"""Prints the tables of RFC 7541 as code, and cases to test with.

usage: main.py tables RFC7541.txt > src/tables.fn
       main.py cases HPACK-TEST-CASE-FOLDER > testdata/cases.txt
"""
import json
import re
import sys

CASES = [
    ("nghttp2", 0, 10), ("nghttp2", 21, 40), ("go-hpack", 5, 20),
    ("nghttp2-change-table-size", 10, 60), ("node-http2-hpack", 20, 20),
    ("haskell-http2-linear-huffman", 3, 20), ("python-hpack", 12, 20),
    ("haskell-http2-naive", 1, 10), ("swift-nio-hpack-plain-text", 7, 10),
    ("nghttp2-16384-4096", 15, 40),
]


def part(text, start, end):
    first = text.rindex(start)
    return text[first:text.index(end, first)]


def wrapped(text):
    lines = [text[i:i + 66] for i in range(0, len(text), 66)]
    return " +\n        ".join(f'"{line}"' for line in lines)


def tables(path):
    text = open(path).read()
    static = re.findall(r"^\s+\|\s*\d+\s*\|\s*(\S+)\s*\|\s*(.*?)\s*\|\s*$",
                        part(text, "Appendix A.  Static", "Appendix B.  Huff"),
                        re.M)
    codes = re.findall(r"\(\s*(\d+)\)\s+\|[01|]+\s+[0-9a-f]+\s+\[\s*(\d+)\]",
                       part(text, "Appendix B.  Huff", "Appendix C.  Exam"))
    assert len(static) == 61 and len(codes) == 257
    sizes = {int(symbol): int(size) for symbol, size in codes}
    joined = "".join(f"{sizes[i]:02x}" for i in range(257))
    print("package hpack\n")
    print("// These tables come from RFC 7541. gen/main.py prints them.\n")
    print("// Returns how many bits the code of each byte has, in hexadecimal,")
    print("// and at last those of the end.")
    print(f"fn codeSizes() String {{\n    {wrapped(joined)}\n}}\n")
    print("// Puts in the fields that everybody knows.")
    print("fn addStatic(&table table) void {")
    for name, value in static:
        print(f'    table.addText("{name}", "{value}")')
    print("}")


def cases(folder):
    for name, story, count in CASES:
        data = json.load(open(f"{folder}/{name}/story_{story:02}.json"))
        print("S")
        for case in data["cases"][:count]:
            if case.get("header_table_size"):
                print("T", case["header_table_size"])
            print("B", case["wire"])
            for header in case["headers"]:
                for key, value in header.items():
                    print("H", key + "\t" + value)


if __name__ == "__main__":
    {"tables": tables, "cases": cases}[sys.argv[1]](sys.argv[2])
