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




class Badges(Base):
    __tablename__ = "badges"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    description = Column(String, nullable=True)
    icon_url = Column(String, nullable=True)
    badge_type = Column(String)
    xp_value = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ClassroomEnrollments(Base):
    __tablename__ = "classroom_enrollments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    classroom_id = Column(Integer)
    student_id = Column(Integer)
    enrolled_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Classrooms(Base):
    __tablename__ = "classrooms"

    id = Column(Integer, primary_key=True, autoincrement=True)
    teacher_id = Column(Integer)
    name = Column(String)
    join_code = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ParentChildLinks(Base):
    __tablename__ = "parent_child_links"

    id = Column(Integer, primary_key=True, autoincrement=True)
    parent_id = Column(Integer)
    child_id = Column(Integer)
    invite_code = Column(String, nullable=True)
    linked_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String)
    role = Column(String)
    grade_level = Column(Integer, nullable=True)
    avatar_url = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Progress(Base):
    __tablename__ = "progress"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    quest_id = Column(Integer)
    mastery_score = Column(Integer)
    xp_earned = Column(Integer)
    attempts = Column(Integer)
    last_attempted_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    completed = Column(Integer)
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class QuestAssignments(Base):
    __tablename__ = "quest_assignments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    classroom_id = Column(Integer)
    quest_id = Column(Integer)
    assigned_by = Column(Integer)
    due_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    assigned_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class QuestionAttempts(Base):
    __tablename__ = "question_attempts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    question_id = Column(Integer)
    is_correct = Column(Integer)
    hints_used = Column(Integer)
    solution_viewed = Column(Integer)
    time_spent_seconds = Column(Integer, nullable=True)
    attempted_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Questions(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    quest_id = Column(Integer)
    content = Column(String)
    question_type = Column(String)
    options = Column(String, nullable=True)
    correct_answer = Column(String)
    hint = Column(String, nullable=True)
    difficulty_weight = Column(Float, nullable=True)
    explanation = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Quests(Base):
    __tablename__ = "quests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String)
    description = Column(String, nullable=True)
    topic = Column(String)
    grade_level = Column(Integer)
    difficulty = Column(Integer)
    xp_reward = Column(Integer)
    total_questions = Column(Integer)
    is_published = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserBadges(Base):
    __tablename__ = "user_badges"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    badge_id = Column(Integer)
    earned_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserStreaks(Base):
    __tablename__ = "user_streaks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    current_streak = Column(Integer)
    longest_streak = Column(Integer)
    last_activity_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


