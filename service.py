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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJuYXZuYXRoMTkuamFkaGF2QGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogIjdhMDlhMTkyYTJjMDQ2ODdiMzhmZjc1MDNjY2I4YTFiIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIk5hdm5hdGhKYWRoYXYiLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODMzNTM1NjksICJleHBpcnlfdGltZSI6IDE3ODMzNTM1Njl9sI6BY1dE7xWTb_nToa_Ns5cP_QL8zMELx40eNQsxMuJ6ySZN9SGJ2Xzfvl1H1yN1Bber2u0J6w_mJRv4XYsaDg",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_ecda68a6f5fe400598745902a22e0ae0",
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


async def get_game_rooms(
    request: Request,
    db: Session,
):

    query = db.query(models.GameRooms)

    game_rooms_all = query.all()
    game_rooms_all = (
        [new_data.to_dict() for new_data in game_rooms_all]
        if game_rooms_all
        else game_rooms_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_rooms_all": game_rooms_all},
    }
    return res


async def get_game_rooms_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameRooms)
    query = query.filter(and_(models.GameRooms.id == id))

    game_rooms_one = query.first()

    game_rooms_one = (
        (
            game_rooms_one.to_dict()
            if hasattr(game_rooms_one, "to_dict")
            else vars(game_rooms_one)
        )
        if game_rooms_one
        else game_rooms_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_rooms_one": game_rooms_one},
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

    secret_key = """kG9G_C0XGJfePVa9A_V6FckFwolem7yiKJeHlDpalo8="""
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


async def get_tournaments(
    request: Request,
    db: Session,
):

    query = db.query(models.Tournaments)

    tournaments_all = query.all()
    tournaments_all = (
        [new_data.to_dict() for new_data in tournaments_all]
        if tournaments_all
        else tournaments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tournaments_all": tournaments_all},
    }
    return res


async def get_tournaments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Tournaments)
    query = query.filter(and_(models.Tournaments.id == id))

    tournaments_one = query.first()

    tournaments_one = (
        (
            tournaments_one.to_dict()
            if hasattr(tournaments_one, "to_dict")
            else vars(tournaments_one)
        )
        if tournaments_one
        else tournaments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tournaments_one": tournaments_one},
    }
    return res


async def get_friendships(
    request: Request,
    db: Session,
):

    query = db.query(models.Friendships)

    friendships_all = query.all()
    friendships_all = (
        [new_data.to_dict() for new_data in friendships_all]
        if friendships_all
        else friendships_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"friendships_all": friendships_all},
    }
    return res


async def get_friendships_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Friendships)
    query = query.filter(and_(models.Friendships.id == id))

    friendships_one = query.first()

    friendships_one = (
        (
            friendships_one.to_dict()
            if hasattr(friendships_one, "to_dict")
            else vars(friendships_one)
        )
        if friendships_one
        else friendships_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"friendships_one": friendships_one},
    }
    return res


async def post_friendships(
    request: Request,
    db: Session,
    raw_data: schemas.PostFriendships,
):
    requester_id: Union[int, float] = raw_data.requester_id
    addressee_id: Union[int, float] = raw_data.addressee_id
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "addressee_id": addressee_id,
        "requester_id": requester_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_friendships = models.Friendships(**record_to_be_added)
    db.add(new_friendships)
    db.commit()
    db.refresh(new_friendships)
    friendships_inserted_record = new_friendships.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"friendships_inserted_record": friendships_inserted_record},
    }
    return res


async def put_friendships_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFriendshipsId,
):
    id: str = raw_data.id
    requester_id: Union[int, float] = raw_data.requester_id
    addressee_id: Union[int, float] = raw_data.addressee_id
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Friendships)
    query = query.filter(and_(models.Friendships.id == id))
    friendships_edited_record = query.first()

    if friendships_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "addressee_id": addressee_id,
            "requester_id": requester_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(friendships_edited_record, key, value)

        db.commit()

        db.refresh(friendships_edited_record)

        friendships_edited_record = (
            friendships_edited_record.to_dict()
            if hasattr(friendships_edited_record, "to_dict")
            else vars(friendships_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"friendships_edited_record": friendships_edited_record},
    }
    return res


async def get_games(
    request: Request,
    db: Session,
):

    query = db.query(models.Games)

    games_all = query.all()
    games_all = (
        [new_data.to_dict() for new_data in games_all] if games_all else games_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"games_all": games_all},
    }
    return res


async def get_games_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Games)
    query = query.filter(and_(models.Games.id == id))

    games_one = query.first()

    games_one = (
        (games_one.to_dict() if hasattr(games_one, "to_dict") else vars(games_one))
        if games_one
        else games_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"games_one": games_one},
    }
    return res


async def post_games(
    request: Request,
    db: Session,
    raw_data: schemas.PostGames,
):
    white_player_id: Union[int, float] = raw_data.white_player_id
    black_player_id: Union[int, float] = raw_data.black_player_id
    result: str = raw_data.result
    is_ai_game: Union[int, float] = raw_data.is_ai_game
    ai_difficulty_level: Union[int, float] = raw_data.ai_difficulty_level
    pgn_text: str = raw_data.pgn_text
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "result": result,
        "pgn_text": pgn_text,
        "is_ai_game": is_ai_game,
        "ended_at_dt": ended_at_dt,
        "created_at_dt": created_at_dt,
        "started_at_dt": started_at_dt,
        "black_player_id": black_player_id,
        "white_player_id": white_player_id,
        "ai_difficulty_level": ai_difficulty_level,
    }
    new_games = models.Games(**record_to_be_added)
    db.add(new_games)
    db.commit()
    db.refresh(new_games)
    games_inserted_record = new_games.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"games_inserted_record": games_inserted_record},
    }
    return res


async def post_game_rooms(
    request: Request,
    db: Session,
    raw_data: schemas.PostGameRooms,
):
    host_user_id: Union[int, float] = raw_data.host_user_id
    room_code: str = raw_data.room_code
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "room_code": room_code,
        "host_user_id": host_user_id,
        "created_at_dt": created_at_dt,
    }
    new_game_rooms = models.GameRooms(**record_to_be_added)
    db.add(new_game_rooms)
    db.commit()
    db.refresh(new_game_rooms)
    game_rooms_inserted_record = new_game_rooms.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_rooms_inserted_record": game_rooms_inserted_record},
    }
    return res


async def put_game_rooms_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGameRoomsId,
):
    id: str = raw_data.id
    host_user_id: Union[int, float] = raw_data.host_user_id
    room_code: str = raw_data.room_code
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.GameRooms)
    query = query.filter(and_(models.GameRooms.id == id))
    game_rooms_edited_record = query.first()

    if game_rooms_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "room_code": room_code,
            "host_user_id": host_user_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(game_rooms_edited_record, key, value)

        db.commit()

        db.refresh(game_rooms_edited_record)

        game_rooms_edited_record = (
            game_rooms_edited_record.to_dict()
            if hasattr(game_rooms_edited_record, "to_dict")
            else vars(game_rooms_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_rooms_edited_record": game_rooms_edited_record},
    }
    return res


async def delete_game_rooms_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameRooms)
    query = query.filter(and_(models.GameRooms.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        game_rooms_deleted = record_to_delete.to_dict()
    else:
        game_rooms_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_rooms_deleted": game_rooms_deleted},
    }
    return res


async def post_tournaments(
    request: Request,
    db: Session,
    raw_data: schemas.PostTournaments,
):
    name: str = raw_data.name
    creator_id: Union[int, float] = raw_data.creator_id
    status: str = raw_data.status
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    end_date_dt: str = convert_to_datetime(raw_data.end_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "status": status,
        "creator_id": creator_id,
        "end_date_dt": end_date_dt,
        "created_at_dt": created_at_dt,
        "start_date_dt": start_date_dt,
    }
    new_tournaments = models.Tournaments(**record_to_be_added)
    db.add(new_tournaments)
    db.commit()
    db.refresh(new_tournaments)
    tournaments_inserted_record = new_tournaments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tournaments_inserted_record": tournaments_inserted_record},
    }
    return res


async def put_tournaments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTournamentsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    creator_id: Union[int, float] = raw_data.creator_id
    status: str = raw_data.status
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    end_date_dt: str = convert_to_datetime(raw_data.end_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Tournaments)
    query = query.filter(and_(models.Tournaments.id == id))
    tournaments_edited_record = query.first()

    if tournaments_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "status": status,
            "creator_id": creator_id,
            "end_date_dt": end_date_dt,
            "created_at_dt": created_at_dt,
            "start_date_dt": start_date_dt,
        }.items():
            setattr(tournaments_edited_record, key, value)

        db.commit()

        db.refresh(tournaments_edited_record)

        tournaments_edited_record = (
            tournaments_edited_record.to_dict()
            if hasattr(tournaments_edited_record, "to_dict")
            else vars(tournaments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tournaments_edited_record": tournaments_edited_record},
    }
    return res


async def delete_tournaments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Tournaments)
    query = query.filter(and_(models.Tournaments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        tournaments_deleted = record_to_delete.to_dict()
    else:
        tournaments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tournaments_deleted": tournaments_deleted},
    }
    return res


async def delete_friendships_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Friendships)
    query = query.filter(and_(models.Friendships.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        friendships_deleted = record_to_delete.to_dict()
    else:
        friendships_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"friendships_deleted": friendships_deleted},
    }
    return res


async def get_tournament_participants(
    request: Request,
    db: Session,
):

    query = db.query(models.TournamentParticipants)

    tournament_participants_all = query.all()
    tournament_participants_all = (
        [new_data.to_dict() for new_data in tournament_participants_all]
        if tournament_participants_all
        else tournament_participants_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tournament_participants_all": tournament_participants_all},
    }
    return res


async def get_tournament_participants_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TournamentParticipants)
    query = query.filter(and_(models.TournamentParticipants.id == id))

    tournament_participants_one = query.first()

    tournament_participants_one = (
        (
            tournament_participants_one.to_dict()
            if hasattr(tournament_participants_one, "to_dict")
            else vars(tournament_participants_one)
        )
        if tournament_participants_one
        else tournament_participants_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tournament_participants_one": tournament_participants_one},
    }
    return res


async def post_tournament_participants(
    request: Request,
    db: Session,
    raw_data: schemas.PostTournamentParticipants,
):
    tournament_id: Union[int, float] = raw_data.tournament_id
    user_id: Union[int, float] = raw_data.user_id
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "joined_at_dt": joined_at_dt,
        "tournament_id": tournament_id,
    }
    new_tournament_participants = models.TournamentParticipants(**record_to_be_added)
    db.add(new_tournament_participants)
    db.commit()
    db.refresh(new_tournament_participants)
    tournament_participants_inserted_record = new_tournament_participants.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "tournament_participants_inserted_record": tournament_participants_inserted_record
        },
    }
    return res


async def put_tournament_participants_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTournamentParticipantsId,
):
    id: str = raw_data.id
    tournament_id: Union[int, float] = raw_data.tournament_id
    user_id: Union[int, float] = raw_data.user_id
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)

    query = db.query(models.TournamentParticipants)
    query = query.filter(and_(models.TournamentParticipants.id == id))
    tournament_participants_edited_record = query.first()

    if tournament_participants_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "joined_at_dt": joined_at_dt,
            "tournament_id": tournament_id,
        }.items():
            setattr(tournament_participants_edited_record, key, value)

        db.commit()

        db.refresh(tournament_participants_edited_record)

        tournament_participants_edited_record = (
            tournament_participants_edited_record.to_dict()
            if hasattr(tournament_participants_edited_record, "to_dict")
            else vars(tournament_participants_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "tournament_participants_edited_record": tournament_participants_edited_record
        },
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


async def delete_tournament_participants_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TournamentParticipants)
    query = query.filter(and_(models.TournamentParticipants.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        tournament_participants_deleted = record_to_delete.to_dict()
    else:
        tournament_participants_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tournament_participants_deleted": tournament_participants_deleted},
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
            """kG9G_C0XGJfePVa9A_V6FckFwolem7yiKJeHlDpalo8=""",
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


async def put_games_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGamesId,
):
    id: str = raw_data.id
    white_player_id: Union[int, float] = raw_data.white_player_id
    black_player_id: Union[int, float] = raw_data.black_player_id
    result: str = raw_data.result
    is_ai_game: Union[int, float] = raw_data.is_ai_game
    ai_difficulty_level: Union[int, float] = raw_data.ai_difficulty_level
    pgn_text: str = raw_data.pgn_text
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Games)
    query = query.filter(and_(models.Games.id == id))
    games_edited_record = query.first()

    if games_edited_record:
        for key, value in {
            "id": id,
            "result": result,
            "pgn_text": pgn_text,
            "is_ai_game": is_ai_game,
            "ended_at_dt": ended_at_dt,
            "created_at_dt": created_at_dt,
            "started_at_dt": started_at_dt,
            "black_player_id": black_player_id,
            "white_player_id": white_player_id,
            "ai_difficulty_level": ai_difficulty_level,
        }.items():
            setattr(games_edited_record, key, value)

        db.commit()

        db.refresh(games_edited_record)

        games_edited_record = (
            games_edited_record.to_dict()
            if hasattr(games_edited_record, "to_dict")
            else vars(games_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"games_edited_record": games_edited_record},
    }
    return res


async def delete_games_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Games)
    query = query.filter(and_(models.Games.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        games_deleted = record_to_delete.to_dict()
    else:
        games_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"games_deleted": games_deleted},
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
    username: str = raw_data.username
    rating: Union[int, float] = raw_data.rating
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "rating": rating,
        "user_id": user_id,
        "username": username,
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
    username: str = raw_data.username
    rating: Union[int, float] = raw_data.rating
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "rating": rating,
            "user_id": user_id,
            "username": username,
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

    secret_key = """kG9G_C0XGJfePVa9A_V6FckFwolem7yiKJeHlDpalo8="""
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
