import asyncio

from yclients import YClientsAPI

from src.config.config import settings as cfg
from src.database.connect_db import init_db

api = YClientsAPI(
    token=cfg.YCLIENTS_PARTNER_TOKEN,
    company_id=cfg.YCLIENTS_COMPANY_ID,
    form_id=cfg.FORM_ID,
)


async def main():
    asyncio.run(init_db())