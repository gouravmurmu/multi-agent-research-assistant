# code placeholder
from fastapi import FastAPI

# Create FastAPI app
app = FastAPI()

# Sample health endpoint
@app.get("/health")
def health_check():
    return {"status": "ok"}
