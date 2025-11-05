from src.database.connect_db import init_db
from src.webhooks.app_api import register_app

app = register_app()

@app.on_event("startup")
async def startup():
    await init_db()