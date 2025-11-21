import argparse
import asyncio
from app.database import async_session

from seeders.dev.products import ProductSeeder
from seeders.prod.users import UserSeeder


prod_seeders = [UserSeeder]
dev_seeders = [ProductSeeder]


async def main(env):
    seeders = []
    if env == 'prod':
        seeders = prod_seeders
    elif env == 'dev':
        seeders = prod_seeders + dev_seeders

    async with async_session() as session:

        for seeder in seeders:
            await seeder.run(session)

        await session.commit()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--env', choices=['prod', 'dev'], required=True)
    args = parser.parse_args()
    asyncio.run(main(args.env))
