from fastapi import FastAPI

from app.core.database import database_lifespan

app = FastAPI(
    title="Arknights: Endfield AI Team Builder",
    lifespan=database_lifespan,
)
