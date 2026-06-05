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

# Test
cd web && npm run test
```

### Mobile (React Native + Expo)

```bash
cd mobile && npm start          # Expo dev server
cd mobile && npm run test       # Jest tests
npx eas build --profile production   # App store build
```

## Architecture

```
subsai/
├── backend/                    # Python FastAPI (port 8000)
│   ├── app/
│   │   ├── main.py             # 13 routers registered
│   │   ├── config.py           # Pydantic settings, env prefix SUBSAI_
│   │   ├── api/
│   │   │   ├── auth.py, deps.py
│   │   │   ├── subscriptions.py, bills.py, alerts.py   # Subscription core
│   │   │   ├── optimization.py, analytics.py, budget.py
│   │   │   ├── income.py, insurance.py, tax.py, skills.py  # Freelancer (from virtue)
│   │   │   └── push.py         # Push notification token registration
│   │   ├── core/               # database, security, middleware, limiter, logging
│   │   ├── models/__init__.py  # 15+ models
│   │   └── services/
│   │       ├── bill_parser.py, subscription_detector.py, alert_service.py
│   │       ├── income_classifier.py, income_ai.py, tax_estimator.py
│   │       ├── freelancer_tools.py, push_service.py
│   │       └── optimization_service.py, price_tracker.py
│   ├── tests/                  # pytest (191 tests)
│   ├── nginx/                  # Nginx config (reverse proxy + SSL)
│   ├── docker-compose.yml      # Development
│   ├── docker-compose.prod.yml # Production (api + db + redis + nginx + certbot)
│   ├── deploy.sh               # Automated production deploy
│   └── .env.example
├── web/                        # React 19 + Vite 8 + TS 6
│   ├── src/
│   │   ├── App.tsx             # Lazy-loaded routes + ErrorBoundary
│   │   ├── api.ts              # auth/subscriptions/bills/alerts/income/insurance/tax
│   │   ├── components/         # Layout, ErrorBoundary, Pagination, Skeleton, Toast
│   │   ├── pages/              # 13 pages (Dashboard, SubscriptionList, SubscriptionDetail, AlertCenter, OptimizationCenter, Income, Tax, Insurance, Settings, Login, NotFound, PrivacyPolicy, TermsOfService)
│   │   ├── __tests__/          # vitest (28 tests)
│   │   └── lib/sentry.ts       # Optional crash reporting
│   └── vitest.config.ts
├── mobile/                     # React Native + Expo (iOS + Android)
│   ├── App.tsx                 # Navigation + push notification handling
│   ├── src/
│   │   ├── screens/            # 9 screens
│   │   ├── components/         # ErrorBoundary, OfflineBanner
│   │   └── services/           # api, config, cache, notifications
│   ├── app.json                # Expo config (EAS build)
│   ├── eas.json                # Build profiles (dev/preview/production)
│   └── assets/                 # Icon + splash
└── _shared/                    # Shared library (i18n, regional, pagination, OAuth)
```

## Data Models (15+ tables)

**Subscription core:** User, BillConnection, Subscription, BillingHistory, OptimizationSuggestion, Alert, Budget, PushToken

**Freelancer finance (merged from virtue):** IncomeConnection, IncomeRecord, TaxRecord, SocialInsurance, InsuranceGap, SkillProfile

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
