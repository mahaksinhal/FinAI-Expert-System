import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    profile = relationship("UserProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    recommendations = relationship("RecommendationHistory", back_populates="user", cascade="all, delete-orphan")

class UserProfile(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    age = Column(Integer, nullable=False)
    monthly_income = Column(Float, nullable=False)
    monthly_expenses = Column(Float, nullable=False)
    monthly_savings = Column(Float, nullable=False)
    total_savings = Column(Float, nullable=False)
    debt = Column(Float, default=0.0)
    risk_appetite = Column(String, nullable=False) # "Low", "Medium", "High"
    financial_goals = Column(Text, nullable=False) # JSON-serialized list of goals: ["Retirement", "Buying a Home"]
    investment_horizon = Column(Integer, nullable=False) # in years
    existing_investments = Column(Text, nullable=False) # JSON-serialized dict: {"equity": 0, "debt": 0, "gold": 0}
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    user = relationship("User", back_populates="profile")

class FinancialRule(Base):
    __tablename__ = "financial_rules"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    category = Column(String, nullable=False) # "Emergency Fund", "Debt-to-Income", "Savings Behavior", "Retirement", "Risk Appetite", "Diversification"
    description = Column(Text, nullable=False)
    priority = Column(Integer, default=1)
    conditions = Column(Text, nullable=False) # JSON string of conditions list
    actions = Column(Text, nullable=False) # JSON string of actions list
    is_active = Column(Boolean, default=True)
    trigger_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

class RecommendationHistory(Base):
    __tablename__ = "recommendation_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    financial_health_score = Column(Float, nullable=False)
    asset_allocation = Column(Text, nullable=False) # JSON string: {"equity": 40, "debt": 30, "gold": 15, "cash": 15}
    specific_recommendations = Column(Text, nullable=False) # JSON string list: ["Build emergency fund", ...]
    explanation_trail = Column(Text, nullable=False) # JSON string list of rule execution logs
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="recommendations")

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=True) # ID of admin or user performing action
    action = Column(String, nullable=False) # "CREATE_RULE", "UPDATE_RULE", "DELETE_RULE", "RUN_INFERENCE"
    details = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
