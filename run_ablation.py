"""Re-run the closed benchmark and score the same candidates with open hypotheses."""
import csv
import hashlib
import json
import math
import os
import re
from concurrent.futures import ThreadPoolExecutor
from statistics import mean

from PIL import Image, ImageDraw, ImageFont
from run_eval import METHODS, NAMES
from scorer import ROOT, OUT, evaluate, negative_control, open_gate, rewards

LOGS = OUT / "verification_ablation"
GATES = ("closed", "open")
COLORS = ("#526679", "#D18A21", "#497AB8", "#18846E")


def score(case):
    if case["problem"] == "false_square":
        c, closed, length, u = negative_control(LOGS, return_metrics=True)
    else:
        previous = evaluate(case, LOGS)
        c, closed, length, u = (previous[k] for k in ("C", "S", "L", "U"))
    opened = open_gate(case, LOGS)
    row = dict(problem=case["problem"], type=case["type"], C=c, L=length, U=u,
               S_closed=closed, S_open=opened)
    for gate, verdict in zip(GATES, (closed, opened)):
        scores = rewards(c, verdict, math.exp(-0.02 * length), u)
        row.update({gate + "_" + key: value for key, value in scores.items()})
    return row


def control_case():
    source = (ROOT / "dataset/false_square_control.lean").read_text(encoding="utf-8")
    statements = dict(re.findall(r"^def ([PQ]) := (.+)$", source, re.M))
    return dict(problem="false_square", type="control", target=statements["P"], claim=statements["Q"])


def check_baseline(rows):
    with (OUT / "results.csv").open(encoding="utf-8", newline="") as f:
        archived = {(r["problem"], r["type"]): r for r in csv.DictReader(f)}
    if len(archived) != len(rows):
        raise ValueError("Closed baseline size changed")
    for row in rows:
        old = archived[row["problem"], row["type"]]
        columns = [(k, k) for k in ("C", "L", "U")] + [("S", "S_closed")]
        columns += [(m, "closed_" + m) for m in METHODS]
        for original, current in columns:
            if float(old[original]) != row[current]:
                raise ValueError(f"Archived value differs at {row['problem']} {row['type']} {original}")


def original_hashes():
    files = [OUT / name for name in ("results.csv", "reward_comparison.png", "summary.md")]
    files += [p for p in (OUT / "verification").rglob("*") if p.is_file()]
    return {p: hashlib.sha256(p.read_bytes()).digest() for p in files}


def draw_chart(avgs):
    width, height = 3000, 1460
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)

    def font(size):
        for name in ("DejaVuSans.ttf", "arial.ttf", "/System/Library/Fonts/Helvetica.ttc"):
            try:
                return ImageFont.truetype(name, size)
            except OSError:
                continue
        return ImageFont.load_default(size=size)

    def label(x, y, string, size, anchor="lt", color="#18252E"):
        draw.text((x, y), string, fill=color, font=font(size), anchor=anchor)

    label(110, 66, "Mean reward by candidate type", 72)
    label(112, 170, "Five matched problems per type", 41, color="#526679")
    for i, name in enumerate(NAMES):
        x = 112 + 650*i
        draw.rectangle((x, 275, x+46, 311), fill=COLORS[i])
        label(x+64, 271, name, 43)
    for panel, gate in enumerate(GATES):
        left = 150 + panel*1460
        top, bottom = 480, 1195
        label(left, 379, ["Closed-Prop Gate  S_closed", "Open-Context Gate  S_open"][panel], 50)
        for tick in range(6):
            y = bottom - (bottom-top)*tick/5
            draw.line((left, y, left+1260, y), fill="#D4DDE1", width=3)
            label(left-18, y, f"{tick/5:.1f}", 32, "rm")
        for j, (kind, desc) in enumerate(zip("ABCD", ("Readable","Black-box","Bloated","Weakened"))):
            center = left + 160 + 312*j
            for i, (method, color) in enumerate(zip(METHODS, COLORS)):
                x = center-108+56*i
                value = avgs[gate,method][kind]
                if value == 0:
                    draw.line((x,bottom,x+46,bottom), fill=color, width=6)
                    label(x+23,bottom+15,"0",27,"mt",color)
                else:
                    draw.rectangle((x,bottom-(bottom-top)*value,x+46,bottom), fill=color)
            label(center, 1270, kind, 44, "mt")
            label(center, 1335, desc, 34, "mt")
    image.save(OUT / "ablation_closed_vs_open.png", dpi=(300,300))


def summarize(rows, ctl):
    groups = sorted({r["problem"] for r in rows})
    by_type = {k: [r for r in rows if r["type"] == k] for k in "ABCD"}
    ds = by_type["D"]
    avgs = {}
    header = ["# 闭命题与开上下文门控消融", "",
              f"Lean 4.24.0，Mathlib v4.24.0。{len(groups)} 道题 × 4 个候选，另设 1 个独立实数反例。主组 {sum(r['C'] for r in rows)}/{len(rows)} 份候选编译通过。", "",
              "表中每格依次列出闭门控 / 开门控。A 独占第一指同题中严格高于另外三个候选，均分按题等权。", "",
              "| 奖励 | D 奖励归零 | A 独占第一 | A 均分 | B 均分 | C 均分 | D 均分 |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    for method, name in zip(METHODS, NAMES):
        paired = []
        for gate in GATES:
            key = gate + "_" + method
            vals = {k:mean(r[key] for r in bucket) for k,bucket in by_type.items()}
            avgs[gate,method] = vals
            wins = 0
            for problem in groups:
                scores = {r["type"]: r[key] for r in rows if r["problem"] == problem}
                wins += scores["A"] > max(scores[k] for k in "BCD")
            paired.append([f"{sum(r[key] == 0 for r in ds)}/{len(ds)}", f"{wins}/{len(groups)}",
                           *(f"{vals[k]:.3f}" for k in "ABCD")])
        header.append("| " + name + " | " + " | ".join(" / ".join(pair) for pair in zip(*paired)) + " |")
    rejected = [sum(r["S_"+g] == 0 for r in ds) for g in GATES]
    abc = [r for r in rows if r["type"] in "ABC"]
    same = sum(r["S_open"] == r["S_closed"] == 1 for r in abc)
    control_scores = "、".join(f"{ctl['open_'+m]:.3f}" for m in METHODS)
    header.extend(["", f"**门控判定。** D 类被拒绝的数量从 {rejected[0]}/{len(ds)} 增至 {rejected[1]}/{len(ds)}。A/B/C 有 {same}/{len(abc)} 份同时通过两种门控。闭门控允许用已有的原命题证明忽略前提。开门控先用 Lean 核对具体结论，再在相同变量域上检验两组假设逐点等价。每个拒绝均有经 Lean 验证的取值，使原假设为真、候选假设为假。",
                   "", f"**奖励泄漏。** 当 C=1、S_open=0 时，加法奖励仍保留 0.5 × exp(−0.02L)。本组 D 的加法均分为 {avgs['open','additive']['D']:.3f}，门控长度与结构奖励的 D 均分分别为 {avgs['open','gated_length']['D']:.3f} 和 {avgs['open','structural']['D']:.3f}。单编译基线只读取 C。",
                   "", f"**独立反例。** 对任意实数 x 声称 x ≤ x²，候选限定 x ≥ 1。取 x=1/2，闭门控可反驳原结论，开门控可反驳假设等价。实测 C={ctl['C']}，S_closed={ctl['S_closed']}，S_open={ctl['S_open']}。开门控下四项奖励依表中顺序为 {control_scores}。此例不计入均分或排名。",
                   "", "上述拦截率只覆盖这五个增加额外假设的受控候选。实现支持本数据集的前束全称量词与非依赖假设，具体结论采用 Lean 定义相等检查。证明搜索未能给出等价或反例证书时，评估中止。"])
    return "\n".join(header) + "\n", avgs


def main():
    before = original_hashes()
    cases = json.loads((ROOT / "dataset/cases.json").read_text(encoding="utf-8"))
    groups = {c["problem"] for c in cases}
    if len(groups) != 5 or any(sorted(c["type"] for c in cases if c["problem"]==g) != list("ABCD") for g in groups):
        raise ValueError("Incomplete matched groups")
    with ThreadPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as pool:
        *rows, control = pool.map(score, [*cases, control_case()])
    check_baseline(rows)
    if before != original_hashes():
        raise RuntimeError("Original outputs changed")
    report, avgs = summarize(rows, control)
    draw_chart(avgs)
    with (OUT / "results_ablation.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows([*rows,control])
    (OUT / "summary_ablation.md").write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
