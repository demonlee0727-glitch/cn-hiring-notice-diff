#!/usr/bin/env python3
"""按文本代码提取 CSV 候选行，并保留原始字段与物理行号。"""
import argparse
import csv
import json
import sys


def read_matches(path, column, code):
    with open(path, encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        header = next(reader, [])
        if header.count(column) != 1 or len(header) != len(set(header)):
            raise ValueError("请确认代码列表头存在且所有表头均唯一")
        index = header.index(column)
        matches = []
        for row in reader:
            end = reader.line_num
            if not row or not any(cell.strip() for cell in row):
                continue
            if len(row) != len(header):
                raise ValueError(f"第 {end} 行字段数与表头不符")
            if row[index].strip() == code:
                matches.append({"结束行": end, "字段": dict(zip(header, row))})
        return matches


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", help="含表头的 UTF-8 CSV 文件")
    parser.add_argument("code", help="保留前导零的岗位代码")
    parser.add_argument("--column", default="岗位代码", help="代码列表头")
    args = parser.parse_args()
    code = args.code.strip()
    if not code:
        parser.error("岗位代码不能为空")
    try:
        matches = read_matches(args.csv_file, args.column, code)
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(2, f"读取失败：{exc}\n")
    print(json.dumps({"岗位代码": code, "命中数": len(matches), "候选行": matches},
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
