from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from docmintservice.api.routers import include_all_routers
from docmintservice.settings import Settings

from docmintservice.repo.datasource import engine
from docmintservice.model.document_record import Base  # <- update path if needed
from docmintservice.repo.datasource import engine, SessionLocal


app = FastAPI(title="Docmint API", version="1.0.0")

settings = Settings()

# 🔧 Create all tables (only during development)
Base.metadata.create_all(bind=engine)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for debugging
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def hc():
    return {"error": False, "msg": "Ok", "result": {"status": "SERVING"}}

include_all_routers(app)
