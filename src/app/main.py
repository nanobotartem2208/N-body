from fastapi import FastAPI
from .routes import router

app = FastAPI(
    title="SatPass API",
    description="Сервис для расчета орбит обьектов по данным c Celestrak",
    version="1.0.0"
)

app.include_router(router)

@app.get("/")
def root():
    return {"message": "Welcome!! /docs "}