# 클라우드고객센터 관리 시스템

LG U+ 클라우드고객센터(Lite/Pro) 구독형 IPCC 제품의 고객관리 및 청약관리 시스템

기존 엑셀 기반(진행보고서 + 마스터파일) 수기 관리를 웹 기반 시스템으로 전환하는 프로젝트

---

## 프로젝트 구조

```
eicn-ccms/
├── docs/                          # 산출물
│   ├── 메뉴정의서_v1.md
│   ├── 기능정의서_v1.md
│   ├── DFD_v2.md
│   └── erd_cloudcontact_v2.xml
├── backend/                       # FastAPI 백엔드
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py               # FastAPI 앱 진입점
│   │   ├── config.py             # 환경설정
│   │   ├── database.py           # SQLAlchemy 설정
│   │   ├── models/               # 데이터 모델 (12개 테이블)
│   │   │   ├── customer.py
│   │   │   ├── subscription_task.py
│   │   │   ├── contact.py
│   │   │   ├── customer_contact_history.py
│   │   │   ├── product_category.py
│   │   │   ├── agency.py
│   │   │   ├── close_reason.py
│   │   │   ├── line.py
│   │   │   ├── pbx_set.py
│   │   │   ├── addon_master.py
│   │   │   └── monthly_report.py
│   │   └── routes/               # 7개 메뉴별 라우터
│   │       ├── dashboard.py      # 대시보드 (M-01)
│   │       ├── task.py           # Task 처리 (M-02)
│   │       ├── customer.py       # 고객사 관리 (M-03)
│   │       ├── line.py           # 회선 관리 (M-04)
│   │       ├── close.py          # 해지 관리 (M-05)
│   │       ├── statistics.py     # 통계 (M-06)
│   │       └── settings.py       # 설정 (M-07)
│   ├── main.py                   # 실행 진입점
│   ├── requirements.txt
│   └── .env.example
├── frontend/                      # React + Vite 프론트엔드
│   ├── src/
│   │   ├── main.jsx
│   │   ├── App.jsx               # 라우팅
│   │   ├── App.css
│   │   ├── index.css
│   │   ├── components/
│   │   │   ├── Layout.jsx        # 전체 레이아웃
│   │   │   ├── Layout.css
│   │   │   ├── Sidebar.jsx       # 7개 메뉴 사이드바
│   │   │   └── Sidebar.css
│   │   └── pages/                # 페이지 컴포넌트
│   │       ├── Dashboard.jsx
│   │       ├── Task/
│   │       │   ├── TaskList.jsx
│   │       │   └── TaskCreate.jsx
│   │       ├── Customer/
│   │       │   ├── CustomerList.jsx
│   │       │   └── CustomerDetail.jsx
│   │       ├── Line/
│   │       │   └── LineList.jsx
│   │       ├── Close/
│   │       │   └── CloseManagement.jsx
│   │       ├── Statistics/
│   │       │   └── Statistics.jsx
│   │       └── Settings/
│   │           └── Settings.jsx
│   ├── index.html
│   ├── vite.config.js
│   └── package.json
├── .gitignore
└── README.md
```

---

## 기술 스택

| 영역 | Phase 1 (현재) | Phase 4 (이후) |
|------|--------------|---------------|
| 프론트엔드 | React 18 + Vite | 동일 |
| 백엔드 | FastAPI | 동일 |
| ORM | SQLAlchemy 2.0 | 동일 |
| 데이터베이스 | SQLite | PostgreSQL |
| 배포 | Railway | Synology NAS Docker |

**환경변수로 DB 관리** → Phase 4 마이그레이션 시 코드 변경 없이 DB만 교체 가능

---

## 빠른 시작

### 백엔드 설정

```bash
cd backend

# 가상환경 생성 (선택)
python -m venv venv
source venv/bin/activate  # Mac/Linux

# 환경변수 설정
cp .env.example .env

# 의존성 설치
pip install -r requirements.txt

# 실행
python main.py
# 또는
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API 문서: http://localhost:8000/docs

### 프론트엔드 설정

```bash
cd frontend

# 의존성 설치
npm install

# 개발 서버 실행
npm run dev
# http://localhost:5173 에서 접속
```

---

## 데이터베이스 모델 (12개 테이블)

1. **customer** — 고객사 기본정보
2. **subscription_task** — 청약 작업 이력 (개통/추가/해지)
3. **contact** — 담당자 마스터
4. **customer_contact_history** — 담당자 변경 이력
5. **product_category** — 상품구분 마스터
6. **agency** — 대리점 마스터
7. **close_reason** — 해지사유 마스터
8. **line** — 070번호 회선정보
9. **pbx_set** — PBX세트 정보
10. **addon_master** — 부가상품 마스터
11. **monthly_report** — 월별 보고 이력

---

## 핵심 비즈니스 로직

### 실사용회선 계산
- **저장값 아님** — 집계값으로 동적 계산
- **계산식**: task_type이 개통/추가 → +line_count, 해지 → -line_count로 customer_id 단위 합산

### 해지 처리
- 해지도 새 task row로 생성 (기존 엑셀은 덮어쓰기 방식)
- 이력 관리로 추적 가능

### 담당자 이력 관리
- `customer_contact_history` 테이블에 started_at / ended_at 기록
- ended_at IS NULL = 현재 담당자

### 개인정보 삭제 정책
- 전체해지 + 1개월 경과 → data_deleted = true로 처리
- 자동 추출 기능 제공

---

## 7개 메뉴 구조 (메뉴정의서 준수)

| 메뉴 ID | 메뉴명 | 주요 기능 |
|--------|--------|---------|
| M-01 | 대시보드 | 현황 요약, 미완료 task 알림, PBX 사용률 |
| M-02 | Task 처리 | Task 목록, 신규 등록 (5-step 마법사), 상세/수정 |
| M-03 | 고객사 관리 | 목록, 상세, 등록/수정 (담당자 이력 관리) |
| M-04 | 회선 관리 | 목록, 상세, PBX세트 현황, 내선번호 조회 |
| M-05 | 해지 관리 | 해지 고객 목록, 개인정보 삭제 관리 |
| M-06 | 통계 | Summary, 월별 추이, 상품분포, 업종분포, 영업랭킹, 보고서 Export |
| M-07 | 설정 | 상품구분, 해지사유, 부가상품, 대리점, 담당자, PBX세트, 계정 관리 |

---

## API 엔드포인트 구조

```
GET/POST /api/dashboard/        # 대시보드
GET/POST /api/tasks/            # Task
GET/POST /api/customers/        # 고객사
GET/POST /api/lines/            # 회선
GET/POST /api/close/            # 해지
GET/POST /api/statistics/       # 통계
GET/POST /api/settings/         # 설정
```

---

## 주요 설계 결정사항

- ✅ **인증**: 로그인 없음 (비인증 공개 접근)
- ✅ **DB URL 환경변수 관리**: `DATABASE_URL` 으로 SQLite ↔ PostgreSQL 전환 가능
- ✅ **이력 관리**: subscription_task와 customer_contact_history로 모든 변경 추적
- ✅ **마스터 데이터**: product_category, agency, close_reason 등은 soft-delete (is_active=false)

---

## 문서 참조

- 📋 `/docs/메뉴정의서_v1.md` — 전체 메뉴 및 권한 정의
- 🔧 `/docs/기능정의서_v1.md` — 기능별 입력/처리/출력 정의 (SQL 포함)
- 📊 `/docs/DFD_v2.md` — 데이터 흐름도 (Level 0/1/2)
- 🗄️ `/docs/erd_cloudcontact_v2.xml` — ERD (draw.io)

---

## 다음 단계

1. ✅ **Phase 1: 기본 구조 완성** (현재)
   - SQLAlchemy 모델 정의
   - FastAPI 라우터 골조
   - React 페이지 레이아웃

2. 🔄 **Phase 2: 핵심 기능 구현**
   - Task 등록 마법사 (5-step)
   - 고객사 관리 (담당자 이력)
   - 실사용회선 집계 로직

3. 📈 **Phase 3: 통계 및 보고서**
   - 월별 현황 집계
   - Export (PDF/Excel)

4. 🐳 **Phase 4: PostgreSQL 마이그레이션**
   - Synology NAS Docker 배포

---

## 라이선스

EICN 내부 사용
