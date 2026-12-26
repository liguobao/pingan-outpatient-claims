"""Validate one patient's local CSV. No network or claims submission."""
import argparse
import csv
import datetime
import re
from collections import Counter
from pathlib import Path

FIELDS = "就诊日期,科室,票据代码,票据号码,金额,状态".split(",")

def date(s):
    d = datetime.date.fromisoformat(s)
    if d.isoformat() != s:
        raise ValueError(s)
    return d

def money(n):
    return f"{n // 100}.{n % 100:02d}"

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file", type=Path)
    p.add_argument("start", type=date)
    p.add_argument("end", type=date)
    a = p.parse_args()
    if a.start > a.end:
        p.error("日期范围倒置")
    with a.file.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or not set(FIELDS).issubset(reader.fieldnames) or len(set(reader.fieldnames)) != len(reader.fieldnames):
            p.error("请核对列名")
        rows = list(reader)
    if "医院" not in reader.fieldnames:
        print("旧版台账未列医院，仅供复核，请补全医院和院区后再分案")
    keys = Counter()
    parsed = []
    for i, row in enumerate(rows, 2):
        if None in row or any(not (row[k] or "").strip() for k in FIELDS):
            p.error(f"第 {i} 行缺字段或列错位")
        ds, dept, code, number, amount, state = (row[k].strip() for k in FIELDS)
        try:
            day = date(ds)
        except ValueError:
            p.error(f"第 {i} 行日期无效")
        if not re.fullmatch(r"[0-9]{1,10}(?:\.[0-9]{1,2})?", amount):
            p.error(f"第 {i} 行金额需为非负元，最多两位小数")
        whole, _, frac = amount.partition(".")
        cents = int(whole)*100 + int(frac.ljust(2, "0"))
        key = code.upper(), number.upper()
        keys[key] += 1
        hospital = (row.get("医院") or "").strip()
        campus = (row.get("院区") or "").strip()
        if "医院" not in reader.fieldnames:
            hospital = "旧账未分院"
        parsed.append((i, hospital, campus or "院区未列", day, dept, key, cents, state))
    totals = Counter()
    selected = 0
    for i, hospital, campus, day, dept, key, cents, state in parsed:
        reasons = []
        if hospital in {"", "未知", "待核"}:
            reasons.append("医院待核")
        if keys[key] > 1:
            reasons.append("重复或历史冲突")
        if state != "正常未报":
            reasons.append(state)
        if not a.start <= day <= a.end:
            reasons.append("范围外")
        if not cents or any(not re.fullmatch("[A-Z0-9-]*[0-9][A-Z0-9-]*", v) for v in key):
            reasons.append("票号或金额待核")
        if reasons:
            print(f"排除第 {i} 行", "、".join(reasons))
        else:
            totals[hospital, campus, day, dept] += cents
            selected += 1
    groups = Counter()
    first = {}
    for (hospital, campus, day, dept), cents in sorted(totals.items()):
        print(hospital, campus, day, dept, money(cents))
        groups[hospital, campus] += cents
        first.setdefault((hospital, campus), day)
    for group, cents in groups.items():
        print("分组", *group, "小计", money(cents), "元，最早就诊日", first[group])
    print("候选", selected, "张，票面合计", money(sum(totals.values())), "元")


if __name__ == "__main__":
    main()
