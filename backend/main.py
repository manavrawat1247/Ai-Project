from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, EmailStr
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import os

app = FastAPI(title="Project API", version="0.1.0")

# Allow frontend (localhost) to call API during development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Feedback(BaseModel):
    name: str
    email: EmailStr
    message: str

@app.post("/feedback", status_code=201)
async def submit_feedback(feedback: Feedback):
    """Receive contact/feedback form submissions.
    In a real app you would store this in a DB and/or send an email.
    Here we simply echo back the payload and log it.
    """
    # Simple logging – replace with DB/email integration later
    print("Feedback received:", feedback.model_dump())
    return JSONResponse(content={"detail": "Feedback received"}, status_code=201)

@app.get("/health")
async def health_check():
    return {"status": "ok"}

# FastAPI automatically provides OpenAPI docs at /docs and Redoc at /redoc

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run(app, host="0.0.0.0", port=port)
