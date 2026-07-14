from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_classrooms(
    request: Request,
    db: Session,
):

    query = db.query(models.Classrooms)

    classrooms_all = query.all()
    classrooms_all = (
        [new_data.to_dict() for new_data in classrooms_all]
        if classrooms_all
        else classrooms_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"classrooms_all": classrooms_all},
    }
    return res


async def get_classroom_enrollments(
    request: Request,
    db: Session,
):

    query = db.query(models.ClassroomEnrollments)

    classroom_enrollments_all = query.all()
    classroom_enrollments_all = (
        [new_data.to_dict() for new_data in classroom_enrollments_all]
        if classroom_enrollments_all
        else classroom_enrollments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"classroom_enrollments_all": classroom_enrollments_all},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_question_attempts(
    request: Request,
    db: Session,
):

    query = db.query(models.QuestionAttempts)

    question_attempts_all = query.all()
    question_attempts_all = (
        [new_data.to_dict() for new_data in question_attempts_all]
        if question_attempts_all
        else question_attempts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"question_attempts_all": question_attempts_all},
    }
    return res


async def get_parent_child_links(
    request: Request,
    db: Session,
):

    query = db.query(models.ParentChildLinks)

    parent_child_links_all = query.all()
    parent_child_links_all = (
        [new_data.to_dict() for new_data in parent_child_links_all]
        if parent_child_links_all
        else parent_child_links_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parent_child_links_all": parent_child_links_all},
    }
    return res


async def get_progress(
    request: Request,
    db: Session,
):

    query = db.query(models.Progress)

    progress_all = query.all()
    progress_all = (
        [new_data.to_dict() for new_data in progress_all]
        if progress_all
        else progress_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"progress_all": progress_all},
    }
    return res


async def get_badges(
    request: Request,
    db: Session,
):

    query = db.query(models.Badges)

    badges_all = query.all()
    badges_all = (
        [new_data.to_dict() for new_data in badges_all] if badges_all else badges_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"badges_all": badges_all},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """1O4J4tR-0M8p28olmzbN0ADwrx83_41ZAr4m6GE6h5A="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_quests(
    request: Request,
    db: Session,
):

    query = db.query(models.Quests)

    quests_all = query.all()
    quests_all = (
        [new_data.to_dict() for new_data in quests_all] if quests_all else quests_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quests_all": quests_all},
    }
    return res


async def get_user_badges(
    request: Request,
    db: Session,
):

    query = db.query(models.UserBadges)

    user_badges_all = query.all()
    user_badges_all = (
        [new_data.to_dict() for new_data in user_badges_all]
        if user_badges_all
        else user_badges_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_all": user_badges_all},
    }
    return res


async def get_user_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserBadges)
    query = query.filter(and_(models.UserBadges.id == id))

    user_badges_one = query.first()

    user_badges_one = (
        (
            user_badges_one.to_dict()
            if hasattr(user_badges_one, "to_dict")
            else vars(user_badges_one)
        )
        if user_badges_one
        else user_badges_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_one": user_badges_one},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_questions(
    request: Request,
    db: Session,
):

    query = db.query(models.Questions)

    questions_all = query.all()
    questions_all = (
        [new_data.to_dict() for new_data in questions_all]
        if questions_all
        else questions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"questions_all": questions_all},
    }
    return res


async def get_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Questions)
    query = query.filter(and_(models.Questions.id == id))

    questions_one = query.first()

    questions_one = (
        (
            questions_one.to_dict()
            if hasattr(questions_one, "to_dict")
            else vars(questions_one)
        )
        if questions_one
        else questions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"questions_one": questions_one},
    }
    return res


async def get_user_streaks(
    request: Request,
    db: Session,
):

    query = db.query(models.UserStreaks)

    user_streaks_all = query.all()
    user_streaks_all = (
        [new_data.to_dict() for new_data in user_streaks_all]
        if user_streaks_all
        else user_streaks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_streaks_all": user_streaks_all},
    }
    return res


async def get_user_streaks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserStreaks)
    query = query.filter(and_(models.UserStreaks.id == id))

    user_streaks_one = query.first()

    user_streaks_one = (
        (
            user_streaks_one.to_dict()
            if hasattr(user_streaks_one, "to_dict")
            else vars(user_streaks_one)
        )
        if user_streaks_one
        else user_streaks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_streaks_one": user_streaks_one},
    }
    return res


async def post_user_streaks(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserStreaks,
):
    user_id: Union[int, float] = raw_data.user_id
    current_streak: Union[int, float] = raw_data.current_streak
    longest_streak: Union[int, float] = raw_data.longest_streak
    last_activity_date_dt: str = convert_to_datetime(raw_data.last_activity_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "last_activity_date_dt": last_activity_date_dt,
    }
    new_user_streaks = models.UserStreaks(**record_to_be_added)
    db.add(new_user_streaks)
    db.commit()
    db.refresh(new_user_streaks)
    user_streaks_inserted_record = new_user_streaks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_streaks_inserted_record": user_streaks_inserted_record},
    }
    return res


async def put_user_streaks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserStreaksId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    current_streak: Union[int, float] = raw_data.current_streak
    longest_streak: Union[int, float] = raw_data.longest_streak
    last_activity_date_dt: str = convert_to_datetime(raw_data.last_activity_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserStreaks)
    query = query.filter(and_(models.UserStreaks.id == id))
    user_streaks_edited_record = query.first()

    if user_streaks_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "current_streak": current_streak,
            "longest_streak": longest_streak,
            "last_activity_date_dt": last_activity_date_dt,
        }.items():
            setattr(user_streaks_edited_record, key, value)

        db.commit()

        db.refresh(user_streaks_edited_record)

        user_streaks_edited_record = (
            user_streaks_edited_record.to_dict()
            if hasattr(user_streaks_edited_record, "to_dict")
            else vars(user_streaks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_streaks_edited_record": user_streaks_edited_record},
    }
    return res


async def post_user_badges(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserBadges,
):
    user_id: Union[int, float] = raw_data.user_id
    badge_id: Union[int, float] = raw_data.badge_id
    earned_at_dt: str = convert_to_datetime(raw_data.earned_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "badge_id": badge_id,
        "earned_at_dt": earned_at_dt,
    }
    new_user_badges = models.UserBadges(**record_to_be_added)
    db.add(new_user_badges)
    db.commit()
    db.refresh(new_user_badges)
    user_badges_inserted_record = new_user_badges.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_inserted_record": user_badges_inserted_record},
    }
    return res


async def put_user_badges_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserBadgesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    badge_id: Union[int, float] = raw_data.badge_id
    earned_at_dt: str = convert_to_datetime(raw_data.earned_at_dt)

    query = db.query(models.UserBadges)
    query = query.filter(and_(models.UserBadges.id == id))
    user_badges_edited_record = query.first()

    if user_badges_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "badge_id": badge_id,
            "earned_at_dt": earned_at_dt,
        }.items():
            setattr(user_badges_edited_record, key, value)

        db.commit()

        db.refresh(user_badges_edited_record)

        user_badges_edited_record = (
            user_badges_edited_record.to_dict()
            if hasattr(user_badges_edited_record, "to_dict")
            else vars(user_badges_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_edited_record": user_badges_edited_record},
    }
    return res


async def delete_user_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserBadges)
    query = query.filter(and_(models.UserBadges.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_badges_deleted = record_to_delete.to_dict()
    else:
        user_badges_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_deleted": user_badges_deleted},
    }
    return res


async def get_quest_assignments(
    request: Request,
    db: Session,
):

    query = db.query(models.QuestAssignments)

    quest_assignments_all = query.all()
    quest_assignments_all = (
        [new_data.to_dict() for new_data in quest_assignments_all]
        if quest_assignments_all
        else quest_assignments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quest_assignments_all": quest_assignments_all},
    }
    return res


async def post_questions(
    request: Request,
    db: Session,
    raw_data: schemas.PostQuestions,
):
    quest_id: Union[int, float] = raw_data.quest_id
    content: str = raw_data.content
    question_type: str = raw_data.question_type
    options: str = raw_data.options
    correct_answer: str = raw_data.correct_answer
    hint: str = raw_data.hint
    difficulty_weight: float = raw_data.difficulty_weight
    explanation: str = raw_data.explanation
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "hint": hint,
        "content": content,
        "options": options,
        "quest_id": quest_id,
        "explanation": explanation,
        "created_at_dt": created_at_dt,
        "question_type": question_type,
        "updated_at_dt": updated_at_dt,
        "correct_answer": correct_answer,
        "difficulty_weight": difficulty_weight,
    }
    new_questions = models.Questions(**record_to_be_added)
    db.add(new_questions)
    db.commit()
    db.refresh(new_questions)
    questions_inserted_record = new_questions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"questions_inserted_record": questions_inserted_record},
    }
    return res


async def put_questions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutQuestionsId,
):
    id: str = raw_data.id
    quest_id: Union[int, float] = raw_data.quest_id
    content: str = raw_data.content
    question_type: str = raw_data.question_type
    options: str = raw_data.options
    correct_answer: str = raw_data.correct_answer
    hint: str = raw_data.hint
    difficulty_weight: float = raw_data.difficulty_weight
    explanation: str = raw_data.explanation
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Questions)
    query = query.filter(and_(models.Questions.id == id))
    questions_edited_record = query.first()

    if questions_edited_record:
        for key, value in {
            "id": id,
            "hint": hint,
            "content": content,
            "options": options,
            "quest_id": quest_id,
            "explanation": explanation,
            "created_at_dt": created_at_dt,
            "question_type": question_type,
            "updated_at_dt": updated_at_dt,
            "correct_answer": correct_answer,
            "difficulty_weight": difficulty_weight,
        }.items():
            setattr(questions_edited_record, key, value)

        db.commit()

        db.refresh(questions_edited_record)

        questions_edited_record = (
            questions_edited_record.to_dict()
            if hasattr(questions_edited_record, "to_dict")
            else vars(questions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"questions_edited_record": questions_edited_record},
    }
    return res


async def delete_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Questions)
    query = query.filter(and_(models.Questions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        questions_deleted = record_to_delete.to_dict()
    else:
        questions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"questions_deleted": questions_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """1O4J4tR-0M8p28olmzbN0ADwrx83_41ZAr4m6GE6h5A="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_quests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Quests)
    query = query.filter(and_(models.Quests.id == id))

    quests_one = query.first()

    quests_one = (
        (quests_one.to_dict() if hasattr(quests_one, "to_dict") else vars(quests_one))
        if quests_one
        else quests_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quests_one": quests_one},
    }
    return res


async def post_quests(
    request: Request,
    db: Session,
    raw_data: schemas.PostQuests,
):
    title: str = raw_data.title
    description: str = raw_data.description
    topic: str = raw_data.topic
    grade_level: Union[int, float] = raw_data.grade_level
    difficulty: Union[int, float] = raw_data.difficulty
    xp_reward: Union[int, float] = raw_data.xp_reward
    total_questions: Union[int, float] = raw_data.total_questions
    is_published: Union[int, float] = raw_data.is_published
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "topic": topic,
        "xp_reward": xp_reward,
        "difficulty": difficulty,
        "description": description,
        "grade_level": grade_level,
        "is_published": is_published,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "total_questions": total_questions,
    }
    new_quests = models.Quests(**record_to_be_added)
    db.add(new_quests)
    db.commit()
    db.refresh(new_quests)
    quests_inserted_record = new_quests.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quests_inserted_record": quests_inserted_record},
    }
    return res


async def put_quests_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutQuestsId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    description: str = raw_data.description
    topic: str = raw_data.topic
    grade_level: Union[int, float] = raw_data.grade_level
    difficulty: Union[int, float] = raw_data.difficulty
    xp_reward: Union[int, float] = raw_data.xp_reward
    total_questions: Union[int, float] = raw_data.total_questions
    is_published: Union[int, float] = raw_data.is_published
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Quests)
    query = query.filter(and_(models.Quests.id == id))
    quests_edited_record = query.first()

    if quests_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "topic": topic,
            "xp_reward": xp_reward,
            "difficulty": difficulty,
            "description": description,
            "grade_level": grade_level,
            "is_published": is_published,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "total_questions": total_questions,
        }.items():
            setattr(quests_edited_record, key, value)

        db.commit()

        db.refresh(quests_edited_record)

        quests_edited_record = (
            quests_edited_record.to_dict()
            if hasattr(quests_edited_record, "to_dict")
            else vars(quests_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quests_edited_record": quests_edited_record},
    }
    return res


async def delete_quests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Quests)
    query = query.filter(and_(models.Quests.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        quests_deleted = record_to_delete.to_dict()
    else:
        quests_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quests_deleted": quests_deleted},
    }
    return res


async def get_classrooms_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Classrooms)
    query = query.filter(and_(models.Classrooms.id == id))

    classrooms_one = query.first()

    classrooms_one = (
        (
            classrooms_one.to_dict()
            if hasattr(classrooms_one, "to_dict")
            else vars(classrooms_one)
        )
        if classrooms_one
        else classrooms_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"classrooms_one": classrooms_one},
    }
    return res


async def post_classrooms(
    request: Request,
    db: Session,
    raw_data: schemas.PostClassrooms,
):
    teacher_id: Union[int, float] = raw_data.teacher_id
    name: str = raw_data.name
    join_code: str = raw_data.join_code
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "join_code": join_code,
        "teacher_id": teacher_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_classrooms = models.Classrooms(**record_to_be_added)
    db.add(new_classrooms)
    db.commit()
    db.refresh(new_classrooms)
    classrooms_inserted_record = new_classrooms.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"classrooms_inserted_record": classrooms_inserted_record},
    }
    return res


async def put_classrooms_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutClassroomsId,
):
    id: str = raw_data.id
    teacher_id: Union[int, float] = raw_data.teacher_id
    name: str = raw_data.name
    join_code: str = raw_data.join_code
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Classrooms)
    query = query.filter(and_(models.Classrooms.id == id))
    classrooms_edited_record = query.first()

    if classrooms_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "join_code": join_code,
            "teacher_id": teacher_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(classrooms_edited_record, key, value)

        db.commit()

        db.refresh(classrooms_edited_record)

        classrooms_edited_record = (
            classrooms_edited_record.to_dict()
            if hasattr(classrooms_edited_record, "to_dict")
            else vars(classrooms_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"classrooms_edited_record": classrooms_edited_record},
    }
    return res


async def delete_classrooms_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Classrooms)
    query = query.filter(and_(models.Classrooms.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        classrooms_deleted = record_to_delete.to_dict()
    else:
        classrooms_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"classrooms_deleted": classrooms_deleted},
    }
    return res


async def get_quest_assignments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.QuestAssignments)
    query = query.filter(and_(models.QuestAssignments.id == id))

    quest_assignments_one = query.first()

    quest_assignments_one = (
        (
            quest_assignments_one.to_dict()
            if hasattr(quest_assignments_one, "to_dict")
            else vars(quest_assignments_one)
        )
        if quest_assignments_one
        else quest_assignments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quest_assignments_one": quest_assignments_one},
    }
    return res


async def post_quest_assignments(
    request: Request,
    db: Session,
    raw_data: schemas.PostQuestAssignments,
):
    classroom_id: Union[int, float] = raw_data.classroom_id
    quest_id: Union[int, float] = raw_data.quest_id
    assigned_by: Union[int, float] = raw_data.assigned_by
    due_date_dt: str = convert_to_datetime(raw_data.due_date_dt)
    assigned_at_dt: str = convert_to_datetime(raw_data.assigned_at_dt)

    record_to_be_added = {
        "quest_id": quest_id,
        "assigned_by": assigned_by,
        "due_date_dt": due_date_dt,
        "classroom_id": classroom_id,
        "assigned_at_dt": assigned_at_dt,
    }
    new_quest_assignments = models.QuestAssignments(**record_to_be_added)
    db.add(new_quest_assignments)
    db.commit()
    db.refresh(new_quest_assignments)
    quest_assignments_inserted_record = new_quest_assignments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "quest_assignments_inserted_record": quest_assignments_inserted_record
        },
    }
    return res


async def put_quest_assignments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutQuestAssignmentsId,
):
    id: str = raw_data.id
    classroom_id: Union[int, float] = raw_data.classroom_id
    quest_id: Union[int, float] = raw_data.quest_id
    assigned_by: Union[int, float] = raw_data.assigned_by
    due_date_dt: str = convert_to_datetime(raw_data.due_date_dt)
    assigned_at_dt: str = convert_to_datetime(raw_data.assigned_at_dt)

    query = db.query(models.QuestAssignments)
    query = query.filter(and_(models.QuestAssignments.id == id))
    quest_assignments_edited_record = query.first()

    if quest_assignments_edited_record:
        for key, value in {
            "id": id,
            "quest_id": quest_id,
            "assigned_by": assigned_by,
            "due_date_dt": due_date_dt,
            "classroom_id": classroom_id,
            "assigned_at_dt": assigned_at_dt,
        }.items():
            setattr(quest_assignments_edited_record, key, value)

        db.commit()

        db.refresh(quest_assignments_edited_record)

        quest_assignments_edited_record = (
            quest_assignments_edited_record.to_dict()
            if hasattr(quest_assignments_edited_record, "to_dict")
            else vars(quest_assignments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quest_assignments_edited_record": quest_assignments_edited_record},
    }
    return res


async def delete_quest_assignments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.QuestAssignments)
    query = query.filter(and_(models.QuestAssignments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        quest_assignments_deleted = record_to_delete.to_dict()
    else:
        quest_assignments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quest_assignments_deleted": quest_assignments_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJraW5nZGl3YWthcjc3N0BnbWFpbC5jb20iLCAidXNlcl9pZCI6ICIwYWU0NTM4NWZkZGE0NGFjYWIxMDc3MTllOTZkYjc1OSIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJEaXdha2FyRGl3YWthciIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4NDYyNjY5NSwgImV4cGlyeV90aW1lIjogMTc4NDYyNjY5NX3WXy5Q_AU7caNs_2ajH5K8GOsF9WFXi9ngMe4PbiL2091cFlZOvwLLWWX2wz1XIO4-hUdUMpx2EdUo0OQMqYcA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_eb6cf41cf23540f9bc3586c3a0b1b890",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_classroom_enrollments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ClassroomEnrollments)
    query = query.filter(and_(models.ClassroomEnrollments.id == id))

    classroom_enrollments_one = query.first()

    classroom_enrollments_one = (
        (
            classroom_enrollments_one.to_dict()
            if hasattr(classroom_enrollments_one, "to_dict")
            else vars(classroom_enrollments_one)
        )
        if classroom_enrollments_one
        else classroom_enrollments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"classroom_enrollments_one": classroom_enrollments_one},
    }
    return res


async def post_classroom_enrollments(
    request: Request,
    db: Session,
    raw_data: schemas.PostClassroomEnrollments,
):
    classroom_id: Union[int, float] = raw_data.classroom_id
    student_id: Union[int, float] = raw_data.student_id
    enrolled_at_dt: str = convert_to_datetime(raw_data.enrolled_at_dt)

    record_to_be_added = {
        "student_id": student_id,
        "classroom_id": classroom_id,
        "enrolled_at_dt": enrolled_at_dt,
    }
    new_classroom_enrollments = models.ClassroomEnrollments(**record_to_be_added)
    db.add(new_classroom_enrollments)
    db.commit()
    db.refresh(new_classroom_enrollments)
    classroom_enrollments_inserted_record = new_classroom_enrollments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "classroom_enrollments_inserted_record": classroom_enrollments_inserted_record
        },
    }
    return res


async def put_classroom_enrollments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutClassroomEnrollmentsId,
):
    id: str = raw_data.id
    classroom_id: Union[int, float] = raw_data.classroom_id
    student_id: Union[int, float] = raw_data.student_id
    enrolled_at_dt: str = convert_to_datetime(raw_data.enrolled_at_dt)

    query = db.query(models.ClassroomEnrollments)
    query = query.filter(and_(models.ClassroomEnrollments.id == id))
    classroom_enrollments_edited_record = query.first()

    if classroom_enrollments_edited_record:
        for key, value in {
            "id": id,
            "student_id": student_id,
            "classroom_id": classroom_id,
            "enrolled_at_dt": enrolled_at_dt,
        }.items():
            setattr(classroom_enrollments_edited_record, key, value)

        db.commit()

        db.refresh(classroom_enrollments_edited_record)

        classroom_enrollments_edited_record = (
            classroom_enrollments_edited_record.to_dict()
            if hasattr(classroom_enrollments_edited_record, "to_dict")
            else vars(classroom_enrollments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "classroom_enrollments_edited_record": classroom_enrollments_edited_record
        },
    }
    return res


async def delete_classroom_enrollments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ClassroomEnrollments)
    query = query.filter(and_(models.ClassroomEnrollments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        classroom_enrollments_deleted = record_to_delete.to_dict()
    else:
        classroom_enrollments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"classroom_enrollments_deleted": classroom_enrollments_deleted},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    role: str = raw_data.role
    grade_level: Union[int, float] = raw_data.grade_level
    avatar_url: str = raw_data.avatar_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "role": role,
        "user_id": user_id,
        "avatar_url": avatar_url,
        "grade_level": grade_level,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    role: str = raw_data.role
    grade_level: Union[int, float] = raw_data.grade_level
    avatar_url: str = raw_data.avatar_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "role": role,
            "user_id": user_id,
            "avatar_url": avatar_url,
            "grade_level": grade_level,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_question_attempts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.QuestionAttempts)
    query = query.filter(and_(models.QuestionAttempts.id == id))

    question_attempts_one = query.first()

    question_attempts_one = (
        (
            question_attempts_one.to_dict()
            if hasattr(question_attempts_one, "to_dict")
            else vars(question_attempts_one)
        )
        if question_attempts_one
        else question_attempts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"question_attempts_one": question_attempts_one},
    }
    return res


async def post_question_attempts(
    request: Request,
    db: Session,
    raw_data: schemas.PostQuestionAttempts,
):
    user_id: Union[int, float] = raw_data.user_id
    question_id: Union[int, float] = raw_data.question_id
    is_correct: Union[int, float] = raw_data.is_correct
    hints_used: Union[int, float] = raw_data.hints_used
    solution_viewed: Union[int, float] = raw_data.solution_viewed
    time_spent_seconds: Union[int, float] = raw_data.time_spent_seconds
    attempted_at_dt: str = convert_to_datetime(raw_data.attempted_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "hints_used": hints_used,
        "is_correct": is_correct,
        "question_id": question_id,
        "attempted_at_dt": attempted_at_dt,
        "solution_viewed": solution_viewed,
        "time_spent_seconds": time_spent_seconds,
    }
    new_question_attempts = models.QuestionAttempts(**record_to_be_added)
    db.add(new_question_attempts)
    db.commit()
    db.refresh(new_question_attempts)
    question_attempts_inserted_record = new_question_attempts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "question_attempts_inserted_record": question_attempts_inserted_record
        },
    }
    return res


async def put_question_attempts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutQuestionAttemptsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    question_id: Union[int, float] = raw_data.question_id
    is_correct: Union[int, float] = raw_data.is_correct
    hints_used: Union[int, float] = raw_data.hints_used
    solution_viewed: Union[int, float] = raw_data.solution_viewed
    time_spent_seconds: Union[int, float] = raw_data.time_spent_seconds
    attempted_at_dt: str = convert_to_datetime(raw_data.attempted_at_dt)

    query = db.query(models.QuestionAttempts)
    query = query.filter(and_(models.QuestionAttempts.id == id))
    question_attempts_edited_record = query.first()

    if question_attempts_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "hints_used": hints_used,
            "is_correct": is_correct,
            "question_id": question_id,
            "attempted_at_dt": attempted_at_dt,
            "solution_viewed": solution_viewed,
            "time_spent_seconds": time_spent_seconds,
        }.items():
            setattr(question_attempts_edited_record, key, value)

        db.commit()

        db.refresh(question_attempts_edited_record)

        question_attempts_edited_record = (
            question_attempts_edited_record.to_dict()
            if hasattr(question_attempts_edited_record, "to_dict")
            else vars(question_attempts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"question_attempts_edited_record": question_attempts_edited_record},
    }
    return res


async def delete_question_attempts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.QuestionAttempts)
    query = query.filter(and_(models.QuestionAttempts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        question_attempts_deleted = record_to_delete.to_dict()
    else:
        question_attempts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"question_attempts_deleted": question_attempts_deleted},
    }
    return res


async def get_parent_child_links_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ParentChildLinks)
    query = query.filter(and_(models.ParentChildLinks.id == id))

    parent_child_links_one = query.first()

    parent_child_links_one = (
        (
            parent_child_links_one.to_dict()
            if hasattr(parent_child_links_one, "to_dict")
            else vars(parent_child_links_one)
        )
        if parent_child_links_one
        else parent_child_links_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parent_child_links_one": parent_child_links_one},
    }
    return res


async def post_parent_child_links(
    request: Request,
    db: Session,
    raw_data: schemas.PostParentChildLinks,
):
    parent_id: Union[int, float] = raw_data.parent_id
    child_id: Union[int, float] = raw_data.child_id
    invite_code: str = raw_data.invite_code
    linked_at_dt: str = convert_to_datetime(raw_data.linked_at_dt)

    record_to_be_added = {
        "child_id": child_id,
        "parent_id": parent_id,
        "invite_code": invite_code,
        "linked_at_dt": linked_at_dt,
    }
    new_parent_child_links = models.ParentChildLinks(**record_to_be_added)
    db.add(new_parent_child_links)
    db.commit()
    db.refresh(new_parent_child_links)
    parent_child_links_inserted_record = new_parent_child_links.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "parent_child_links_inserted_record": parent_child_links_inserted_record
        },
    }
    return res


async def put_parent_child_links_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutParentChildLinksId,
):
    id: str = raw_data.id
    parent_id: Union[int, float] = raw_data.parent_id
    child_id: Union[int, float] = raw_data.child_id
    invite_code: str = raw_data.invite_code
    linked_at_dt: str = convert_to_datetime(raw_data.linked_at_dt)

    query = db.query(models.ParentChildLinks)
    query = query.filter(and_(models.ParentChildLinks.id == id))
    parent_child_links_edited_record = query.first()

    if parent_child_links_edited_record:
        for key, value in {
            "id": id,
            "child_id": child_id,
            "parent_id": parent_id,
            "invite_code": invite_code,
            "linked_at_dt": linked_at_dt,
        }.items():
            setattr(parent_child_links_edited_record, key, value)

        db.commit()

        db.refresh(parent_child_links_edited_record)

        parent_child_links_edited_record = (
            parent_child_links_edited_record.to_dict()
            if hasattr(parent_child_links_edited_record, "to_dict")
            else vars(parent_child_links_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parent_child_links_edited_record": parent_child_links_edited_record},
    }
    return res


async def delete_parent_child_links_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ParentChildLinks)
    query = query.filter(and_(models.ParentChildLinks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        parent_child_links_deleted = record_to_delete.to_dict()
    else:
        parent_child_links_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parent_child_links_deleted": parent_child_links_deleted},
    }
    return res


async def get_progress_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Progress)
    query = query.filter(and_(models.Progress.id == id))

    progress_one = query.first()

    progress_one = (
        (
            progress_one.to_dict()
            if hasattr(progress_one, "to_dict")
            else vars(progress_one)
        )
        if progress_one
        else progress_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"progress_one": progress_one},
    }
    return res


async def post_progress(
    request: Request,
    db: Session,
    raw_data: schemas.PostProgress,
):
    user_id: Union[int, float] = raw_data.user_id
    quest_id: Union[int, float] = raw_data.quest_id
    mastery_score: Union[int, float] = raw_data.mastery_score
    xp_earned: Union[int, float] = raw_data.xp_earned
    attempts: Union[int, float] = raw_data.attempts
    last_attempted_at_dt: str = convert_to_datetime(raw_data.last_attempted_at_dt)
    completed: Union[int, float] = raw_data.completed
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "attempts": attempts,
        "quest_id": quest_id,
        "completed": completed,
        "xp_earned": xp_earned,
        "created_at_dt": created_at_dt,
        "mastery_score": mastery_score,
        "updated_at_dt": updated_at_dt,
        "completed_at_dt": completed_at_dt,
        "last_attempted_at_dt": last_attempted_at_dt,
    }
    new_progress = models.Progress(**record_to_be_added)
    db.add(new_progress)
    db.commit()
    db.refresh(new_progress)
    progress_inserted_record = new_progress.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"progress_inserted_record": progress_inserted_record},
    }
    return res


async def put_progress_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProgressId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    quest_id: Union[int, float] = raw_data.quest_id
    mastery_score: Union[int, float] = raw_data.mastery_score
    xp_earned: Union[int, float] = raw_data.xp_earned
    attempts: Union[int, float] = raw_data.attempts
    last_attempted_at_dt: str = convert_to_datetime(raw_data.last_attempted_at_dt)
    completed: Union[int, float] = raw_data.completed
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Progress)
    query = query.filter(and_(models.Progress.id == id))
    progress_edited_record = query.first()

    if progress_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "attempts": attempts,
            "quest_id": quest_id,
            "completed": completed,
            "xp_earned": xp_earned,
            "created_at_dt": created_at_dt,
            "mastery_score": mastery_score,
            "updated_at_dt": updated_at_dt,
            "completed_at_dt": completed_at_dt,
            "last_attempted_at_dt": last_attempted_at_dt,
        }.items():
            setattr(progress_edited_record, key, value)

        db.commit()

        db.refresh(progress_edited_record)

        progress_edited_record = (
            progress_edited_record.to_dict()
            if hasattr(progress_edited_record, "to_dict")
            else vars(progress_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"progress_edited_record": progress_edited_record},
    }
    return res


async def delete_progress_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Progress)
    query = query.filter(and_(models.Progress.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        progress_deleted = record_to_delete.to_dict()
    else:
        progress_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"progress_deleted": progress_deleted},
    }
    return res


async def get_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Badges)
    query = query.filter(and_(models.Badges.id == id))

    badges_one = query.first()

    badges_one = (
        (badges_one.to_dict() if hasattr(badges_one, "to_dict") else vars(badges_one))
        if badges_one
        else badges_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"badges_one": badges_one},
    }
    return res


async def post_badges(
    request: Request,
    db: Session,
    raw_data: schemas.PostBadges,
):
    name: str = raw_data.name
    description: str = raw_data.description
    icon_url: str = raw_data.icon_url
    badge_type: str = raw_data.badge_type
    xp_value: Union[int, float] = raw_data.xp_value
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "icon_url": icon_url,
        "xp_value": xp_value,
        "badge_type": badge_type,
        "description": description,
        "created_at_dt": created_at_dt,
    }
    new_badges = models.Badges(**record_to_be_added)
    db.add(new_badges)
    db.commit()
    db.refresh(new_badges)
    badges_inserted_record = new_badges.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"badges_inserted_record": badges_inserted_record},
    }
    return res


async def put_badges_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBadgesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    description: str = raw_data.description
    icon_url: str = raw_data.icon_url
    badge_type: str = raw_data.badge_type
    xp_value: Union[int, float] = raw_data.xp_value
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Badges)
    query = query.filter(and_(models.Badges.id == id))
    badges_edited_record = query.first()

    if badges_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "icon_url": icon_url,
            "xp_value": xp_value,
            "badge_type": badge_type,
            "description": description,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(badges_edited_record, key, value)

        db.commit()

        db.refresh(badges_edited_record)

        badges_edited_record = (
            badges_edited_record.to_dict()
            if hasattr(badges_edited_record, "to_dict")
            else vars(badges_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"badges_edited_record": badges_edited_record},
    }
    return res


async def delete_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Badges)
    query = query.filter(and_(models.Badges.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        badges_deleted = record_to_delete.to_dict()
    else:
        badges_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"badges_deleted": badges_deleted},
    }
    return res


async def delete_user_streaks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserStreaks)
    query = query.filter(and_(models.UserStreaks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_streaks_deleted = record_to_delete.to_dict()
    else:
        user_streaks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_streaks_deleted": user_streaks_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """1O4J4tR-0M8p28olmzbN0ADwrx83_41ZAr4m6GE6h5A=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
