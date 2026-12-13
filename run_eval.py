import csv
import json
import os
from concurrent.futures import ThreadPoolExecutor
from statistics import mean

from PIL import Image, ImageDraw, ImageFont
from scorer import ROOT, OUT, evaluate, negative_control

METHODS = ["compile_only", "additive", "gated_length", "structural"]
NAMES = ["Compile-only", "Additive", "Gated length", "Structural"]


def chart(means):
    image = Image.new("RGB", (2100, 1350), "white")
    draw = ImageDraw.Draw(image)

    def font(size):
        for family in ("DejaVuSans.ttf", "arial.ttf", "/System/Library/Fonts/Helvetica.ttc"):
            try:
                return ImageFont.truetype(family, size)
            except OSError:
                continue
        return ImageFont.load_default(size=size)

    colors = ["#526679", "#D18A21", "#497AB8", "#18846E"]
    draw.text((140, 65), "Mean reward by candidate type", fill="#18252E", font=font(68))
    draw.text((140, 168), "Five matched problems per group", fill="#526679", font=font(40))
    for i, name in enumerate(NAMES):
        x = 155 + 470 * i
        draw.rectangle((x, 291, x+45, 328), fill=colors[i])
        draw.text((x+62, 280), name, fill="#18252E", font=font(40))
    left, top, bottom = 168, 431, 1120
    for tick in range(6):
        y = bottom - (bottom - top)*tick/5
        draw.line((left, y, 2004, y), fill="#D4DDE1", width=3)
        draw.text((left-24, y), f"{tick/5:.1f}", anchor="rm", font=font(34), fill="#42515B")
    for j, (kind, label) in enumerate(zip("ABCD", ["Readable", "Black-box", "Bloated", "Weakened"])):
        center = 395 + 460*j
        for i, method in enumerate(METHODS):
            x = center - 152 + i*78
            height = means[method][kind]*(bottom-top)
            draw.rectangle((x, bottom-height, x+64, bottom), fill=colors[i])
        draw.text((center, 1168), f"{kind}   {label}", anchor="mt", font=font(39), fill="#18252E")
    image.save(OUT / "reward_comparison.png", dpi=(300, 300))


def main():
    cases = json.loads((ROOT / "dataset/cases.json").read_text(encoding="utf-8"))
    groups = sorted(set(c["problem"] for c in cases))
    assert len(groups) == 5 and all(sorted(c["type"] for c in cases if c["problem"] == g) == list("ABCD") for g in groups)
    ctl = negative_control()
    with ThreadPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as pool:
        rows = list(pool.map(evaluate, cases))
    if any(row["C"] != 1 for row in rows):
        raise ValueError("A controlled proof failed. Inspect outputs/verification.")
    with (OUT / "results.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    means = {m: {k:mean(r[m] for r in rows if r["type"] == k) for k in "ABCD"} for m in METHODS}
    summary = ["# Lean 4 奖励与重排实验", "", f"Lean 4.24.0，Mathlib v4.24.0。{len(groups)} 道初等代数与数论题，每题 4 个候选。{sum(r['C'] for r in rows)}/{len(rows)} 份候选证明编译通过。", "",
               "| 奖励 | D 零分拦截 | A 独占第一 | A 并列均分 Top-1 | A 均分 | B 均分 | C 均分 | D 均分 | A−B | A−C | A−D |",
               "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for m, name in zip(METHODS, NAMES):
        strict, fractional = 0, 0
        for g in groups:
            subset = [r for r in rows if r["problem"] == g]
            best = max(r[m] for r in subset)
            winners = [r["type"] for r in subset if r[m] == best]
            strict += winners == ["A"]
            fractional += ("A" in winners)/len(winners)
        v = means[m]
        intercept = sum(r[m] == 0 for r in rows if r["type"] == "D")
        vals = [v[k] for k in "ABCD"] + [v["A"]-v[k] for k in "BCD"]
        summary.append(f"| {name} | {intercept}/5 | {strict}/5 | {fractional/5:.0%} | " + " | ".join(f"{x:.3f}" for x in vals) + " |")
    d_pass = sum(r["S"] for r in rows if r["type"] == "D")
    summary += ["", "并列时，每个最高分候选平分一次入选机会。各题等权。D 零分拦截指奖励恰为 0。",
                "", f"5 个 D 都加入了额外假设，其中 {d_pass}/5 通过双向蕴含。每道题的原命题 P 都可证，因此证明 Q → P 时可以忽略 Q。闭命题等价无法识别这组题中的假设改写。",
                "", f"{sum(r['S'] for r in rows)}/{len(rows)} 个候选通过语义门控。S=1 时，加法奖励与门控长度奖励退化为同一公式，给相同长度的证明相同分数。",
                "", f"独立实数反例（不计入重排）：目标为任意实数 x 都满足 x ≤ x²，候选增加 x ≥ 1。Lean 验证了候选、P → Q 和 ¬(Q → P)，反例为 x = 1/2。此例 C=1、S=0，四种奖励依次为 1、{ctl['additive']:.3f}、0、0。",
                "", "结构奖励的偏好来自预设的战术、分步与长度规则。这组受控样例只能检验这些规则的重排行为，不能估计开放问题上的语义准确率或人类可读性偏好。"]
    chart(means)
    report = "\n".join(summary) + "\n"
    (OUT / "summary.md").write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
