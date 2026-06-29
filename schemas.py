from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Friendships(BaseModel):
    requester_id: Optional[Union[int, float]]=None
    addressee_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadFriendships(BaseModel):
    requester_id: Optional[Union[int, float]]=None
    addressee_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GameRooms(BaseModel):
    host_user_id: Optional[Union[int, float]]=None
    room_code: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadGameRooms(BaseModel):
    host_user_id: Optional[Union[int, float]]=None
    room_code: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Games(BaseModel):
    white_player_id: Optional[Union[int, float]]=None
    black_player_id: Optional[Union[int, float]]=None
    result: Optional[str]=None
    is_ai_game: Optional[Union[int, float]]=None
    ai_difficulty_level: Optional[Union[int, float]]=None
    pgn_text: Optional[str]=None
    started_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadGames(BaseModel):
    white_player_id: Optional[Union[int, float]]=None
    black_player_id: Optional[Union[int, float]]=None
    result: Optional[str]=None
    is_ai_game: Optional[Union[int, float]]=None
    ai_difficulty_level: Optional[Union[int, float]]=None
    pgn_text: Optional[str]=None
    started_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    username: str
    rating: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    username: str
    rating: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TournamentParticipants(BaseModel):
    tournament_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    joined_at_dt: Optional[Any]=None


class ReadTournamentParticipants(BaseModel):
    tournament_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    joined_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Tournaments(BaseModel):
    name: str
    creator_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    start_date_dt: Optional[Any]=None
    end_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadTournaments(BaseModel):
    name: str
    creator_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    start_date_dt: Optional[Any]=None
    end_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostFriendships(BaseModel):
    requester_id: Optional[int]=None
    addressee_id: Optional[int]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFriendshipsId(BaseModel):
    id: str = Field(..., max_length=100)
    requester_id: Optional[int]=None
    addressee_id: Optional[int]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGames(BaseModel):
    white_player_id: Optional[Union[int, float]]=None
    black_player_id: Optional[Union[int, float]]=None
    result: Optional[str]=None
    is_ai_game: Optional[Union[int, float]]=None
    ai_difficulty_level: Optional[Union[int, float]]=None
    pgn_text: Optional[str]=None
    started_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGameRooms(BaseModel):
    host_user_id: Optional[Union[int, float]]=None
    room_code: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGameRoomsId(BaseModel):
    id: str = Field(..., max_length=100)
    host_user_id: Optional[Union[int, float]]=None
    room_code: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTournaments(BaseModel):
    name: str = Field(..., max_length=100)
    creator_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    start_date_dt: Optional[str]=None
    end_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTournamentsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    creator_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    start_date_dt: Optional[str]=None
    end_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTournamentParticipants(BaseModel):
    tournament_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    joined_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTournamentParticipantsId(BaseModel):
    id: str = Field(..., max_length=100)
    tournament_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    joined_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGamesId(BaseModel):
    id: str = Field(..., max_length=100)
    white_player_id: Optional[Union[int, float]]=None
    black_player_id: Optional[Union[int, float]]=None
    result: Optional[str]=None
    is_ai_game: Optional[Union[int, float]]=None
    ai_difficulty_level: Optional[Union[int, float]]=None
    pgn_text: Optional[str]=None
    started_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    username: str = Field(..., max_length=50)
    rating: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    username: str = Field(..., max_length=50)
    rating: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetGameRoomsIdQueryParams(BaseModel):
    """Query parameter validation for get_game_rooms_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTournamentsIdQueryParams(BaseModel):
    """Query parameter validation for get_tournaments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFriendshipsIdQueryParams(BaseModel):
    """Query parameter validation for get_friendships_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGamesIdQueryParams(BaseModel):
    """Query parameter validation for get_games_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGameRoomsIdQueryParams(BaseModel):
    """Query parameter validation for delete_game_rooms_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTournamentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_tournaments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFriendshipsIdQueryParams(BaseModel):
    """Query parameter validation for delete_friendships_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTournamentParticipantsIdQueryParams(BaseModel):
    """Query parameter validation for get_tournament_participants_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTournamentParticipantsIdQueryParams(BaseModel):
    """Query parameter validation for delete_tournament_participants_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGamesIdQueryParams(BaseModel):
    """Query parameter validation for delete_games_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
