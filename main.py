#
# NHANES 기반 만성콩팥병(CKD) 생존분석 포트폴리오 워밍업
# 기능 : NHANES 2017-2018 데이터 병합, eGFR 계산 및 CKD 요약표 생성 파이프라인
#
# 작성일 : 2026-12-22
# 작성자 : 구태우
#
# 변경일 :
#

from pathlib import Path
import pandas as pd
from nhanes_warmup.egfr import compute_egfr

def run() -> None:
    raw = Path("data/raw")
    demo = pd.read_sas(raw / "DEMO_J.xpt", format="xport")[["SEQN", "RIDAGEYR", "RIAGENDR"]]
    biopro = pd.read_sas(raw / "BIOPRO_J.xpt", format="xport")[["SEQN", "LBXSCR"]]

    df = (
        demo.merge(biopro, on="SEQN", how="inner")
        .dropna(subset=["LBXSCR"])
        .query("RIDAGEYR >= 20")
        .copy()
    )
    df["is_female"] = df["RIAGENDR"] == 2
    df["egfr"] = compute_egfr(df["LBXSCR"], df["RIDAGEYR"], df["is_female"])
    df["is_ckd_egfr"] = df["egfr"] < 60

    summary = (
        df.groupby("is_ckd_egfr")[["RIDAGEYR", "LBXSCR", "egfr"]]
        .agg(["count", "mean", "std"])
        .round(2)
    )
    Path("outputs").mkdir(exist_ok=True)
    summary.to_csv("outputs/ckd_summary.csv")
    print(summary)
    print("\n저장 완료: outputs/ckd_summary.csv")

if __name__ == "__main__":
    run()