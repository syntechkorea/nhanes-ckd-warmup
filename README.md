# NHANES CKD eGFR Warmup Pipeline

미국 CDC **NHANES 2017–2018** 공개 데이터를 활용해 성인(20세 이상) 대상 **CKD-EPI 2021 공식 기반 eGFR(추정사구체여과율)**을 산출하고, 기초 통계 요약·시각화·누수 없는 ML 분류 베이스라인·단위 테스트(`pytest`)까지 모듈화한 데이터 파이프라인 워밍업 프로젝트입니다.

---

## 1. 데이터 및 임상 정의

- **출처**: CDC NHANES 2017–2018 (`DEMO_J.xpt`, `BIOPRO_J.xpt`)
- **대상**: 만 20세 이상 성인 중 혈청 크레아티닌(`LBXSCR`) 결측치가 없는 **4,916명**
- **eGFR 공식**: **2021 CKD-EPI Creatinine (race-free)**
  $$\text{eGFR} = 142 \times \min\left(\frac{S_{cr}}{\kappa}, 1\right)^{\alpha} \times \max\left(\frac{S_{cr}}{\kappa}, 1\right)^{-1.200} \times 0.9938^{\text{Age}} \times (1.012 \text{ if Female else } 1.0)$$
  - 여성: $\kappa = 0.7,\ \alpha = -0.241$ / 남성: $\kappa = 0.9,\ \alpha = -0.302$
- **분류 기준 (워밍업)**: $\text{eGFR} < 60\ \text{mL/min/1.73m}^2$

---

## 2. 주요 결과

### 그룹별 기초 통계 (`outputs/ckd_summary.csv`)

| 그룹 (`is_ckd_egfr`) | 인원 (`count`) | 평균 나이 (`RIDAGEYR`) | 평균 혈청 크레아티닌 (`LBXSCR`) | 평균 eGFR |
|---|---:|---:|---:|---:|
| **Normal (`False`)** | 4,473명 (91.0%) | 49.59 ± 17.08세 | 0.83 ± 0.19 mg/dL | 97.72 ± 17.97 |
| **CKD (`True`)** | 443명 (9.0%) | 70.73 ± 10.43세 | 1.66 ± 1.25 mg/dL | 46.16 ± 12.53 |

### 연령별 eGFR & 혈청 크레아티닌 분포

![Age vs eGFR and Serum Creatinine Distribution](outputs/round3_egfr_overview.png)

### 베이스라인 분류 모델 (`notebooks/01_nhanes_warmup.ipynb`)
- 타겟 누수 방지를 위해 계산 원재료(`LBXSCR`, `egfr`)를 제외하고 **`RIDAGEYR`, `is_female`**만 입력으로 사용
- `Pipeline(StandardScaler + LogisticRegression(class_weight="balanced"))`
  - **Test ROC-AUC**: `0.870`
  - **CKD Recall**: `0.90` / **Precision**: `0.26`
  - **`RIDAGEYR` Odds Ratio**: `5.504` (표준화 1 SD 증가당)

---

## 3. 프로젝트 구조

```text
nhanes_warmup/
├── main.py                          # 원클릭 실행 파이프라인 (요약표 CSV 저장)
├── pyproject.toml                   # uv 기반 의존성 관리 (Python 3.12)
├── notebooks/
│   └── 01_nhanes_warmup.ipynb       # 탐색, 다운로드 검증, 시각화, ML 베이스라인
├── src/
│   └── nhanes_warmup/
│       ├── __init__.py
│       └── egfr.py                  # CKD-EPI 2021 eGFR 계산 모듈
├── tests/
│   └── test_egfr.py                 # 정상 범위 및 단조 감소 단위 테스트
└── outputs/
    ├── ckd_summary.csv
    └── round3_egfr_overview.png
```

---

## 4. 실행 방법

```bash
# 1) 환경 동기화
uv sync

# 2) 단위 테스트 실행
uv run pytest -v

# 3) 파이프라인 실행 (data/raw/DEMO_J.xpt, BIOPRO_J.xpt 필요 — 노트북 1~4셀에서 자동 다운로드)
uv run python main.py
```
