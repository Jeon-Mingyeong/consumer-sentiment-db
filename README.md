# Consumer Sentiment & Retail Sales Analysis

## 프로젝트 소개

한국의 소비자심리지수(CCSI)가 실제 소매판매 변화를 선행하는지 분석하는 시계열 데이터 프로젝트입니다.

공식 경제통계를 PostgreSQL 데이터베이스에 구축하고, SQL 및 Python을 활용하여 데이터를 정제·통합·분석하는 과정을 기록합니다.

## 연구 질문

**소비자심리의 변화는 실제 소매판매 변화보다 먼저 나타나는가?**

- 소비심리와 소매판매의 시계열 패턴 비교
- 소비심리 변화의 선행 시차 분석
- 소비자물가, 금리, 실업률을 고려한 관계 분석

## 사용 기술

- Database: PostgreSQL
- SQL Client: DBeaver
- Programming: Python, SQL
- Editor: VSCode
- Version Control: Git, GitHub

## 데이터 출처

| 데이터 | 출처 |
|---|---|
| 소비자동향조사 | 한국은행 ECOS |
| 소매판매액지수 | 국가데이터처 |
| 소비자물가지수 | KOSIS |
| 예금은행 가계대출금리 | 한국은행 ECOS |
| 성·연령별 실업률 | KOSIS |

## 프로젝트 진행 상황

- [O] PostgreSQL 데이터베이스 생성
- [O] 데이터 테이블 생성 및 설계
- [ ] Excel 데이터 전처리
- [O] PostgreSQL 데이터 적재
- [ ] 데이터 무결성 검증
- [ ] SQL EDA
- [ ] 시계열 분석 및 시각화
- [ ] 최종 결과 해석

## 학습 기록

### Day 01. PostgreSQL 데이터베이스 설계

**학습 목표**

- Database와 Table의 차이 이해
- CREATE DATABASE / CREATE TABLE 사용
- PRIMARY KEY와 FOREIGN KEY 이해
- DATE, NUMERIC, VARCHAR 자료형 이해

**진행 내용**

실습 완료 후 작성 예정

**오류 및 해결 과정**

실습 중 발생한 오류와 해결 방법 기록 예정

**새롭게 배운 점**

실습 완료 후 작성 예정

## 다음 단계

Python pandas를 활용하여 수집한 Excel 파일을 전처리하고 PostgreSQL 테이블에 적재합니다.