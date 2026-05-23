import json
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import FinancialRule, User, AuditLog
from app.schemas import FinancialRuleCreate, FinancialRuleResponse
from app.auth import get_current_user, get_current_admin

router = APIRouter(prefix="/rules", tags=["Expert Rules Management"])

@router.get("/", response_model=list[FinancialRuleResponse])
def get_rules(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    rules = db.query(FinancialRule).order_by(FinancialRule.priority.desc()).all()
    response = []
    for r in rules:
        response.append(FinancialRuleResponse(
            id=r.id,
            name=r.name,
            category=r.category,
            description=r.description,
            priority=r.priority,
            conditions=json.loads(r.conditions),
            actions=json.loads(r.actions),
            is_active=r.is_active,
            trigger_count=r.trigger_count,
            created_at=r.created_at,
            updated_at=r.updated_at
        ))
    return response

@router.post("/", response_model=FinancialRuleResponse, status_code=status.HTTP_201_CREATED)
def create_rule(
    rule_in: FinancialRuleCreate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    # Check if unique name exists
    existing = db.query(FinancialRule).filter(FinancialRule.name == rule_in.name).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"A rule named '{rule_in.name}' already exists"
        )
        
    conditions_json = json.dumps([c.dict() for c in rule_in.conditions])
    actions_json = json.dumps([a.dict() for a in rule_in.actions])
    
    db_rule = FinancialRule(
        name=rule_in.name,
        category=rule_in.category,
        description=rule_in.description,
        priority=rule_in.priority,
        conditions=conditions_json,
        actions=actions_json,
        is_active=rule_in.is_active
    )
    
    db.add(db_rule)
    db.commit()
    db.refresh(db_rule)
    
    # Audit trail logging
    audit = AuditLog(
        user_id=current_admin.id,
        action="CREATE_RULE",
        details=f"Created rule: {db_rule.name} (Priority: {db_rule.priority})"
    )
    db.add(audit)
    db.commit()
    
    return FinancialRuleResponse(
        id=db_rule.id,
        name=db_rule.name,
        category=db_rule.category,
        description=db_rule.description,
        priority=db_rule.priority,
        conditions=json.loads(db_rule.conditions),
        actions=json.loads(db_rule.actions),
        is_active=db_rule.is_active,
        trigger_count=db_rule.trigger_count,
        created_at=db_rule.created_at,
        updated_at=db_rule.updated_at
    )

@router.put("/{rule_id}", response_model=FinancialRuleResponse)
def update_rule(
    rule_id: int,
    rule_in: FinancialRuleCreate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    rule = db.query(FinancialRule).filter(FinancialRule.id == rule_id).first()
    if not rule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Rule with ID {rule_id} not found"
        )
        
    # Check name uniqueness if changed
    if rule.name != rule_in.name:
        existing = db.query(FinancialRule).filter(FinancialRule.name == rule_in.name).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Another rule named '{rule_in.name}' already exists"
            )
            
    rule.name = rule_in.name
    rule.category = rule_in.category
    rule.description = rule_in.description
    rule.priority = rule_in.priority
    rule.conditions = json.dumps([c.dict() for c in rule_in.conditions])
    rule.actions = json.dumps([a.dict() for a in rule_in.actions])
    rule.is_active = rule_in.is_active
    
    db.add(rule)
    db.commit()
    db.refresh(rule)
    
    # Audit log
    audit = AuditLog(
        user_id=current_admin.id,
        action="UPDATE_RULE",
        details=f"Updated rule ID {rule.id}: {rule.name}"
    )
    db.add(audit)
    db.commit()
    
    return FinancialRuleResponse(
        id=rule.id,
        name=rule.name,
        category=rule.category,
        description=rule.description,
        priority=rule.priority,
        conditions=json.loads(rule.conditions),
        actions=json.loads(rule.actions),
        is_active=rule.is_active,
        trigger_count=rule.trigger_count,
        created_at=rule.created_at,
        updated_at=rule.updated_at
    )

@router.delete("/{rule_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_rule(
    rule_id: int,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    rule = db.query(FinancialRule).filter(FinancialRule.id == rule_id).first()
    if not rule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Rule with ID {rule_id} not found"
        )
        
    rule_name = rule.name
    db.delete(rule)
    db.commit()
    
    # Audit log
    audit = AuditLog(
        user_id=current_admin.id,
        action="DELETE_RULE",
        details=f"Deleted rule: {rule_name}"
    )
    db.add(audit)
    db.commit()
    
    return None
