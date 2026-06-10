from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class GhostLevelHistory(Base):
    __tablename__ = "ghost_level_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    score_id = Column(Integer)
    old_wpm = Column(Float)
    new_wpm = Column(Float)
    leveled_by_handle = Column(String, nullable=True)
    created_at_dt = Column(DateTime, server_default=text_sql("now()"))


class GhostState(Base):
    __tablename__ = "ghost_state"

    id = Column(Integer, primary_key=True, autoincrement=True)
    current_wpm = Column(Float)
    total_scores_counted = Column(Integer)
    leveled_by_handle = Column(String, nullable=True)
    last_leveled_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Prompts(Base):
    __tablename__ = "prompts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    content = Column(String)
    category = Column(String)
    word_count = Column(Integer)
    is_active = Column(Integer)


class Scores(Base):
    __tablename__ = "scores"

    id = Column(Integer, primary_key=True, autoincrement=True)
    prompt_id = Column(Integer)
    player_handle = Column(String, nullable=True)
    wpm = Column(Integer)
    accuracy = Column(Float)
    characters_typed = Column(Integer)
    errors = Column(Integer)
    created_at_dt = Column(DateTime, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


