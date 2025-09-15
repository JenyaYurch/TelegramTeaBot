from __future__ import annotations

from datetime import datetime
import os

from sqlalchemy import (
    JSON,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    create_engine,
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker


SCHEMA_NAME = "teashop"

Base = declarative_base()


class Tea(Base):
    __tablename__ = "teas"
    __table_args__ = {"schema": SCHEMA_NAME}

    product_id = Column(String, primary_key=True, index=True)
    name = Column(String, index=True)
    category = Column(String, index=True)
    subcategory = Column(String, index=True)
    description = Column(String)
    price = Column(Float)
    packaging = Column(String)
    image_url = Column(String)
    link = Column(String)
    weight = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class Category(Base):
    __tablename__ = "categories"
    __table_args__ = {"schema": SCHEMA_NAME}

    id = Column(Integer, primary_key=True)
    name = Column(String, index=True)
    parent_id = Column(Integer, ForeignKey(f"{SCHEMA_NAME}.categories.id"))
    parent = relationship("Category", remote_side=[id])


class User(Base):
    __tablename__ = "users"
    __table_args__ = {"schema": SCHEMA_NAME}

    id = Column(Integer, primary_key=True)
    telegram_id = Column(String, index=True)
    preferences = Column(JSON)
    history = Column(JSON)


class Feedback(Base):
    __tablename__ = "feedback"
    __table_args__ = {"schema": SCHEMA_NAME}

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey(f"{SCHEMA_NAME}.users.id"), index=True)
    tea_product_id = Column(String, ForeignKey(f"{SCHEMA_NAME}.teas.product_id"), index=True)
    rating = Column(Integer)
    comment = Column(String)
    timestamp = Column(DateTime, index=True)


class DescriptionChunk(Base):
    __tablename__ = "description_chunks"
    __table_args__ = {"schema": SCHEMA_NAME}

    id = Column(Integer, primary_key=True)
    product_id = Column(String, ForeignKey(f"{SCHEMA_NAME}.teas.product_id"), index=True)
    chunk = Column(Text)
    chunk_size = Column(Integer)


class EmbeddingVector(Base):
    __tablename__ = "embedding_vectors"
    __table_args__ = {"schema": SCHEMA_NAME}

    id = Column(Integer, primary_key=True)
    chunk_id = Column(Integer, ForeignKey(f"{SCHEMA_NAME}.description_chunks.id"), index=True)
    embedding = Column(JSON)
    normalized_embedding = Column(JSON)


def get_engine_from_env():
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        raise EnvironmentError("DATABASE_URL environment variable must be set.")
    return create_engine(db_url, future=True)


SessionLocal = sessionmaker(bind=get_engine_from_env())


def init_db():
    engine = get_engine_from_env()
    Base.metadata.create_all(engine)


