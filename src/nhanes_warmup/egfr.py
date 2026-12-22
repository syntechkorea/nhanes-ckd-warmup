#
# NHANES 기반 만성콩팥병(CKD) 생존분석 포트폴리오 워밍업
# 기능 : CKD-EPI 2021 공식 기반 추정사구체여과율(eGFR) 계산 모듈
#
# 작성일 : 2026-12-22
# 작성자 : 구태우
#
# 변경일 :
#
import numpy as np
import pandas as pd

def compute_egfr(
        scr: pd.Series,
        age: pd.Series,
        is_female: pd.Series,
) -> pd.Series :
    """CKD-EPI 2021 공식으로 eGFR(mL/min/1,73m²)을 계산"""
    kappa = np.where(is_female, 0.7, 0.9)
    alpha = np.where(is_female, -0.241, -0.302)
    sex_factor= np.where(is_female, 1.012, 1.0)

    ratio = scr / kappa
    return (
        142.0
        * np. minimum(ratio, 1.0) ** alpha
        * np.maximum(ratio, 1.0) ** (-1.200)
        * (0.9938 ** age)
        * sex_factor
    )