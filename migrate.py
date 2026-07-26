import asyncio
from sqlalchemy import text
from app.core.database import engine

async def migrate():
    async with engine.begin() as conn:
        try:
            await conn.execute(text("ALTER TABLE founder_contacts ADD COLUMN demo_date VARCHAR(50);"))
        except Exception as e:
            print(e)
        try:
            await conn.execute(text("ALTER TABLE founder_contacts ADD COLUMN demo_time VARCHAR(50);"))
        except Exception as e:
            print(e)
    print('done')

if __name__ == '__main__':
    asyncio.run(migrate())
