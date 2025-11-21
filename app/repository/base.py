from typing import List

from sqlalchemy import select, insert, delete, func, update, distinct
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions import RecordNotFoundException
from sqlalchemy.orm import DeclarativeBase, joinedload


# This is my own ORM that uses sqlalchemy orm inside. I made this for convenient interaction with the DB.

class BaseRepository:
    model = None

    def __init__(self, session: AsyncSession):
        self.session = session

    def build_joinedload(self, joinedload_field: str):
        parts = joinedload_field.split('.')
        option = joinedload(getattr(self.model, parts[0]))
        current_class = self.model
        for i in range(len(parts)-1):
            current_class = getattr(current_class, parts[i]).property.mapper.class_
            option = option.joinedload(getattr(current_class, parts[i+1]))
        return option

    def build_joined(self, query, join_fields: List):

        for join_field in join_fields:
            parts = join_field.split('.')

            current_class = self.model
            for part in parts:
                query = query.join(getattr(current_class, part))
                current_class = getattr(current_class, part).property.mapper.class_

        return query

    async def get_all(self, filter=None, order_by: List = None, joinedload_with: List[str] = None,
                      join_with: List[str] = None):
        query = select(self.model)
        if join_with:
            query = self.build_joined(query, join_with)
        if joinedload_with:
            for joinedload in joinedload_with:
                query = query.options(self.build_joinedload(joinedload))
        if filter is not None:
            query = query.filter(filter)
        if order_by is not None:
            query = query.order_by(*order_by)

        result = await self.session.execute(query)
        return result.unique().scalars().all()

    async def paginate(self, page: int, limit: int, filter=None, order_by: List = None,
                       joinedload_with: List[str] = None, join_with: List[str] = None):

        subquery = (
            select(self.model).distinct()
            .limit(limit).offset((page - 1) * limit)
        )
        if filter is not None:
            subquery = subquery.filter(filter)
        if order_by:
            subquery = subquery.order_by(*order_by)
        if join_with:
            subquery = self.build_joined(subquery, join_with)

        subquery = subquery.subquery()

        query = select(self.model).join(subquery, self.model.id == subquery.c.id)

        if joinedload_with:
            for joinedload in joinedload_with:
                query = query.options(self.build_joinedload(joinedload))
        if filter is not None:
            query = query.filter(filter)
        if order_by is not None:
            query = query.order_by(*order_by)

        result = await self.session.execute(query)
        return result.unique().scalars().all()

    async def count(self, filter=None, join_with: List[str] = None):
        query = select(func.count(distinct(self.model.id)))
        if join_with is not None:
            query = self.build_joined(query, join_with)
        if filter is not None:
            query = query.filter(filter)
        result = await self.session.execute(query)
        return result.scalar()

    async def find_one_or_none(self, filter, joinedload_with: List[str] = None):
        query = select(self.model)
        if joinedload_with:
            for joinedload in joinedload_with:
                query = query.options(self.build_joinedload(joinedload))
        query = query.filter(filter)
        result = await self.session.execute(query)
        return result.unique().scalar_one_or_none()

    async def find_one_or_fail(self, filter, joinedload_with: List[str] = None, join_with: List[str] = None):
        query = select(self.model)
        if join_with:
            query = self.build_joined(query, join_with)
        if joinedload_with:
            for joinedload in joinedload_with:
                query = query.options(self.build_joinedload(joinedload))
        query = query.filter(filter)
        result = await self.session.execute(query)
        result = result.unique().scalar_one_or_none()
        if result is None:
            raise RecordNotFoundException(self.model)
        return result

    async def find_by_id(self, record_id: str, joinedload_with: List[str] = None):
        query = select(self.model)
        if joinedload_with:
            for joinedload in joinedload_with:
                query = query.options(self.build_joinedload(joinedload))
        query = query.filter_by(id=record_id)
        result = await self.session.execute(query)
        return result.unique().scalar_one_or_none()

    async def find_by_id_or_fail(self, record_id: int, joinedload_with: List[str] = None):
        query = select(self.model)
        if joinedload_with:
            for joinedload in joinedload_with:
                query = query.options(self.build_joinedload(joinedload))
        query = query.filter_by(id=record_id)
        result = await self.session.execute(query)
        result = result.unique().scalar_one_or_none()
        if result is None:
            raise RecordNotFoundException(self.model)
        return result

    async def create(self, joinedload_with: List[str] = None, **data):
        query = insert(self.model).values(**data).returning(self.model)
        res = await self.session.execute(query)

        if hasattr(self.model, 'id'):
            res = res.scalar()
            last_id = res.id

            select_query = select(self.model).where(self.model.id == last_id)
            if joinedload_with:
                for joinedload in joinedload_with:
                    select_query = select_query.options(self.build_joinedload(joinedload))
            result = await self.session.execute(select_query)
            return result.unique().scalar_one()

    async def get_or_create(self, filter, joinedload_with: List[str] = None, **data):
        query = select(self.model).filter(filter)
        if joinedload_with:
            for joinedload in joinedload_with:
                query = query.options(self.build_joinedload(joinedload))
        result = await self.session.execute(query)
        result = result.unique().scalar_one_or_none()
        if not result:
            result = await self.create(joinedload_with=joinedload_with, **data)
        return result

    async def update(self, record_id, **data):
        query = update(self.model).filter_by(id=record_id).values(**data).returning(self.model)
        result = await self.session.execute(query)
        return result.scalar_one()

    async def update_by_filter(self, filter, **data):
        query = update(self.model).filter(filter).values(**data).returning(self.model)
        result = await self.session.execute(query)
        return result.scalar_one()

    async def delete(self, record_id):
        query = delete(self.model).filter_by(id=record_id)
        await self.session.execute(query)

    async def delete_by_filter(self, filter):
        query = delete(self.model).filter(filter)
        await self.session.execute(query)

    async def bulk_create(self, data_list: List[dict]):
        await self.session.execute(insert(self.model), data_list)

    async def bulk_update_records(self, records):
        await self.session.execute(update(self.model), records)

    async def max(self, field, filter=None):
        query = select(func.max(field))
        if filter is not None:
            query = query.filter(filter)
        result = await self.session.execute(query)
        return result.scalar()

    async def first(self, filter=None, order_by: List = None, joinedload_with: List[str] = None,
                    join_with: List[str] = None):
        query = select(self.model).limit(1)
        if filter is not None:
            query = query.filter(filter)
        if order_by is not None:
            query = query.order_by(*order_by)
        if join_with:
            query = self.build_joined(query, join_with)
        if joinedload_with:
            for joinedload in joinedload_with:
                query = query.options(self.build_joinedload(joinedload))
        result = await self.session.execute(query)
        return result.scalar_one_or_none()


class Base(DeclarativeBase):
    pass
