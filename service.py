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


async def get_ghost_state(
    request: Request,
    db: Session,
):

    query = db.query(models.GhostState)

    ghost_state_all = query.all()
    ghost_state_all = (
        [new_data.to_dict() for new_data in ghost_state_all]
        if ghost_state_all
        else ghost_state_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghost_state_all": ghost_state_all},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJrcml0aGlrbmFyYXlhbmFrb3RoYUBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICJjNTA2NDk5YWYxNTc0YmEzYjUxMjZhMzM0MWIwMzM4OSIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJLb3RoYUtyaXRoaWsiLCAic2lnbnVwX3F1ZXN0aW9uIjogMCwgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODE2NjgwNTQsICJleHBpcnlfdGltZSI6IDE3ODE2NjgwNTR98mDJ3sKqQ8O_ATR70AXqYpBgVEV_MOhoOvo-kKu_WsLz7oO_VJv43AoAoNnn9gL6giROuAiPsBdKY2IBMlfODQ",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_d288f3a770ea4052a6e6334e7840e79a",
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


async def get_prompts(
    request: Request,
    db: Session,
):

    query = db.query(models.Prompts)

    prompts_all = query.all()
    prompts_all = (
        [new_data.to_dict() for new_data in prompts_all] if prompts_all else prompts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prompts_all": prompts_all},
    }
    return res


async def get_prompts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Prompts)
    query = query.filter(and_(models.Prompts.id == id))

    prompts_one = query.first()

    prompts_one = (
        (
            prompts_one.to_dict()
            if hasattr(prompts_one, "to_dict")
            else vars(prompts_one)
        )
        if prompts_one
        else prompts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prompts_one": prompts_one},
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

    secret_key = """VRuTedcb-Q_5XV3JPUPz97T_kFFMWno6m2x7q1Rp-IY="""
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


async def get_ghost_level_history(
    request: Request,
    db: Session,
):

    query = db.query(models.GhostLevelHistory)

    ghost_level_history_all = query.all()
    ghost_level_history_all = (
        [new_data.to_dict() for new_data in ghost_level_history_all]
        if ghost_level_history_all
        else ghost_level_history_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghost_level_history_all": ghost_level_history_all},
    }
    return res


async def get_ghost_level_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GhostLevelHistory)
    query = query.filter(and_(models.GhostLevelHistory.id == id))

    ghost_level_history_one = query.first()

    ghost_level_history_one = (
        (
            ghost_level_history_one.to_dict()
            if hasattr(ghost_level_history_one, "to_dict")
            else vars(ghost_level_history_one)
        )
        if ghost_level_history_one
        else ghost_level_history_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghost_level_history_one": ghost_level_history_one},
    }
    return res


async def post_ghost_level_history(
    request: Request,
    db: Session,
    raw_data: schemas.PostGhostLevelHistory,
):
    score_id: Union[int, float] = raw_data.score_id
    old_wpm: float = raw_data.old_wpm
    new_wpm: float = raw_data.new_wpm
    leveled_by_handle: str = raw_data.leveled_by_handle
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "new_wpm": new_wpm,
        "old_wpm": old_wpm,
        "score_id": score_id,
        "created_at_dt": created_at_dt,
        "leveled_by_handle": leveled_by_handle,
    }
    new_ghost_level_history = models.GhostLevelHistory(**record_to_be_added)
    db.add(new_ghost_level_history)
    db.commit()
    db.refresh(new_ghost_level_history)
    ghost_level_history_inserted_record = new_ghost_level_history.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "ghost_level_history_inserted_record": ghost_level_history_inserted_record
        },
    }
    return res


async def get_ghost_state_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GhostState)
    query = query.filter(and_(models.GhostState.id == id))

    ghost_state_one = query.first()

    ghost_state_one = (
        (
            ghost_state_one.to_dict()
            if hasattr(ghost_state_one, "to_dict")
            else vars(ghost_state_one)
        )
        if ghost_state_one
        else ghost_state_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghost_state_one": ghost_state_one},
    }
    return res


async def post_ghost_state(
    request: Request,
    db: Session,
    raw_data: schemas.PostGhostState,
):
    current_wpm: float = raw_data.current_wpm
    total_scores_counted: Union[int, float] = raw_data.total_scores_counted
    leveled_by_handle: str = raw_data.leveled_by_handle
    last_leveled_at_dt: str = convert_to_datetime(raw_data.last_leveled_at_dt)

    record_to_be_added = {
        "current_wpm": current_wpm,
        "leveled_by_handle": leveled_by_handle,
        "last_leveled_at_dt": last_leveled_at_dt,
        "total_scores_counted": total_scores_counted,
    }
    new_ghost_state = models.GhostState(**record_to_be_added)
    db.add(new_ghost_state)
    db.commit()
    db.refresh(new_ghost_state)
    ghost_state_inserted_record = new_ghost_state.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghost_state_inserted_record": ghost_state_inserted_record},
    }
    return res


async def put_ghost_state_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGhostStateId,
):
    id: str = raw_data.id
    current_wpm: float = raw_data.current_wpm
    total_scores_counted: Union[int, float] = raw_data.total_scores_counted
    leveled_by_handle: str = raw_data.leveled_by_handle
    last_leveled_at_dt: str = convert_to_datetime(raw_data.last_leveled_at_dt)

    query = db.query(models.GhostState)
    query = query.filter(and_(models.GhostState.id == id))
    ghost_state_edited_record = query.first()

    if ghost_state_edited_record:
        for key, value in {
            "id": id,
            "current_wpm": current_wpm,
            "leveled_by_handle": leveled_by_handle,
            "last_leveled_at_dt": last_leveled_at_dt,
            "total_scores_counted": total_scores_counted,
        }.items():
            setattr(ghost_state_edited_record, key, value)

        db.commit()

        db.refresh(ghost_state_edited_record)

        ghost_state_edited_record = (
            ghost_state_edited_record.to_dict()
            if hasattr(ghost_state_edited_record, "to_dict")
            else vars(ghost_state_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghost_state_edited_record": ghost_state_edited_record},
    }
    return res


async def delete_ghost_state_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GhostState)
    query = query.filter(and_(models.GhostState.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ghost_state_deleted = record_to_delete.to_dict()
    else:
        ghost_state_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghost_state_deleted": ghost_state_deleted},
    }
    return res


async def get_scores(
    request: Request,
    db: Session,
):

    query = db.query(models.Scores)

    scores_all = query.all()
    scores_all = (
        [new_data.to_dict() for new_data in scores_all] if scores_all else scores_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scores_all": scores_all},
    }
    return res


async def get_scores_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Scores)
    query = query.filter(and_(models.Scores.id == id))

    scores_one = query.first()

    scores_one = (
        (scores_one.to_dict() if hasattr(scores_one, "to_dict") else vars(scores_one))
        if scores_one
        else scores_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scores_one": scores_one},
    }
    return res


async def post_scores(
    request: Request,
    db: Session,
    raw_data: schemas.PostScores,
):
    prompt_id: Union[int, float] = raw_data.prompt_id
    player_handle: str = raw_data.player_handle
    wpm: Union[int, float] = raw_data.wpm
    accuracy: float = raw_data.accuracy
    characters_typed: Union[int, float] = raw_data.characters_typed
    errors: Union[int, float] = raw_data.errors
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "wpm": wpm,
        "errors": errors,
        "accuracy": accuracy,
        "prompt_id": prompt_id,
        "created_at_dt": created_at_dt,
        "player_handle": player_handle,
        "characters_typed": characters_typed,
    }
    new_scores = models.Scores(**record_to_be_added)
    db.add(new_scores)
    db.commit()
    db.refresh(new_scores)
    scores_inserted_record = new_scores.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scores_inserted_record": scores_inserted_record},
    }
    return res


async def put_scores_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutScoresId,
):
    id: str = raw_data.id
    prompt_id: Union[int, float] = raw_data.prompt_id
    player_handle: str = raw_data.player_handle
    wpm: Union[int, float] = raw_data.wpm
    accuracy: float = raw_data.accuracy
    characters_typed: Union[int, float] = raw_data.characters_typed
    errors: Union[int, float] = raw_data.errors
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Scores)
    query = query.filter(and_(models.Scores.id == id))
    scores_edited_record = query.first()

    if scores_edited_record:
        for key, value in {
            "id": id,
            "wpm": wpm,
            "errors": errors,
            "accuracy": accuracy,
            "prompt_id": prompt_id,
            "created_at_dt": created_at_dt,
            "player_handle": player_handle,
            "characters_typed": characters_typed,
        }.items():
            setattr(scores_edited_record, key, value)

        db.commit()

        db.refresh(scores_edited_record)

        scores_edited_record = (
            scores_edited_record.to_dict()
            if hasattr(scores_edited_record, "to_dict")
            else vars(scores_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scores_edited_record": scores_edited_record},
    }
    return res


async def delete_scores_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Scores)
    query = query.filter(and_(models.Scores.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        scores_deleted = record_to_delete.to_dict()
    else:
        scores_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scores_deleted": scores_deleted},
    }
    return res


async def put_ghost_level_history_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGhostLevelHistoryId,
):
    id: str = raw_data.id
    score_id: Union[int, float] = raw_data.score_id
    old_wpm: float = raw_data.old_wpm
    new_wpm: float = raw_data.new_wpm
    leveled_by_handle: str = raw_data.leveled_by_handle
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.GhostLevelHistory)
    query = query.filter(and_(models.GhostLevelHistory.id == id))
    ghost_level_history_edited_record = query.first()

    if ghost_level_history_edited_record:
        for key, value in {
            "id": id,
            "new_wpm": new_wpm,
            "old_wpm": old_wpm,
            "score_id": score_id,
            "created_at_dt": created_at_dt,
            "leveled_by_handle": leveled_by_handle,
        }.items():
            setattr(ghost_level_history_edited_record, key, value)

        db.commit()

        db.refresh(ghost_level_history_edited_record)

        ghost_level_history_edited_record = (
            ghost_level_history_edited_record.to_dict()
            if hasattr(ghost_level_history_edited_record, "to_dict")
            else vars(ghost_level_history_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "ghost_level_history_edited_record": ghost_level_history_edited_record
        },
    }
    return res


async def delete_ghost_level_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GhostLevelHistory)
    query = query.filter(and_(models.GhostLevelHistory.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ghost_level_history_deleted = record_to_delete.to_dict()
    else:
        ghost_level_history_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghost_level_history_deleted": ghost_level_history_deleted},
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


async def post_prompts(
    request: Request,
    db: Session,
    raw_data: schemas.PostPrompts,
):
    content: str = raw_data.content
    category: str = raw_data.category
    word_count: Union[int, float] = raw_data.word_count
    is_active: Union[int, float] = raw_data.is_active

    record_to_be_added = {
        "content": content,
        "category": category,
        "is_active": is_active,
        "word_count": word_count,
    }
    new_prompts = models.Prompts(**record_to_be_added)
    db.add(new_prompts)
    db.commit()
    db.refresh(new_prompts)
    prompts_inserted_record = new_prompts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prompts_inserted_record": prompts_inserted_record},
    }
    return res


async def put_prompts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPromptsId,
):
    id: str = raw_data.id
    content: str = raw_data.content
    category: str = raw_data.category
    word_count: Union[int, float] = raw_data.word_count
    is_active: Union[int, float] = raw_data.is_active

    query = db.query(models.Prompts)
    query = query.filter(and_(models.Prompts.id == id))
    prompts_edited_record = query.first()

    if prompts_edited_record:
        for key, value in {
            "id": id,
            "content": content,
            "category": category,
            "is_active": is_active,
            "word_count": word_count,
        }.items():
            setattr(prompts_edited_record, key, value)

        db.commit()

        db.refresh(prompts_edited_record)

        prompts_edited_record = (
            prompts_edited_record.to_dict()
            if hasattr(prompts_edited_record, "to_dict")
            else vars(prompts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prompts_edited_record": prompts_edited_record},
    }
    return res


async def delete_prompts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Prompts)
    query = query.filter(and_(models.Prompts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        prompts_deleted = record_to_delete.to_dict()
    else:
        prompts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prompts_deleted": prompts_deleted},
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

    secret_key = """VRuTedcb-Q_5XV3JPUPz97T_kFFMWno6m2x7q1Rp-IY="""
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
            """VRuTedcb-Q_5XV3JPUPz97T_kFFMWno6m2x7q1Rp-IY=""",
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
