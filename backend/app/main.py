from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import files, notes, resources, users

app = FastAPI(title="notes_llm")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users.router)
app.include_router(notes.router)
app.include_router(resources.router)
app.include_router(files.router)
