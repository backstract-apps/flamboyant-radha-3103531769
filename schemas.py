from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class GhostLevelHistory(BaseModel):
    score_id: int
    old_wpm: float
    new_wpm: float
    leveled_by_handle: Optional[str]=None
    created_at_dt: Any


class ReadGhostLevelHistory(BaseModel):
    score_id: int
    old_wpm: float
    new_wpm: float
    leveled_by_handle: Optional[str]=None
    created_at_dt: Any
    class Config:
        from_attributes = True


class GhostState(BaseModel):
    current_wpm: float
    total_scores_counted: int
    leveled_by_handle: Optional[str]=None
    last_leveled_at_dt: Optional[Any]=None


class ReadGhostState(BaseModel):
    current_wpm: float
    total_scores_counted: int
    leveled_by_handle: Optional[str]=None
    last_leveled_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Prompts(BaseModel):
    content: str
    category: str
    word_count: int
    is_active: int


class ReadPrompts(BaseModel):
    content: str
    category: str
    word_count: int
    is_active: int
    class Config:
        from_attributes = True


class Scores(BaseModel):
    prompt_id: int
    player_handle: Optional[str]=None
    wpm: int
    accuracy: float
    characters_typed: int
    errors: int
    created_at_dt: Any


class ReadScores(BaseModel):
    prompt_id: int
    player_handle: Optional[str]=None
    wpm: int
    accuracy: float
    characters_typed: int
    errors: int
    created_at_dt: Any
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



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGhostLevelHistory(BaseModel):
    score_id: int = Field(...)
    old_wpm: Any = Field(...)
    new_wpm: Any = Field(...)
    leveled_by_handle: Optional[str]=None
    created_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostGhostState(BaseModel):
    current_wpm: Any = Field(...)
    total_scores_counted: int = Field(...)
    leveled_by_handle: Optional[str]=None
    last_leveled_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGhostStateId(BaseModel):
    id: str = Field(..., max_length=100)
    current_wpm: Any = Field(...)
    total_scores_counted: Union[int, float] = Field(...)
    leveled_by_handle: Optional[str]=None
    last_leveled_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostScores(BaseModel):
    prompt_id: Union[int, float] = Field(...)
    player_handle: Optional[str]=None
    wpm: Union[int, float] = Field(...)
    accuracy: Any = Field(...)
    characters_typed: Union[int, float] = Field(...)
    errors: Union[int, float] = Field(...)
    created_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutScoresId(BaseModel):
    id: str = Field(..., max_length=100)
    prompt_id: Union[int, float] = Field(...)
    player_handle: Optional[str]=None
    wpm: Union[int, float] = Field(...)
    accuracy: Any = Field(...)
    characters_typed: Union[int, float] = Field(...)
    errors: Union[int, float] = Field(...)
    created_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutGhostLevelHistoryId(BaseModel):
    id: str = Field(..., max_length=100)
    score_id: Union[int, float] = Field(...)
    old_wpm: Any = Field(...)
    new_wpm: Any = Field(...)
    leveled_by_handle: Optional[str]=None
    created_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPrompts(BaseModel):
    content: str = Field(..., max_length=100)
    category: str = Field(..., max_length=20)
    word_count: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutPromptsId(BaseModel):
    id: str = Field(..., max_length=100)
    content: str = Field(..., max_length=100)
    category: str = Field(..., max_length=20)
    word_count: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetPromptsIdQueryParams(BaseModel):
    """Query parameter validation for get_prompts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGhostLevelHistoryIdQueryParams(BaseModel):
    """Query parameter validation for get_ghost_level_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGhostStateIdQueryParams(BaseModel):
    """Query parameter validation for get_ghost_state_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGhostStateIdQueryParams(BaseModel):
    """Query parameter validation for delete_ghost_state_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetScoresIdQueryParams(BaseModel):
    """Query parameter validation for get_scores_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteScoresIdQueryParams(BaseModel):
    """Query parameter validation for delete_scores_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGhostLevelHistoryIdQueryParams(BaseModel):
    """Query parameter validation for delete_ghost_level_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePromptsIdQueryParams(BaseModel):
    """Query parameter validation for delete_prompts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
