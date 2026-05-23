import json
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, UserProfile, RecommendationHistory
from app.schemas import RecommendationResponse
from app.auth import get_current_user
from app.engine.inference import ForwardChainingEngine
from app.services.report_generator import generate_pdf_report

router = APIRouter(prefix="/recommendations", tags=["Financial Recommendations"])

@router.post("/generate", response_model=RecommendationResponse)
def generate_recommendations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You must complete your financial profile before generating recommendations"
        )
        
    # Unpack profile JSON attributes for inference engine
    profile_dto = UserProfile(
        age=profile.age,
        monthly_income=profile.monthly_income,
        monthly_expenses=profile.monthly_expenses,
        monthly_savings=profile.monthly_savings,
        total_savings=profile.total_savings,
        debt=profile.debt,
        risk_appetite=profile.risk_appetite,
        financial_goals=json.loads(profile.financial_goals),
        investment_horizon=profile.investment_horizon,
        existing_investments=json.loads(profile.existing_investments)
    )
    
    engine = ForwardChainingEngine(db)
    allocations, specific_recs, trail, score = engine.run_inference(profile_dto)
    
    # Store recommendation in history
    db_rec = RecommendationHistory(
        user_id=current_user.id,
        financial_health_score=score,
        asset_allocation=json.dumps(allocations),
        specific_recommendations=json.dumps(specific_recs),
        explanation_trail=json.dumps(trail)
    )
    
    db.add(db_rec)
    db.commit()
    db.refresh(db_rec)
    
    # Return formatted schema
    return RecommendationResponse(
        id=db_rec.id,
        user_id=db_rec.user_id,
        financial_health_score=db_rec.financial_health_score,
        asset_allocation=allocations,
        specific_recommendations=specific_recs,
        explanation_trail=trail,
        created_at=db_rec.created_at
    )

@router.get("/history", response_model=list[RecommendationResponse])
def get_recommendation_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    history = db.query(RecommendationHistory)\
        .filter(RecommendationHistory.user_id == current_user.id)\
        .order_by(RecommendationHistory.created_at.desc()).all()
        
    response = []
    for rec in history:
        response.append(RecommendationResponse(
            id=rec.id,
            user_id=rec.user_id,
            financial_health_score=rec.financial_health_score,
            asset_allocation=json.loads(rec.asset_allocation),
            specific_recommendations=json.loads(rec.specific_recommendations),
            explanation_trail=json.loads(rec.explanation_trail),
            created_at=rec.created_at
        ))
    return response

@router.get("/export/{rec_id}")
def export_pdf_report(
    rec_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    recommendation = db.query(RecommendationHistory).filter(RecommendationHistory.id == rec_id).first()
    if not recommendation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Advisory report not found"
        )
        
    # Security gate: Ensure user can only download their own reports (unless admin)
    if recommendation.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to download this report"
        )
        
    profile = db.query(UserProfile).filter(UserProfile.user_id == recommendation.user_id).first()
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Associated financial profile not found"
        )
        
    # Reconstruct classes from DB JSON strings
    profile_dto = UserProfile(
        age=profile.age,
        monthly_income=profile.monthly_income,
        monthly_expenses=profile.monthly_expenses,
        monthly_savings=profile.monthly_savings,
        total_savings=profile.total_savings,
        debt=profile.debt,
        risk_appetite=profile.risk_appetite,
        investment_horizon=profile.investment_horizon
    )
    
    rec_dto = RecommendationHistory(
        financial_health_score=recommendation.financial_health_score,
        asset_allocation=json.loads(recommendation.asset_allocation),
        specific_recommendations=json.loads(recommendation.specific_recommendations),
        explanation_trail=json.loads(recommendation.explanation_trail)
    )
    
    pdf_buffer = generate_pdf_report(profile_dto, rec_dto)
    
    return StreamingResponse(
        pdf_buffer, 
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=FinAI_Report_{rec_id}.pdf"}
    )
