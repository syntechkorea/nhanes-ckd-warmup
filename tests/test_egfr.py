#
# NHANES 기반 만성콩팥병(CKD) 생존분석 포트폴리오 워밍업
# 기능 : compute_egfr 함수 정상 범위 및 단조 감소 단위 테스트
#
# 작성일 : 2026-12-22
# 작성자 : 구태우
#
# 변경일 :
#

import pandas as pd
from nhanes_warmup.egfr import compute_egfr

def test_normal_male_egfr_range():
    # 정상 성인 남성 (크레아티닌 0.9, 40세) -> eGFR은 90~120 사이여야 함
    result = compute_egfr(
        scr=pd.Series([0.9]),
        age=pd.Series([40.0]),
        is_female=pd.Series([False]),
    )
    assert 90.0 < result.iloc[0] < 120.0

def test_higher_creatinine_lower_egfr():
    # 크레아티닌이 높아지면 eGFR은 반드시 떨어져야 한다.
    result = compute_egfr(
        scr= pd.Series([0.8, 2.0]),
        age=pd.Series([50.0, 50.0]),
        is_female=pd.Series([True, True]),
    )
    assert result.iloc[0] > result.iloc[1]
