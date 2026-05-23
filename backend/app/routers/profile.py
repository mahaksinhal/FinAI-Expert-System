import json
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, UserProfile
from app.schemas import UserProfileCreate, UserProfileResponse
from app.auth import get_current_user

router = APIRouter(prefix="/profile", tags=["User Profile"])

@router.post("/", response_model=UserProfileResponse)
def create_or_update_profile(
    profile_in: UserProfileCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    existing_profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    
    # Serialize python types to JSON strings for DB storage
    goals_json = json.dumps(profile_in.financial_goals)
    investments_json = json.dumps(profile_in.existing_investments)
    
    if existing_profile:
        # Update existing profile
        existing_profile.age = profile_in.age
        existing_profile.monthly_income = profile_in.monthly_income
        existing_profile.monthly_expenses = profile_in.monthly_expenses
        existing_profile.monthly_savings = profile_in.monthly_savings
        existing_profile.total_savings = profile_in.total_savings
        existing_profile.debt = profile_in.debt
        existing_profile.risk_appetite = profile_in.risk_appetite
        existing_profile.financial_goals = goals_json
        existing_profile.investment_horizon = profile_in.investment_horizon
        existing_profile.existing_investments = investments_json
        
        db.add(existing_profile)
        db.commit()
        db.refresh(existing_profile)
        
        # De-serialize for Pydantic response formatting
        response_profile = existing_profile
    else:
        # Create a new profile
        db_profile = UserProfile(
            user_id=current_user.id,
            age=profile_in.age,
            monthly_income=profile_in.monthly_income,
            monthly_expenses=profile_in.monthly_expenses,
            monthly_savings=profile_in.monthly_savings,
            total_savings=profile_in.total_savings,
            debt=profile_in.debt,
            risk_appetite=profile_in.risk_appetite,
            financial_goals=goals_json,
            investment_horizon=profile_in.investment_horizon,
            existing_investments=investments_json
        )
        
        db.add(db_profile)
        db.commit()
        db.refresh(db_profile)
        
        response_profile = db_profile
        
    # Format DB model into Pydantic model by converting strings back to list/dict
    return UserProfileResponse(
        id=response_profile.id,
        user_id=response_profile.user_id,
        age=response_profile.age,
        monthly_income=response_profile.monthly_income,
        monthly_expenses=response_profile.monthly_expenses,
        monthly_savings=response_profile.monthly_savings,
        total_savings=response_profile.total_savings,
        debt=response_profile.debt,
        risk_appetite=response_profile.risk_appetite,
        financial_goals=json.loads(response_profile.financial_goals),
        investment_horizon=response_profile.investment_horizon,
        existing_investments=json.loads(response_profile.existing_investments),
        updated_at=response_profile.updated_at
    )

@router.get("/", response_model=UserProfileResponse)
def get_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Financial profile has not been completed yet"
        )
        
    return UserProfileResponse(
        id=profile.id,
        user_id=profile.user_id,
        age=profile.age,
        monthly_income=profile.monthly_income,
        monthly_expenses=profile.monthly_expenses,
        monthly_savings=profile.monthly_savings,
        total_savings=profile.total_savings,
        debt=profile.debt,
        risk_appetite=profile.risk_appetite,
        financial_goals=json.loads(profile.financial_goals),
        investment_horizon=profile.investment_horizon,
        existing_investments=json.loads(profile.existing_investments),
        updated_at=profile.updated_at
    )
