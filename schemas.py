from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Badges(BaseModel):
    name: str
    description: Optional[str]=None
    icon_url: Optional[str]=None
    badge_type: str
    xp_value: int
    created_at_dt: Optional[Any]=None


class ReadBadges(BaseModel):
    name: str
    description: Optional[str]=None
    icon_url: Optional[str]=None
    badge_type: str
    xp_value: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ClassroomEnrollments(BaseModel):
    classroom_id: int
    student_id: int
    enrolled_at_dt: Optional[Any]=None


class ReadClassroomEnrollments(BaseModel):
    classroom_id: int
    student_id: int
    enrolled_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Classrooms(BaseModel):
    teacher_id: int
    name: str
    join_code: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadClassrooms(BaseModel):
    teacher_id: int
    name: str
    join_code: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ParentChildLinks(BaseModel):
    parent_id: int
    child_id: int
    invite_code: Optional[str]=None
    linked_at_dt: Optional[Any]=None


class ReadParentChildLinks(BaseModel):
    parent_id: int
    child_id: int
    invite_code: Optional[str]=None
    linked_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    name: str
    role: str
    grade_level: Optional[Union[int, float]]=None
    avatar_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    name: str
    role: str
    grade_level: Optional[Union[int, float]]=None
    avatar_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Progress(BaseModel):
    user_id: int
    quest_id: int
    mastery_score: int
    xp_earned: int
    attempts: int
    last_attempted_at_dt: Optional[Any]=None
    completed: int
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProgress(BaseModel):
    user_id: int
    quest_id: int
    mastery_score: int
    xp_earned: int
    attempts: int
    last_attempted_at_dt: Optional[Any]=None
    completed: int
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class QuestAssignments(BaseModel):
    classroom_id: int
    quest_id: int
    assigned_by: int
    due_date_dt: Optional[Any]=None
    assigned_at_dt: Optional[Any]=None


class ReadQuestAssignments(BaseModel):
    classroom_id: int
    quest_id: int
    assigned_by: int
    due_date_dt: Optional[Any]=None
    assigned_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class QuestionAttempts(BaseModel):
    user_id: int
    question_id: int
    is_correct: int
    hints_used: int
    solution_viewed: int
    time_spent_seconds: Optional[Union[int, float]]=None
    attempted_at_dt: Optional[Any]=None


class ReadQuestionAttempts(BaseModel):
    user_id: int
    question_id: int
    is_correct: int
    hints_used: int
    solution_viewed: int
    time_spent_seconds: Optional[Union[int, float]]=None
    attempted_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Questions(BaseModel):
    quest_id: int
    content: str
    question_type: str
    options: Optional[str]=None
    correct_answer: str
    hint: Optional[str]=None
    difficulty_weight: Optional[float]=None
    explanation: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadQuestions(BaseModel):
    quest_id: int
    content: str
    question_type: str
    options: Optional[str]=None
    correct_answer: str
    hint: Optional[str]=None
    difficulty_weight: Optional[float]=None
    explanation: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Quests(BaseModel):
    title: str
    description: Optional[str]=None
    topic: str
    grade_level: int
    difficulty: int
    xp_reward: int
    total_questions: int
    is_published: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadQuests(BaseModel):
    title: str
    description: Optional[str]=None
    topic: str
    grade_level: int
    difficulty: int
    xp_reward: int
    total_questions: int
    is_published: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserBadges(BaseModel):
    user_id: int
    badge_id: int
    earned_at_dt: Optional[Any]=None


class ReadUserBadges(BaseModel):
    user_id: int
    badge_id: int
    earned_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserStreaks(BaseModel):
    user_id: int
    current_streak: int
    longest_streak: int
    last_activity_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserStreaks(BaseModel):
    user_id: int
    current_streak: int
    longest_streak: int
    last_activity_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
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



class PostUserStreaks(BaseModel):
    user_id: int = Field(...)
    current_streak: int = Field(...)
    longest_streak: int = Field(...)
    last_activity_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserStreaksId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    current_streak: int = Field(...)
    longest_streak: int = Field(...)
    last_activity_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserBadges(BaseModel):
    user_id: int = Field(...)
    badge_id: int = Field(...)
    earned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserBadgesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    badge_id: int = Field(...)
    earned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostQuestions(BaseModel):
    quest_id: int = Field(...)
    content: str = Field(..., max_length=100)
    question_type: str = Field(..., max_length=20)
    options: Optional[str]=None
    correct_answer: str = Field(..., max_length=255)
    hint: Optional[str]=None
    difficulty_weight: Optional[Any]=None
    explanation: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutQuestionsId(BaseModel):
    id: str = Field(..., max_length=100)
    quest_id: int = Field(...)
    content: str = Field(..., max_length=100)
    question_type: str = Field(..., max_length=20)
    options: Optional[str]=None
    correct_answer: str = Field(..., max_length=255)
    hint: Optional[str]=None
    difficulty_weight: Optional[Any]=None
    explanation: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostQuests(BaseModel):
    title: str = Field(..., max_length=150)
    description: Optional[str]=None
    topic: str = Field(..., max_length=50)
    grade_level: int = Field(...)
    difficulty: int = Field(...)
    xp_reward: int = Field(...)
    total_questions: int = Field(...)
    is_published: int = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutQuestsId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=150)
    description: Optional[str]=None
    topic: str = Field(..., max_length=50)
    grade_level: int = Field(...)
    difficulty: int = Field(...)
    xp_reward: int = Field(...)
    total_questions: int = Field(...)
    is_published: int = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostClassrooms(BaseModel):
    teacher_id: int = Field(...)
    name: str = Field(..., max_length=100)
    join_code: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutClassroomsId(BaseModel):
    id: str = Field(..., max_length=100)
    teacher_id: int = Field(...)
    name: str = Field(..., max_length=100)
    join_code: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostQuestAssignments(BaseModel):
    classroom_id: int = Field(...)
    quest_id: int = Field(...)
    assigned_by: int = Field(...)
    due_date_dt: Optional[str]=None
    assigned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutQuestAssignmentsId(BaseModel):
    id: str = Field(..., max_length=100)
    classroom_id: int = Field(...)
    quest_id: int = Field(...)
    assigned_by: int = Field(...)
    due_date_dt: Optional[str]=None
    assigned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostClassroomEnrollments(BaseModel):
    classroom_id: int = Field(...)
    student_id: int = Field(...)
    enrolled_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutClassroomEnrollmentsId(BaseModel):
    id: str = Field(..., max_length=100)
    classroom_id: int = Field(...)
    student_id: int = Field(...)
    enrolled_at_dt: Optional[str]=None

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



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    role: str = Field(..., max_length=20)
    grade_level: Optional[Union[int, float]]=None
    avatar_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    role: str = Field(..., max_length=20)
    grade_level: Optional[Union[int, float]]=None
    avatar_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostQuestionAttempts(BaseModel):
    user_id: Union[int, float] = Field(...)
    question_id: Union[int, float] = Field(...)
    is_correct: Union[int, float] = Field(...)
    hints_used: Union[int, float] = Field(...)
    solution_viewed: Union[int, float] = Field(...)
    time_spent_seconds: Optional[Union[int, float]]=None
    attempted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutQuestionAttemptsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    question_id: Union[int, float] = Field(...)
    is_correct: Union[int, float] = Field(...)
    hints_used: Union[int, float] = Field(...)
    solution_viewed: Union[int, float] = Field(...)
    time_spent_seconds: Optional[Union[int, float]]=None
    attempted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostParentChildLinks(BaseModel):
    parent_id: Union[int, float] = Field(...)
    child_id: Union[int, float] = Field(...)
    invite_code: Optional[str]=None
    linked_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutParentChildLinksId(BaseModel):
    id: str = Field(..., max_length=100)
    parent_id: Union[int, float] = Field(...)
    child_id: Union[int, float] = Field(...)
    invite_code: Optional[str]=None
    linked_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProgress(BaseModel):
    user_id: Union[int, float] = Field(...)
    quest_id: Union[int, float] = Field(...)
    mastery_score: Union[int, float] = Field(...)
    xp_earned: Union[int, float] = Field(...)
    attempts: Union[int, float] = Field(...)
    last_attempted_at_dt: Optional[str]=None
    completed: Union[int, float] = Field(...)
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProgressId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    quest_id: Union[int, float] = Field(...)
    mastery_score: Union[int, float] = Field(...)
    xp_earned: Union[int, float] = Field(...)
    attempts: Union[int, float] = Field(...)
    last_attempted_at_dt: Optional[str]=None
    completed: Union[int, float] = Field(...)
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBadges(BaseModel):
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    icon_url: Optional[str]=None
    badge_type: str = Field(..., max_length=20)
    xp_value: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBadgesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    icon_url: Optional[str]=None
    badge_type: str = Field(..., max_length=20)
    xp_value: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUserBadgesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for get_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserStreaksIdQueryParams(BaseModel):
    """Query parameter validation for get_user_streaks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserBadgesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetQuestsIdQueryParams(BaseModel):
    """Query parameter validation for get_quests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteQuestsIdQueryParams(BaseModel):
    """Query parameter validation for delete_quests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetClassroomsIdQueryParams(BaseModel):
    """Query parameter validation for get_classrooms_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteClassroomsIdQueryParams(BaseModel):
    """Query parameter validation for delete_classrooms_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetQuestAssignmentsIdQueryParams(BaseModel):
    """Query parameter validation for get_quest_assignments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteQuestAssignmentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_quest_assignments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetClassroomEnrollmentsIdQueryParams(BaseModel):
    """Query parameter validation for get_classroom_enrollments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteClassroomEnrollmentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_classroom_enrollments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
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


class GetQuestionAttemptsIdQueryParams(BaseModel):
    """Query parameter validation for get_question_attempts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteQuestionAttemptsIdQueryParams(BaseModel):
    """Query parameter validation for delete_question_attempts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetParentChildLinksIdQueryParams(BaseModel):
    """Query parameter validation for get_parent_child_links_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteParentChildLinksIdQueryParams(BaseModel):
    """Query parameter validation for delete_parent_child_links_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProgressIdQueryParams(BaseModel):
    """Query parameter validation for get_progress_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProgressIdQueryParams(BaseModel):
    """Query parameter validation for delete_progress_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBadgesIdQueryParams(BaseModel):
    """Query parameter validation for get_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBadgesIdQueryParams(BaseModel):
    """Query parameter validation for delete_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserStreaksIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_streaks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
