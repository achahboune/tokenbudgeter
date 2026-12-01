from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, validator
from typing import Dict
from datetime import datetime, timedelta

app = FastAPI(title="TokenBudgeter API", version="0.1.0")


@app.get("/health")
def health_check():
    """Simple health endpoint."""
    return {"status": "ok", "timestamp": datetime.utcnow().isoformat() + "Z"}


class TokenRequest(BaseModel):
    """Request payload for a token consumption check."""
    user_id: str = Field(..., description="Identifier of the user or client")
    tokens_requested: int = Field(..., gt=0, description="Number of tokens the operation wants to consume")
    budget_name: str = Field(..., description="Name of the token budget to apply")

    @validator("tokens_requested")
    def positive_tokens(cls, v):
        if v <= 0:
            raise ValueError("tokens_requested must be positive")
        return v


class TokenResponse(BaseModel):
    allowed: bool
    remaining_budget: int
    reset_at: datetime
    message: str = ""


# In‑memory store for demo purposes
class Budget:
    def __init__(self, limit: int, period_seconds: int):
        self.limit = limit
        self.period = timedelta(seconds=period_seconds)
        self.used = 0
        self.window_start = datetime.utcnow()

    def reset_if_needed(self):
        now = datetime.utcnow()
        if now - self.window_start >= self.period:
            self.used = 0
            self.window_start = now

    def can_consume(self, amount: int) -> bool:
        self.reset_if_needed()
        return self.used + amount <= self.limit

    def consume(self, amount: int):
        self.reset_if_needed()
        if not self.can_consume(amount):
            raise ValueError("Budget exceeded")
        self.used += amount

    def remaining(self) -> int:
        self.reset_if_needed()
        return max(self.limit - self.used, 0)

    def reset_time(self) -> datetime:
        return self.window_start + self.period


# Example budgets (could be loaded from a DB in a real app)
budgets: Dict[str, Budget] = {
    "default": Budget(limit=100_000, period_seconds=86_400),  # 100k tokens per day
    "premium": Budget(limit=1_000_000, period_seconds=86_400),  # 1M tokens per day
}


@app.post("/token/check", response_model=TokenResponse)
def check_token_budget(req: TokenRequest):
    """
    Demo endpoint that checks whether a token request fits within the defined budget.
    If allowed, the request is recorded (consumed) and the remaining budget is returned.
    """
    budget = budgets.get(req.budget_name)
    if not budget:
        raise HTTPException(status_code=404, detail=f"Budget '{req.budget_name}' not found")

    try:
        if budget.can_consume(req.tokens_requested):
            budget.consume(req.tokens_requested)
            return TokenResponse(
                allowed=True,
                remaining_budget=budget.remaining(),
                reset_at=budget.reset_time(),
                message="Tokens consumed successfully."
            )
        else:
            return TokenResponse(
                allowed=False,
                remaining_budget=budget.remaining(),
                reset_at=budget.reset_time(),
                message="Token request exceeds remaining budget."
            )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
