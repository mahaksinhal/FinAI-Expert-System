from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import engine, Base, SessionLocal
from app.routers import auth, profile, recommendations, rules, admin
from app.db_seeder import seed_database

# Create all database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Scalable dynamic forward-chaining rules expert system for modern financial advisory.",
    version="1.0.0"
)

# Configure CORS for seamless frontend React integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In development we support all origins, in production specify frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth.router, prefix="/api")
app.include_router(profile.router, prefix="/api")
app.include_router(recommendations.router, prefix="/api")
app.include_router(rules.router, prefix="/api")
app.include_router(admin.router, prefix="/api")

# Startup event to seed database idempotently
@app.on_event("startup")
def on_startup():
    db = SessionLocal()
    try:
        seed_database(db)
        print("Database initialized and seeded successfully!")
    except Exception as e:
        print(f"Error seeding database on startup: {e}")
    finally:
        db.close()

@app.get("/")
def read_root():
    return {
        "status": "online",
        "service": settings.PROJECT_NAME,
        "message": "Welcome to FinAI Rule-Based Expert System API. Complete API documentation is available at /docs."
    }
