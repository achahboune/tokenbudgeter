# Token Budget Manager

TokenBudgeter is a **token budget manager** that tracks and optimizes OpenAI token consumption in your applications. It automatically enforces limits, sends proactive budget alerts, and integrates smoothly into product‑team workflows, helping SaaS startups and product managers keep AI expenses under control.

## Problem

LLM‑powered features can quickly drive up OpenAI token usage, leading to unexpected costs and billing surprises. Teams often lack real‑time visibility into token consumption, and existing tools do not adjust limits based on actual budget constraints or provide integrated alerts that fit product development pipelines.

## Solution

TokenBudgeter fills that gap by continuously monitoring API usage, automatically throttling requests when a predefined budget threshold is reached, and delivering clear alerts to the team. The system lets you set dynamic token limits that adapt to your current budget, ensuring predictable spend while maintaining a seamless user experience.

## Who is it for

- Product managers overseeing AI‑enabled SaaS products  
- Startup engineering teams that need reliable **LLM cost control**  
- Developers looking for **API usage monitoring** and **budget alerts**  
- Anyone responsible for **AI expense tracking** in a fast‑moving product environment  

## Features

- **Real‑time token consumption dashboard** – visualise daily and cumulative usage.  
- **Automatic token throttling** – stop or delay requests once the budget limit is hit.  
- **Customizable budget alerts** – Slack, email, or webhook notifications when consumption approaches thresholds.  
- **Dynamic limit adjustment** – limits automatically recalibrate based on remaining budget and forecasted usage.  
- **Usage analytics** – breakdowns by endpoint, model, and user segment.  
- **Simple integration** – drop‑in middleware for FastAPI, Flask, or any HTTP client.  
- **Docker support** – run the service locally or in production with a single command.  

## Use cases

1. **SaaS product launch** – set a monthly token budget for a new feature, automatically prevent overspend, and receive alerts before the limit is reached.  
2. **Feature flag testing** – enable a beta LLM feature for a subset of users, monitor token consumption, and adjust limits on the fly based on early cost data.  
3. **Enterprise cost governance** – integrate budget alerts into existing incident‑response pipelines to keep finance and engineering teams aligned.  
4. **Developer sandbox** – give internal developers a token quota that resets daily, ensuring fair usage while tracking experimentation costs.  

## Installation and configuration

```bash
pip install -r requirements.txt
uvicorn app:app --reload
```

**Docker**

```bash
docker build -t app .
docker run -p 8000:8000 app
```

The service exposes two endpoints:

- `GET /health` – health check for uptime monitoring.  
- `GET /demo` – a simple demo that returns the current token usage and remaining budget.  

Configuration is done via a `config.yaml` file where you define:

- `budget_limit` – total tokens allowed per period.  
- `alert_thresholds` – percentages (e.g., 80, 95) that trigger notifications.  
- `notification_channels` – webhook URLs, email settings, etc.  

## Usage examples

```python
import requests

# Check health
resp = requests.get("http://localhost:8000/health")
print(resp.json())  # {"status":"ok"}

# Query demo endpoint
resp = requests.get("http://localhost:8000/demo")
data = resp.json()
print(f"Used: {data['used_tokens']} / {data['budget_limit']} tokens")
```

Integrate the middleware into a FastAPI app:

```python
from fastapi import FastAPI, Request
from tokenbudgeter import TokenBudgetMiddleware

app = FastAPI()
app.add_middleware(TokenBudgetMiddleware, config_path="config.yaml")

@app.get("/generate")
async def generate(request: Request):
    # Your OpenAI call here; the middleware will enforce limits
    return {"message": "LLM response"}
```

## Limitations

- Currently supports only OpenAI‑compatible token counting; other providers require custom adapters.  
- Alert delivery depends on the reliability of external webhook or email services.  
- Forecasting is based on linear extrapolation; sudden usage spikes may temporarily exceed limits before throttling takes effect.  

## Next steps

- Add support for multi‑model budgeting (e.g., GPT‑4 vs. GPT‑3.5).  
- Provide a UI plug‑in for popular product analytics dashboards.  
- Extend notification options to include SMS and Microsoft Teams.
