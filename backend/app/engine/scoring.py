def calculate_financial_health_score(
    monthly_income: float,
    monthly_expenses: float,
    monthly_savings: float,
    total_savings: float,
    debt: float,
    existing_investments_total: float
) -> float:
    """
    Calculates a comprehensive Financial Health Score from 0 to 100.
    Weighted components:
    1. Emergency Fund Adequacy (30%)
    2. Debt-to-Income Ratio (30%)
    3. Savings Rate (20%)
    4. Investment Progress (20%)
    """
    
    # 1. Emergency Fund Adequacy (Target: 6 months of expenses)
    # If expenses are 0, adequacy is 100%
    if monthly_expenses == 0:
        emergency_score = 100.0
    else:
        months_covered = total_savings / monthly_expenses
        emergency_score = min((months_covered / 6.0) * 100.0, 100.0)
        
    # 2. Debt-to-Income Ratio (Target: Monthly debt payment relative to income. 
    # Since we collect total debt, we assume a monthly service rate of 1% of total debt)
    estimated_monthly_debt_service = debt * 0.01
    if monthly_income == 0:
        debt_score = 0.0 if debt > 0 else 100.0
    else:
        dti_ratio = estimated_monthly_debt_service / monthly_income
        if dti_ratio <= 0.10:
            debt_score = 100.0
        elif dti_ratio >= 0.50:
            debt_score = 0.0
        else:
            # Pro-rate between 10% (100) and 50% (0)
            debt_score = 100.0 - ((dti_ratio - 0.10) / 0.40) * 100.0
            
    # 3. Savings Rate (Target: 20%+ of monthly income)
    if monthly_income == 0:
        savings_score = 0.0
    else:
        # Savings rate can be computed as monthly_savings / monthly_income
        savings_rate = monthly_savings / monthly_income
        savings_score = min((savings_rate / 0.20) * 100.0, 100.0)
        
    # 4. Investment Progress (Target: Existing investments equal to at least 1 year of income)
    annual_income = monthly_income * 12
    if annual_income == 0:
        investment_score = 100.0 if existing_investments_total > 0 else 0.0
    else:
        investment_ratio = existing_investments_total / annual_income
        investment_score = min((investment_ratio / 1.0) * 100.0, 100.0)
        
    # Aggregate weighted score
    health_score = (
        (emergency_score * 0.30) +
        (debt_score * 0.30) +
        (savings_score * 0.20) +
        (investment_score * 0.20)
    )
    
    return round(health_score, 1)
