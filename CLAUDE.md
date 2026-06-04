# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

subsai (自由职业者财务OS) — 收入聚合 + 订阅管理 + 税务估算 + 保障缺口诊断。合并原 virtue 项目。帮自由职业者掌握每一分收入和支出，季度税预估，社保保障分析。

## Commands

### Backend (Python FastAPI)

```bash
# Dev server
cd backend && uvicorn app.main:app --reload --port 8000

# Run all tests
cd backend && python -m pytest -v

# Run single test file
cd backend && python -m pytest tests/test_bill_parser.py -v

# Docker (PostgreSQL + Redis + API)
cd backend && docker compose up -d

# Alembic migrations (after db is running)
cd backend && alembic upgrade head
cd backend && alembic revision --autogenerate -m "description"
```

### Frontend (React + Vite)

```bash
# Dev server (proxies /api → localhost:8000)
cd web && npm run dev

# Build
cd web && npm run build

# Lint
cd web && npm run lint
```

## Architecture

```
subsai/
├── backend/                    # Python FastAPI
│   ├── app/
│   │   ├── main.py             # FastAPI app + lifespan (create_all tables)
│   │   ├── config.py           # Pydantic settings, env prefix SUBSAI_
│   │   ├── api/                # Route handlers
│   │   │   ├── auth.py         # POST /auth/register, /auth/login
│   │   │   ├── subscriptions.py # CRUD /subscriptions/
│   │   │   ├── bills.py        # POST /bills/import, GET /bills/dashboard
│   │   │   ├── alerts.py       # GET /alerts/, PUT /alerts/:id/read
│   │   │   └── deps.py         # get_current_user (Bearer token → User)
│   │   ├── core/
│   │   │   ├── database.py     # AsyncSession + Base (DeclarativeBase)
│   │   │   └── security.py     # JWT + bcrypt
│   │   ├── models/__init__.py  # 6 SQLAlchemy models
│   │   └── services/
│   │       ├── bill_parser.py  # CSV parsers (Alipay/WeChat/Bank)
│   │       ├── subscription_detector.py # 4-step ML detection algorithm
│   │       └── alert_service.py # Trial/unused alert generation
│   ├── tests/                  # pytest (2 files, 11 tests)
│   ├── requirements.txt
│   └── docker-compose.yml      # api + PostgreSQL 16 + Redis 7
├── web/                        # React 19 + Vite 8 + TS 6
│   ├── src/
│   │   ├── App.tsx             # BrowserRouter + route guard (Private)
│   │   ├── api.ts              # Typed API client (auth/subscriptions/bills/alerts)
│   │   ├── components/Layout.tsx # Side nav + logout
│   │   └── pages/              # Page components
│   ├── vite.config.ts          # Proxy /api → :8000 + TailwindCSS plugin
│   └── package.json
└── PRD.md                      # (in ../ai-subscription-manager/PRD.md)
```

## Data Models

6 tables: **User** → BillConnection, Subscription → BillingHistory, OptimizationSuggestion, Alert

- **Subscription** is central: merchant_name, amount, billing_cycle (monthly/yearly/weekly/quarterly), next_billing_date, confidence (AI detection score 0-1)
- **BillConnection**: source_type (alipay/wechat/bank/manual), sync status
- **Alert**: alert_type (trial_ending/price_increase/unused/anomaly), is_read

## Tech Stack

| Layer | Choice |
|-------|--------|
| Backend | Python 3.12, FastAPI 0.115, SQLAlchemy 2.0 async |
| Database | PostgreSQL 16, asyncpg |
| Cache | Redis 7 |
| Auth | JWT (python-jose) + bcrypt (passlib) |
| AI/ML | Claude API + DashScope + custom detection algorithm |
| Frontend | React 19, TypeScript 6, TailwindCSS 4, Vite 8 |
| Charts | Recharts 3 |
| Routing | react-router-dom 7 |
| Deployment | Docker, Nginx, Aliyun ECS |
