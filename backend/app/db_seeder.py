import json
from sqlalchemy.orm import Session
from app.models import User, FinancialRule, AuditLog
from app.auth import get_password_hash

def seed_database(db: Session):
    """
    Seeds default administrative user and standard financial rules optimized for the Indian market
    with dynamic, hyper-personalized interpolation templates.
    Runs idempotently (doesn't insert duplicate records).
    """
    # 1. Seed Default Admin User
    admin_email = "admin@finai.com"
    admin_user = db.query(User).filter(User.email == admin_email).first()
    
    if not admin_user:
        hashed_password = get_password_hash("AdminPass123!")
        admin_user = User(
            email=admin_email,
            hashed_password=hashed_password,
            is_admin=True
        )
        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)
        
        # Add seed audit log
        audit = AuditLog(
            user_id=None,
            action="SEED_DB",
            details="Successfully seeded administrative user: admin@finai.com"
        )
        db.add(audit)
        db.commit()
        
    # 2. Seed Default Indian Financial Rules
    default_rules = [
        {
            "name": "Indian Emergency Buffer Alert",
            "category": "Emergency Fund",
            "description": "Triggers when liquid savings cover less than 6 months of monthly living expenses in India.",
            "priority": 90,
            "conditions": [
                {"field": "emergency_fund_months", "operator": "<", "value": 6}
            ],
            "actions": [
                {
                    "type": "recommend",
                    "investment_type": "Emergency Fund Suggestion",
                    "allocation": 0.0,
                    "confidence": 0.95,
                    "reason": "Your liquid savings cover less than 6 months of living expenses. Your monthly expenses are {expenses}, meaning you need at least {emergency_target} for a robust cushion. Since your current savings are {savings}, we recommend adding {emergency_deficit} in an RBI-regulated bank Fixed Deposit (FD) immediately to complete your safety net (insured up to ₹5 Lakh by DICGC)."
                },
                {
                    "type": "set_fact",
                    "fact_name": "has_adequate_emergency_fund",
                    "value": False
                }
            ]
        },
        {
            "name": "Adequate Emergency Cushion",
            "category": "Emergency Fund",
            "description": "Triggers when liquid savings cover 6 or more months of monthly expenses.",
            "priority": 80,
            "conditions": [
                {"field": "emergency_fund_months", "operator": ">=", "value": 6}
            ],
            "actions": [
                {
                    "type": "set_fact",
                    "fact_name": "has_adequate_emergency_fund",
                    "value": True
                },
                {
                    "type": "recommend",
                    "investment_type": "Emergency Fund Status",
                    "allocation": 0.0,
                    "confidence": 1.0,
                    "reason": "Excellent cushion! Your liquid reserves of {savings} cover {emergency_fund_months} months of expenses. With your safety net fully secured in DICGC-insured FDs, you are fully cleared to allocate surplus cash flow to long-term wealth generators."
                }
            ]
        },
        {
            "name": "High-Interest Indian Debt Alert",
            "category": "Debt",
            "description": "Triggers when estimated monthly debt payments exceed 30% of monthly income.",
            "priority": 85,
            "conditions": [
                {"field": "debt_to_income_ratio", "operator": ">", "value": 0.3}
            ],
            "actions": [
                {
                    "type": "set_fact",
                    "fact_name": "has_high_debt",
                    "value": True
                },
                {
                    "type": "recommend",
                    "investment_type": "Debt Payoff Strategy",
                    "allocation": 0.0,
                    "confidence": 0.95,
                    "reason": "Your debt-to-income ratio exceeds 30%. With outstanding debt at {debt}, your estimated monthly EMI is {emi} ({dti}% DTI ratio). Given that Indian credit card debt often costs 15-40% p.a., we highly recommend pausing new mutual funds and allocating your {monthly_savings} savings surplus to clear this loan immediately."
                }
            ]
        },
        {
            "name": "Section 80C Tax-Saving Allocation",
            "category": "Savings Behavior",
            "description": "Recommends tax-saving assets (ELSS or PPF) when tax-saving is a goal under the Income Tax Act.",
            "priority": 82,
            "conditions": [
                {"field": "risk_appetite", "operator": "==", "value": "Medium"}
            ],
            "actions": [
                {
                    "type": "recommend",
                    "investment_type": "Tax Saving ELSS Suggestion",
                    "allocation": 0.0,
                    "confidence": 0.9,
                    "reason": "Optimize your taxes under Section 80C! With a monthly savings of {monthly_savings}, we recommend starting a monthly SIP of ₹12,500/month (or your full {monthly_savings} surplus) in SEBI-registered ELSS (Equity Linked Savings Schemes) mutual funds to comfortably claim the maximum ₹1.5 Lakh yearly deduction."
                }
            ]
        },
        {
            "name": "Sovereign Gold Bonds (SGB) Optimization",
            "category": "Risk Appetite",
            "description": "Directs gold asset target to RBI Sovereign Gold Bonds (SGB) for tax-free capital gains.",
            "priority": 72,
            "conditions": [
                {"field": "horizon", "operator": ">=", "value": 5}
            ],
            "actions": [
                {
                    "type": "recommend",
                    "investment_type": "Gold",
                    "allocation": 10.0,
                    "confidence": 0.95,
                    "reason": "For gold allocations, avoid physical or digital gold due to high GST and storage costs. Since your horizon is {horizon} years, allocate your gold targets to RBI-issued Sovereign Gold Bonds (SGB) to capture a guaranteed 2.5% p.a. interest plus complete capital gains tax exemption on redemption."
                }
            ]
        },
        {
            "name": "National Pension System (NPS) Retirement Boost",
            "category": "Savings Behavior",
            "description": "Recommends NPS retirement schemes for additional tax deductions.",
            "priority": 78,
            "conditions": [
                {"field": "age", "operator": "<", "value": 50},
                {"field": "horizon", "operator": ">=", "value": 10}
            ],
            "actions": [
                {
                    "type": "recommend",
                    "investment_type": "NPS Retirement Suggestion",
                    "allocation": 0.0,
                    "confidence": 0.88,
                    "reason": "Secure your retirement while reducing your tax liability! Deploy a portion of your {monthly_savings} to the National Pension System (NPS). Under Section 80CCD(1B), you claim an extra ₹50,000 deduction on top of the standard ₹1.5 Lakh Section 80C limit, which significantly cuts your net taxable income."
                }
            ]
        },
        {
            "name": "Indian Low Risk Portfolio",
            "category": "Risk Appetite",
            "description": "Applies a highly defensive, secure asset structure using Indian instruments.",
            "priority": 70,
            "conditions": [
                {"field": "risk_appetite", "operator": "==", "value": "Low"}
            ],
            "actions": [
                {
                    "type": "recommend",
                    "investment_type": "Equity",
                    "allocation": 15.0,
                    "confidence": 0.95,
                    "reason": "Allocate a conservative 15% in large-cap Nifty 55 Index Funds to guard against high equity swings."
                },
                {
                    "type": "recommend",
                    "investment_type": "Debt",
                    "allocation": 65.0,
                    "confidence": 0.95,
                    "reason": "Deploy 65% in safe fixed-income debt: Public Provident Fund (PPF), National Savings Certificates (NSC), or secure RBI Floating Rate Savings Bonds."
                },
                {
                    "type": "recommend",
                    "investment_type": "Gold",
                    "allocation": 10.0,
                    "confidence": 0.95,
                    "reason": "Maintain 10% in Sovereign Gold Bonds (SGB) or Gold ETFs as a secure inflation hedge."
                },
                {
                    "type": "recommend",
                    "investment_type": "Cash/Emergency Fund",
                    "allocation": 10.0,
                    "confidence": 0.95,
                    "reason": "Keep 10% in highly liquid savings accounts or SEBI-regulated instant-withdrawal liquid mutual funds."
                }
            ]
        },
        {
            "name": "Indian Balanced Portfolio",
            "category": "Risk Appetite",
            "description": "Applies a balanced growth asset allocation using Indian mutual funds and debt instruments.",
            "priority": 70,
            "conditions": [
                {"field": "risk_appetite", "operator": "==", "value": "Medium"}
            ],
            "actions": [
                {
                    "type": "recommend",
                    "investment_type": "Equity",
                    "allocation": 50.0,
                    "confidence": 0.9,
                    "reason": "Allocate 50% in equity via Nifty 50 Index Funds (35%) and active Mid-Cap mutual funds (15%) for robust wealth compounding. Based on your surplus, we recommend starting a monthly equity SIP of {sip_balanced}."
                },
                {
                    "type": "recommend",
                    "investment_type": "Debt",
                    "allocation": 35.0,
                    "confidence": 0.9,
                    "reason": "Deploy 35% in secure debt vehicles: National Pension System (NPS) corporate debt options or Corporate Debt mutual funds."
                },
                {
                    "type": "recommend",
                    "investment_type": "Gold",
                    "allocation": 10.0,
                    "confidence": 0.9,
                    "reason": "Hold 10% in Gold ETFs or RBI Sovereign Gold Bonds to hedge equity downside."
                },
                {
                    "type": "recommend",
                    "investment_type": "Cash/Emergency Fund",
                    "allocation": 5.0,
                    "confidence": 0.9,
                    "reason": "Keep 5% in liquid reserves for emergency buffer and asset rebalancing."
                }
            ]
        },
        {
            "name": "Indian Aggressive Portfolio",
            "category": "Risk Appetite",
            "description": "Applies an aggressive wealth compounding asset allocation for active Indian investors.",
            "priority": 70,
            "conditions": [
                {"field": "risk_appetite", "operator": "==", "value": "High"}
            ],
            "actions": [
                {
                    "type": "recommend",
                    "investment_type": "Equity",
                    "allocation": 80.0,
                    "confidence": 0.95,
                    "reason": "Overweight equities at 80% to maximize long-term growth. Distribute as: 40% Large-Cap/Index, 25% Mid-Cap, and 15% Small-Cap mutual funds. Based on your cash surplus, start automated monthly SIPs directing exactly {sip_equity}/month to equities."
                },
                {
                    "type": "recommend",
                    "investment_type": "Debt",
                    "allocation": 10.0,
                    "confidence": 0.95,
                    "reason": "Limit debt to 10% in dynamic bond funds or safe bank FDs for rebalancing capital."
                },
                {
                    "type": "recommend",
                    "investment_type": "Gold",
                    "allocation": 5.0,
                    "confidence": 0.95,
                    "reason": "Keep a minor 5% in Gold ETFs."
                },
                {
                    "type": "recommend",
                    "investment_type": "Cash/Emergency Fund",
                    "allocation": 5.0,
                    "confidence": 0.95,
                    "reason": "Keep 5% cash to buy equity market dips."
                }
            ]
        },
        {
            "name": "Senior Citizen Post-Office Safety Shift",
            "category": "Age Optimization",
            "description": "Recommends secure government-backed post-office schemes for clients above age 60.",
            "priority": 76,
            "conditions": [
                {"field": "age", "operator": ">=", "value": 60}
            ],
            "actions": [
                {
                    "type": "recommend",
                    "investment_type": "Senior Scheme Suggestion",
                    "allocation": 0.0,
                    "confidence": 0.95,
                    "reason": "As a senior citizen (Age {age}), capitalize on safe, government-backed Indian schemes! We recommend deploying fixed-income capital to the Senior Citizens Savings Scheme (SCSS) or Post Office Monthly Income Scheme (POMIS) which offer guaranteed quarterly interest yields with absolute capital safety."
                },
                {
                    "type": "recommend",
                    "investment_type": "Debt",
                    "allocation": 70.0,
                    "confidence": 0.95,
                    "reason": "Shift your core portfolio target to 70% Debt and safe bank FDs to preserve wealth during retirement."
                },
                {
                    "type": "recommend",
                    "investment_type": "Equity",
                    "allocation": 15.0,
                    "confidence": 0.95,
                    "reason": "Restrict equities to 15% to limit exposure to volatile equity drawdowns."
                }
            ]
        },
        {
            "name": "Short-Term Indian Safety Lock",
            "category": "Horizon Optimization",
            "description": "Safeguards capital with short horizons (< 3 years) in Indian bank FDs.",
            "priority": 78,
            "conditions": [
                {"field": "horizon", "operator": "<", "value": 3}
            ],
            "actions": [
                {
                    "type": "recommend",
                    "investment_type": "Equity",
                    "allocation": 5.0,
                    "confidence": 0.95,
                    "reason": "With a short horizon of {horizon} years, avoid volatile equities. Limit equity holdings to a tiny 5%."
                },
                {
                    "type": "recommend",
                    "investment_type": "Debt",
                    "allocation": 75.0,
                    "confidence": 0.95,
                    "reason": "Deploy 75% in RBI-regulated bank Fixed Deposits (FDs) or ultra-short-term corporate debt mutual funds to fully protect your capital."
                },
                {
                    "type": "recommend",
                    "investment_type": "Cash/Emergency Fund",
                    "allocation": 20.0,
                    "confidence": 0.95,
                    "reason": "Keep 20% in high-yield savings accounts or arbitrage funds for instant access."
                }
            ]
        },
        {
            "name": "Low Indian Savings Rate Alert",
            "category": "Savings Behavior",
            "description": "Triggers when savings rate is less than 15% of monthly income in India.",
            "priority": 83,
            "conditions": [
                {"field": "savings_rate", "operator": "<", "value": 0.15}
            ],
            "actions": [
                {
                    "type": "recommend",
                    "investment_type": "Savings Optimization Suggestion",
                    "allocation": 0.0,
                    "confidence": 0.92,
                    "reason": "Your savings rate is below 15% of your income. Given Indian inflation rates, we recommend automating a recurring monthly SIP (Systematic Investment Plan) directly to large-cap index funds on your monthly payday. Strive to optimize expenses and elevate your savings rate to a target of 25%."
                }
            ]
        }
    ]

    for r in default_rules:
        # Check if rule already exists by name
        existing_rule = db.query(FinancialRule).filter(FinancialRule.name == r["name"]).first()
        if not existing_rule:
            db_rule = FinancialRule(
                name=r["name"],
                category=r["category"],
                description=r["description"],
                priority=r["priority"],
                conditions=json.dumps(r["conditions"]),
                actions=json.dumps(r["actions"]),
                is_active=True
            )
            db.add(db_rule)
        else:
            # Overwrite rule properties with updated Indian rules if it already exists
            existing_rule.category = r["category"]
            existing_rule.description = r["description"]
            existing_rule.priority = r["priority"]
            existing_rule.conditions = json.dumps(r["conditions"])
            existing_rule.actions = json.dumps(r["actions"])
            db.add(existing_rule)
            
    db.commit()
    
    # Audit log
    audit = AuditLog(
        user_id=None,
        action="SEED_PERSONALIZED_RULES",
        details="Successfully seeded and synchronized RBI/SEBI hyper-personalized advice templates in India."
    )
    db.add(audit)
    db.commit()
