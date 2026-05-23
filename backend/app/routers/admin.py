import json
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, FinancialRule, RecommendationHistory, AuditLog
from app.schemas import AdminDashboardStats, RuleTriggerStat, RecommendationResponse, AuditLogResponse
from app.auth import get_current_admin

router = APIRouter(prefix="/admin", tags=["Admin Portal"])

@router.get("/stats", response_model=AdminDashboardStats)
def get_admin_stats(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    total_users = db.query(User).count()
    total_rules = db.query(FinancialRule).count()
    total_recommendations = db.query(RecommendationHistory).count()
    
    rules = db.query(FinancialRule).order_by(FinancialRule.trigger_count.desc()).all()
    trigger_stats = []
    for r in rules:
        trigger_stats.append(RuleTriggerStat(
            rule_name=r.name,
            category=r.category,
            trigger_count=r.trigger_count
        ))
        
    return AdminDashboardStats(
        total_users=total_users,
        total_rules=total_rules,
        total_recommendations=total_recommendations,
        rules_triggered_stats=trigger_stats
    )

@router.get("/recommendations", response_model=list[RecommendationResponse])
def get_all_user_recommendations(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    recs = db.query(RecommendationHistory).order_by(RecommendationHistory.created_at.desc()).all()
    
    response = []
    for r in recs:
        response.append(RecommendationResponse(
            id=r.id,
            user_id=r.user_id,
            financial_health_score=r.financial_health_score,
            asset_allocation=json.loads(r.asset_allocation),
            specific_recommendations=json.loads(r.specific_recommendations),
            explanation_trail=json.loads(r.explanation_trail),
            created_at=r.created_at
        ))
    return response

@router.get("/audit-logs", response_model=list[AuditLogResponse])
def get_system_audit_logs(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    logs = db.query(AuditLog).order_by(AuditLog.timestamp.desc()).limit(100).all()
    return logs
