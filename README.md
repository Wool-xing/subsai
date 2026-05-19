# SubsAI - Subscription Manager / SubsAI 订阅管家

AI-powered subscription management. Import bills, detect subscriptions, get optimization suggestions and renewal alerts.

AI驱动个人订阅管理。账单导入、订阅检测、优化建议、到期提醒。

## Features / 功能

- Multi-source bill import (Alipay, WeChat, bank CSV)
- AI bill parsing with LLM
- Subscription detection & tracking
- Price monitoring & market comparison
- Smart alerts (trial ending, price change, unused)
- Budget planner
- Spending analytics & trends
- Mobile app (React Native)

- 多源账单导入
- AI智能账单解析
- 订阅自动检测与追踪
- 价格监控与市场比价
- 智能提醒（试用到期、价格变动、闲置检测）
- 预算规划
- 消费分析与趋势
- 移动端App（React Native）

## Tech Stack

- **Backend:** Python FastAPI + SQLAlchemy 2.0 (async) + PostgreSQL
- **Frontend:** React 19 + TypeScript + TailwindCSS + Vite + PWA
- **Auth:** JWT (HS256) + bcrypt + refresh token rotation
- **Rate Limiting:** slowapi (60 req/min global, 10/min auth)
- **AI:** DashScope (qwen-plus) - configurable via DASHSCOPE_MODEL env

## Quick Start

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env  # edit with your settings
uvicorn app.main:app --port 8000 --reload
```

API docs: http://localhost:8000/docs (development mode)

```bash
cd web
npm install
npm run dev
```

## Production

```bash
docker compose -f docker-compose.prod.yml up -d
# PostgreSQL + Redis + Nginx with SSL
```

Set all SECRET_KEY and DATABASE_URL env vars before starting.

## Tests

```bash
cd backend
python -m pytest tests/ -v
```

## License

MIT
