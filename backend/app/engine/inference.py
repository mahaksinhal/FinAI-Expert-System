import ast
import operator
import json
from typing import Dict, Any, List, Tuple
from sqlalchemy.orm import Session
from app.models import FinancialRule
from app.engine.scoring import calculate_financial_health_score

# Safe AST Math & Logical Evaluator
OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Lt: operator.lt,
    ast.LtE: operator.le,
    ast.Gt: operator.gt,
    ast.GtE: operator.ge,
    ast.Eq: operator.eq,
    ast.NotEq: operator.ne,
}

def eval_node(node, variables: Dict[str, Any]) -> Any:
    if isinstance(node, ast.Num):
        return node.n
    elif isinstance(node, ast.Constant): # python 3.8+
        return node.value
    elif isinstance(node, ast.Name):
        if node.id in variables:
            return variables[node.id]
        raise ValueError(f"Variable '{node.id}' is not defined")
    elif isinstance(node, ast.BinOp):
        left = eval_node(node.left, variables)
        right = eval_node(node.right, variables)
        return OPERATORS[type(node.op)](left, right)
    elif isinstance(node, ast.Compare):
        left = eval_node(node.left, variables)
        # Handle compound comparisons like x < y <= z
        for op, comparator in zip(node.ops, node.comparators):
            right = eval_node(comparator, variables)
            if not OPERATORS[type(op)](left, right):
                return False
            left = right
        return True
    elif isinstance(node, ast.BoolOp):
        values = [eval_node(val, variables) for val in node.values]
        if isinstance(node.op, ast.And):
            return all(values)
        elif isinstance(node.op, ast.Or):
            return any(values)
    raise TypeError(f"Unsupported AST node type: {type(node)}")

def safe_eval(expression_str: str, variables: Dict[str, Any]) -> Any:
    """
    Safely evaluates basic mathematical and comparison expression strings using Python AST.
    NO unsafe raw eval() calls.
    """
    try:
        # Strip and parse
        cleaned_expr = expression_str.strip()
        tree = ast.parse(cleaned_expr, mode='eval')
        return eval_node(tree.body, variables)
    except Exception as e:
        # Fallback for simple values or string literals
        if expression_str.startswith("'") and expression_str.endswith("'"):
            return expression_str[1:-1]
        if expression_str.startswith('"') and expression_str.endswith('"'):
            return expression_str[1:-1]
        
        # Try returning float or int if possible
        try:
            if '.' in expression_str:
                return float(expression_str)
            return int(expression_str)
        except ValueError:
            return expression_str

def evaluate_condition(condition: Dict[str, Any], facts: Dict[str, Any]) -> bool:
    """
    Evaluates a single rule condition against the accumulated facts.
    E.g. condition = {"field": "age", "operator": "<", "value": 30}
    """
    field = condition.get("field")
    operator_str = condition.get("operator")
    raw_val = condition.get("value")
    
    fact_val = facts.get(field)
    if fact_val is None:
        return False
        
    # If the value is a string and contains math formulas (e.g. "expenses * 6"), evaluate it first
    if isinstance(raw_val, str) and any(op in raw_val for op in ['+', '-', '*', '/']):
        try:
            target_val = safe_eval(raw_val, facts)
        except Exception:
            target_val = raw_val
    else:
        target_val = raw_val
        
    # Standardize string inputs for clean comparison
    if isinstance(fact_val, str) and isinstance(target_val, str):
        fact_val = fact_val.lower().strip()
        target_val = target_val.lower().strip()
        
    # Formulate comparison string
    expr = f"x {operator_str} y"
    comparison_vars = {"x": fact_val, "y": target_val}
    
    try:
        return safe_eval(expr, comparison_vars)
    except Exception:
        return False

class ForwardChainingEngine:
    def __init__(self, db: Session):
        self.db = db

    def run_inference(self, profile: Any) -> Tuple[Dict[str, float], List[str], List[Dict[str, Any]], float]:
        """
        Executes forward chaining inference based on active rules.
        Returns:
            - Blended Asset Allocation (dict)
            - Specific recommendations (list)
            - Explanation Trail (list of details)
            - Financial Health Score (float)
        """
        # Load user profile inputs into initial facts
        existing_investments = profile.existing_investments
        if isinstance(existing_investments, str):
            try:
                existing_investments = json.loads(existing_investments)
            except Exception:
                existing_investments = {}
                
        existing_total = sum(existing_investments.values()) if isinstance(existing_investments, dict) else 0.0
        
        facts = {
            "age": profile.age,
            "income": profile.monthly_income,
            "expenses": profile.monthly_expenses,
            "savings": profile.total_savings,
            "monthly_savings": profile.monthly_savings,
            "debt": profile.debt,
            "risk_appetite": profile.risk_appetite,
            "horizon": profile.investment_horizon,
            "existing_investments_total": existing_total,
            
            # Initial derived facts
            "savings_rate": (profile.monthly_savings / profile.monthly_income) if profile.monthly_income > 0 else 0.0,
            "debt_to_income_ratio": ((profile.debt * 0.01) / profile.monthly_income) if profile.monthly_income > 0 else 0.0,
            "emergency_fund_months": (profile.total_savings / profile.monthly_expenses) if profile.monthly_expenses > 0 else 999.0,
            
            "has_adequate_emergency_fund": False,
            "has_high_debt": False,
            "has_good_savings_rate": False,
        }

        # Load active rules ordered by priority DESC (higher priority evaluated first)
        active_rules = self.db.query(FinancialRule).filter(FinancialRule.is_active == True).order_by(FinancialRule.priority.desc()).all()
        
        triggered_rules_ids = set()
        explanation_trail = []
        asset_allocations = [] # List of (allocation_dict, confidence, priority)
        specific_recommendations = []
        
        # Forward-chaining loop (maximum 5 passes to avoid infinite cycling)
        max_passes = 5
        for pass_num in range(max_passes):
            rules_triggered_this_pass = 0
            
            for rule in active_rules:
                if rule.id in triggered_rules_ids:
                    continue
                    
                # Parse rule conditions from JSON string
                try:
                    conditions = json.loads(rule.conditions)
                except Exception:
                    continue
                    
                # Verify if all conditions match
                match_all = True
                matched_details = []
                for cond in conditions:
                    if evaluate_condition(cond, facts):
                        matched_details.append(f"{cond.get('field')} {cond.get('operator')} {cond.get('value')} (Actual: {facts.get(cond.get('field'))})")
                    else:
                        match_all = False
                        break
                        
                if match_all:
                    # Fire rule!
                    triggered_rules_ids.add(rule.id)
                    rules_triggered_this_pass += 1
                    
                    # Increment database counter for analytics
                    rule.trigger_count += 1
                    self.db.add(rule)
                    
                    # Prepare dictionary of formatted values for dynamic template replacement
                    format_vars = {
                        "age": f"{facts['age']}",
                        "income": f"₹{facts['income']:,.0f}",
                        "expenses": f"₹{facts['expenses']:,.0f}",
                        "savings": f"₹{facts['savings']:,.0f}",
                        "monthly_savings": f"₹{facts['monthly_savings']:,.0f}",
                        "debt": f"₹{facts['debt']:,.0f}",
                        "risk_appetite": f"{facts['risk_appetite']}",
                        "horizon": f"{facts['horizon']}",
                        "emergency_target": f"₹{facts['expenses'] * 6:,.0f}" if facts['expenses'] > 0 else "₹0",
                        "emergency_deficit": f"₹{max(0.0, facts['expenses'] * 6 - facts['savings']):,.0f}" if facts['expenses'] > 0 else "₹0",
                        "emi": f"₹{facts['debt'] * 0.01:,.0f}",
                        "dti": f"{facts['debt_to_income_ratio'] * 100:.0f}",
                        "sip_equity": f"₹{facts['monthly_savings'] * 0.80:,.0f}",
                        "sip_balanced": f"₹{facts['monthly_savings'] * 0.50:,.0f}",
                        "emergency_fund_months": f"{facts['emergency_fund_months']:.1f}" if facts['emergency_fund_months'] != 999.0 else "N/A",
                        "savings_rate": f"{facts['savings_rate'] * 100:.1f}%",
                        "existing_investments_total": f"₹{facts['existing_investments_total']:,.0f}"
                    }

                    # Parse actions
                    try:
                        actions = json.loads(rule.actions)
                    except Exception:
                        continue
                        
                    rule_explanations = []
                    for action in actions:
                        action_type = action.get("type")
                        
                        if action_type == "set_fact":
                            fact_name = action.get("fact_name")
                            fact_value = action.get("value")
                            facts[fact_name] = fact_value
                            rule_explanations.append(f"Fact set: {fact_name} = {fact_value}")
                            
                        elif action_type == "recommend":
                            investment_type = action.get("investment_type")
                            allocation = action.get("allocation")
                            confidence = action.get("confidence", 1.0)
                            reason = action.get("reason")
                            
                            # Dynamically interpolate reason text with user's actual facts!
                            try:
                                for key, val in format_vars.items():
                                    placeholder = "{" + key + "}"
                                    if placeholder in reason:
                                        reason = reason.replace(placeholder, val)
                            except Exception:
                                pass
                            
                            # If it recommends general asset allocation
                            if investment_type in ["Equity", "Debt", "Gold", "Cash/Emergency Fund"]:
                                asset_allocations.append({
                                    "asset": investment_type,
                                    "allocation": float(allocation),
                                    "confidence": float(confidence),
                                    "priority": int(rule.priority)
                                })
                            else:
                                # Specific actionable recommendations (e.g., SIP, Mutual Funds, Fixed Deposits)
                                if reason not in specific_recommendations:
                                    specific_recommendations.append(reason)
                                    
                            rule_explanations.append(f"Recommended {investment_type or 'strategy'} - {reason}")
                            
                    # Record explainable trail
                    explanation_trail.append({
                        "rule_name": rule.name,
                        "category": rule.category,
                        "description": rule.description,
                        "priority": rule.priority,
                        "triggered_conditions": matched_details,
                        "explanations": rule_explanations,
                        "pass": pass_num + 1
                    })
                    
            # If no rules triggered in this round, forward chaining has stabilized
            if rules_triggered_this_pass == 0:
                break
                
        # Resolve conflicts and blend portfolio allocations
        final_allocation = self.resolve_asset_conflicts(asset_allocations)
        
        # Recalculate health index
        health_score = calculate_financial_health_score(
            monthly_income=profile.monthly_income,
            monthly_expenses=profile.monthly_expenses,
            monthly_savings=profile.monthly_savings,
            total_savings=profile.total_savings,
            debt=profile.debt,
            existing_investments_total=existing_total
        )
        
        # Commit rule trigger statistics updates
        try:
            self.db.commit()
        except Exception:
            self.db.rollback()
            
        return final_allocation, specific_recommendations, explanation_trail, health_score

    def resolve_asset_conflicts(self, recommendations: List[Dict[str, Any]]) -> Dict[str, float]:
        """
        Conflict Resolution Engine.
        Blends asset allocation suggestions from multiple triggered rules.
        Uses a weighted average where weight = priority * confidence.
        """
        default_allocation = {
            "Equity": 0.0,
            "Debt": 0.0,
            "Gold": 0.0,
            "Cash/Emergency Fund": 0.0
        }
        
        if not recommendations:
            # Absolute default allocation
            return {
                "Equity": 40.0,
                "Debt": 40.0,
                "Gold": 10.0,
                "Cash/Emergency Fund": 10.0
            }
            
        weighted_sums = {asset: 0.0 for asset in default_allocation}
        weight_totals = {asset: 0.0 for asset in default_allocation}
        
        for rec in recommendations:
            asset = rec["asset"]
            allocation = rec["allocation"]
            confidence = rec["confidence"]
            priority = rec["priority"]
            
            # Rule priority + confidence determines the voting weight
            weight = max(1.0, float(priority)) * float(confidence)
            
            weighted_sums[asset] += allocation * weight
            weight_totals[asset] += weight
            
        # Divide by weights to get blending
        blended = {}
        for asset in default_allocation:
            if weight_totals[asset] > 0:
                blended[asset] = weighted_sums[asset] / weight_totals[asset]
            else:
                blended[asset] = 0.0
                
        # Normalize to exactly 100%
        total_sum = sum(blended.values())
        if total_sum > 0:
            blended = {asset: round((val / total_sum) * 100.0, 1) for asset, val in blended.items()}
        else:
            blended = {
                "Equity": 40.0,
                "Debt": 40.0,
                "Gold": 10.0,
                "Cash/Emergency Fund": 10.0
            }
            
        return blended
