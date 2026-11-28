# -*- coding: utf-8 -*-
"""한국은행 ECOS에서 직접 다운로드한 원본 CSV 2개를 재정제하는 독립 코드.
GitHub 노트북 실행에는 필요하지 않으며 원자료의 처리 경로를 검증하기 위해 제공합니다.
원본 CSV는 공개 묶음에 포함하지 않습니다.
"""
from pathlib import Path
import pandas as pd

폴더 = Path(__file__).resolve().parent
원자료_폴더 = 폴더 / "원자료_개인보관"
파일 = {
    "코스피_가격지수": "주식시장(일)_03101549.csv",
    "원달러_15시30분_종가": "원화의 대미달러, 원화의 대위안_대엔 환율_03101616.csv",
}

def 변환(이름, 파일명):
    표 = pd.read_csv(원자료_폴더 / 파일명, encoding="utf-8-sig")
    assert 표.shape == (1, 1685), f"원본 형식 불일치: {표.shape}"
    값 = 표.iloc[0, 4:]
    날짜 = pd.to_datetime(값.index, format="%Y/%m/%d")
    숫자 = pd.to_numeric(값.astype(str).str.replace(",", "", regex=False), errors="coerce")
    return pd.DataFrame({"날짜": 날짜, 이름: 숫자.to_numpy()})

코스피, 환율 = [변환(이름, 파일명) for 이름, 파일명 in 파일.items()]
결합 = (코스피.merge(환율, on="날짜", how="inner")
         .dropna().sort_values("날짜").reset_index(drop=True))
assert 결합.shape == (1675, 3)
결합["날짜"] = 결합["날짜"].dt.strftime("%Y-%m-%d")
결합.to_csv(폴더 / "분석자료_일별_원본재생성.csv", index=False, encoding="utf-8-sig")
print("원본 재정제 완료: 1,675행 / 3열")
