import pytest
import json
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.models import UserProfile, FinancialRule
from app.engine.inference import safe_eval, evaluate_condition, ForwardChainingEngine
from app.engine.scoring import calculate_financial_health_score

# 1. Test AST Safe Evaluator
def test_safe_eval():
    variables = {"age": 25, "income": 5000, "expenses": 3000, "savings": 18000}
    
    # Mathematical computations
    assert safe_eval("expenses * 6", variables) == 18000
    assert safe_eval("income - expenses", variables) == 2000
    
    # Comparisons
    assert safe_eval("age < 30", variables) is True
    assert safe_eval("savings >= expenses * 6", variables) is True
    assert safe_eval("income > 10000", variables) is False
    
    # String comparisons
    str_vars = {"risk": "high"}
    assert safe_eval("risk == 'high'", str_vars) is True
    assert safe_eval("risk != 'low'", str_vars) is True

# 2. Test Single Condition Evaluator
def test_evaluate_condition():
    facts = {
        "age": 28,
        "risk_appetite": "high",
        "emergency_fund_months": 4.5,
        "expenses": 2000
    }
    
    # Number check
    c1 = {"field": "age", "operator": "<", "value": 30}
    assert evaluate_condition(c1, facts) is True
    
    # String check
    c2 = {"field": "risk_appetite", "operator": "==", "value": "High"}
    assert evaluate_condition(c2, facts) is True
    
    # Math formula evaluation
    c3 = {"field": "emergency_fund_months", "operator": "<", "value": 6}
    assert evaluate_condition(c3, facts) is True

# 3. Test Financial Health Score calculation
def test_financial_health_scoring():
    # Healthy profile: 6 months emergency fund, low debt, high savings rate
    score_good = calculate_financial_health_score(
        monthly_income=10000.0,
        monthly_expenses=4000.0,
        monthly_savings=3000.0,
        total_savings=24000.0,
        debt=5000.0,
        existing_investments_total=12000.0
    )
    assert score_good >= 80.0
    
    # Unhealthy profile: low savings, high debt, zero investments
    score_bad = calculate_financial_health_score(
        monthly_income=5000.0,
        monthly_expenses=4500.0,
        monthly_savings=200.0,
        total_savings=500.0,
        debt=25000.0,
        existing_investments_total=0.0
    )
    assert score_bad < 50.0

# 4. Test Forward Chaining Inference & Conflict Resolution
def test_rules_inference_engine():
    # Setup isolated SQLite In-Memory Database for testing DB relations
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    
    try:
        # Seed rules directly into memory DB
        r1 = FinancialRule(
            name="Aggressive Risk Allocation",
            category="Risk",
            description="High risk equity mapping",
            priority=70,
            conditions=json.dumps([{"field": "risk_appetite", "operator": "==", "value": "High"}]),
            actions=json.dumps([
                {"type": "recommend", "investment_type": "Equity", "allocation": 80.0, "confidence": 1.0, "reason": "Aggressive equity target"},
                {"type": "recommend", "investment_type": "Debt", "allocation": 20.0, "confidence": 1.0, "reason": "Aggressive debt target"}
            ])
        )
        
        r2 = FinancialRule(
            name="Senior Conservative Adjustment",
            category="Age",
            description="Shift for age > 50",
            priority=75,
            conditions=json.dumps([{"field": "age", "operator": ">", "value": 50}]),
            actions=json.dumps([
                {"type": "recommend", "investment_type": "Equity", "allocation": 30.0, "confidence": 1.0, "reason": "Conservative equity target"},
                {"type": "recommend", "investment_type": "Debt", "allocation": 70.0, "confidence": 1.0, "reason": "Conservative debt target"}
            ])
        )
        
        db.add(r1)
        db.add(r2)
        db.commit()
        
        # Test Case A: Young, High-Risk (Matches Rule 1 only)
        profile_young = UserProfile(
            age=25,
            monthly_income=6000.0,
            monthly_expenses=3000.0,
            monthly_savings=2000.0,
            total_savings=18000.0,
            debt=1000.0,
            risk_appetite="High",
            financial_goals=json.dumps(["Wealth"]),
            investment_horizon=15,
            existing_investments=json.dumps({"equity": 2000.0})
        )
        
        engine_runner = ForwardChainingEngine(db)
        alloc, recs, trail, score = engine_runner.run_inference(profile_young)
        
        # Rule 1 should trigger, allocating 80% Equity, 20% Debt
        assert alloc["Equity"] == 80.0
        assert alloc["Debt"] == 20.0
        assert len(trail) == 1
        assert trail[0]["rule_name"] == "Aggressive Risk Allocation"
        
        # Test Case B: 55-year-old, High-Risk (Matches Rule 1 and Rule 2)
        # Conflicting recommendations will blend!
        # Rule 2 (Priority 75) will vote: Equity=30, Debt=70 (Weight = 75)
        # Rule 1 (Priority 70) will vote: Equity=80, Debt=20 (Weight = 70)
        # Equity blend = (30 * 75 + 80 * 70) / (75 + 70) = (2250 + 5600) / 145 = 7850 / 145 = 54.1%
        profile_senior = UserProfile(
            age=55,
            monthly_income=8000.0,
            monthly_expenses=4000.0,
            monthly_savings=2500.0,
            total_savings=30000.0,
            debt=2000.0,
            risk_appetite="High",
            financial_goals=json.dumps(["Retirement"]),
            investment_horizon=5,
            existing_investments=json.dumps({"equity": 25000.0})
        )
        
        alloc_senior, _, trail_senior, _ = engine_runner.run_inference(profile_senior)
        
        # Both rules should trigger
        assert len(trail_senior) == 2
        # Blended allocation should be between 30% and 80% (around 54% due to weighted resolution)
        assert 50.0 <= alloc_senior["Equity"] <= 58.0
        assert 40.0 <= alloc_senior["Debt"] <= 48.0
        
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

# 5. Test Hyper-Personalized Advice Interpolation
def test_hyper_personalized_interpolation():
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    
    try:
        r1 = FinancialRule(
            name="Emergency Fund Check",
            category="Emergency",
            description="Checks emergency reserves",
            priority=100,
            conditions=json.dumps([{"field": "emergency_fund_months", "operator": "<", "value": 6}]),
            actions=json.dumps([
                {
                    "type": "recommend",
                    "investment_type": "Emergency Fund Suggestion",
                    "allocation": 20.0,
                    "confidence": 1.0,
                    "reason": "Needs emergency fund months {emergency_fund_months} with savings rate {savings_rate} and total investments {existing_investments_total}. Deficit is {emergency_deficit}."
                }
            ])
        )
        db.add(r1)
        db.commit()
        
        profile = UserProfile(
            age=30,
            monthly_income=10000.0,
            monthly_expenses=5000.0,
            monthly_savings=2000.0,
            total_savings=15000.0,
            debt=0.0,
            risk_appetite="Medium",
            financial_goals=json.dumps(["Retirement"]),
            investment_horizon=10,
            existing_investments=json.dumps({"equity": 10000.0, "debt": 5000.0})
        )
        
        engine_runner = ForwardChainingEngine(db)
        alloc, recs, trail, score = engine_runner.run_inference(profile)
        
        # Verify recommendation has been correctly interpolated
        assert len(recs) == 1
        expected_reason = "Needs emergency fund months 3.0 with savings rate 20.0% and total investments ₹15,000. Deficit is ₹15,000."
        assert recs[0] == expected_reason
        
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

