from fastapi import FastAPI

app = FastAPI(
    title="GitScope API",
    description="GitHub Profile and Repository Analytics",
    version="1.0.0"
)

@app.get("/")
def home():
    return {
        "message": "Welcome to GitScope",
        "status": "running"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }