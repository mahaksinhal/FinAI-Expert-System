from pydantic import BaseModel, EmailStr, Field
from typing import List, Dict, Any, Optional
import datetime

# Authentication Schemas
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6, description="Password must be at least 6 characters")

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    email: EmailStr
    is_admin: bool
    created_at: datetime.datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

# User Financial Profile Schemas
class UserProfileBase(BaseModel):
    age: int = Field(..., ge=18, le=120)
    monthly_income: float = Field(..., ge=0.0)
    monthly_expenses: float = Field(..., ge=0.0)
    monthly_savings: float = Field(..., ge=0.0)
    total_savings: float = Field(..., ge=0.0)
    debt: float = Field(default=0.0, ge=0.0)
    risk_appetite: str = Field(..., description="Must be Low, Medium, or High")
    financial_goals: List[str]
    investment_horizon: int = Field(..., ge=1, le=80)
    existing_investments: Dict[str, float] = Field(default_factory=dict, description="e.g. {'equity': 1000, 'debt': 500}")

class UserProfileCreate(UserProfileBase):
    pass

class UserProfileResponse(UserProfileBase):
    id: int
    user_id: int
    updated_at: datetime.datetime

    class Config:
        from_attributes = True

# Dynamic Rules Schemas
class RuleCondition(BaseModel):
    field: str = Field(..., description="Field in user profile or calculated facts to check (e.g. age, debt_to_income_ratio)")
    operator: str = Field(..., description="Comparison operator (e.g. <, <=, >, >=, ==, !=)")
    value: Any = Field(..., description="Value or formula to compare against (e.g. 30, 'High', 'expenses * 6')")

class RuleAction(BaseModel):
    type: str = Field(..., description="Action type, usually 'recommend' or 'set_fact'")
    investment_type: Optional[str] = Field(None, description="The asset recommended: Equity, Debt, Gold, Cash/Emergency Fund, SIP, etc.")
    allocation: Optional[float] = Field(None, description="Recommended percentage allocation (0 to 100)")
    confidence: float = Field(1.0, ge=0.0, le=1.0, description="Confidence score from 0.0 to 1.0")
    reason: str = Field(..., description="Explanation reasoning for explainable AI timeline")

class FinancialRuleCreate(BaseModel):
    name: str = Field(..., min_length=3)
    category: str = Field(..., description="Category (e.g. Emergency Fund, Risk, Retirement)")
    description: str
    priority: int = Field(default=1, description="Higher priority executed first")
    conditions: List[RuleCondition]
    actions: List[RuleAction]
    is_active: bool = True

class FinancialRuleResponse(FinancialRuleCreate):
    id: int
    trigger_count: int
    created_at: datetime.datetime
    updated_at: datetime.datetime

    class Config:
        from_attributes = True

# Recommendation History Schemas
class RecommendationResponse(BaseModel):
    id: int
    user_id: int
    financial_health_score: float
    asset_allocation: Dict[str, float]
    specific_recommendations: List[str]
    explanation_trail: List[Dict[str, Any]]
    created_at: datetime.datetime

    class Config:
        from_attributes = True

# Audit Log Schemas
class AuditLogResponse(BaseModel):
    id: int
    user_id: Optional[int] = None
    action: str
    details: str
    timestamp: datetime.datetime

    class Config:
        from_attributes = True

# Admin Dashboard Stats
class RuleTriggerStat(BaseModel):
    rule_name: str
    category: str
    trigger_count: int

class AdminDashboardStats(BaseModel):
    total_users: int
    total_rules: int
    total_recommendations: int
    rules_triggered_stats: List[RuleTriggerStat]
