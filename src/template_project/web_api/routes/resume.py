from decimal import Decimal
from http import HTTPStatus
from typing import Annotated

from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.security import HTTPBearer
from pydantic import BaseModel, Field

from template_project.application.common.enums import ExperienceType
from template_project.application.resume.entity import ResumeId
from template_project.application.resume.errors import ResumeDoesBelongUserError, ResumeNotFoundError
from template_project.application.resume.interactors.add import AddResumeInteractor
from template_project.application.resume.interactors.edit import EditResumeInteractor
from template_project.application.resume.interactors.get import (
    GetResumeHistoryInteractor,
    GetResumeInteractor,
    GetResumeListInteractor,
)

security = HTTPBearer()
router = APIRouter(route_class=DishkaRoute, tags=["Resume"], dependencies=[Depends(security)])


class CreateResumeRequest(BaseModel):
    position: str = Field(min_length=1, max_length=200, description="Job position", examples=["Python Developer"])
    about_me: str = Field(
        min_length=1,
        max_length=2000,
        description="About me section",
        examples=["Experienced Python developer"],
    )
    key_skills: list[str] = Field(
        min_length=1, description="List of key skills", examples=[["Python", "FastAPI", "PostgreSQL"]]
    )
    experience_type: ExperienceType = Field(description="Experience type", examples=[ExperienceType.BETWEEN_3_AND_6])

    model_config = {
        "json_schema_extra": {
            "example": {
                "position": "Python Developer",
                "about_me": "Experienced Python developer with 5 years of experience",
                "key_skills": ["Python", "FastAPI", "PostgreSQL", "Docker"],
                "experience_type": "between3And6",
            }
        }
    }


class CreateResumeResponse(BaseModel):
    resume_id: ResumeId = Field(description="Created resume ID")

    model_config = {"json_schema_extra": {"example": {"resume_id": "01234567-89ab-cdef-0123-456789abcdef"}}}


class SalaryPrediction(BaseModel):
    from_salary: Decimal = Field(description="Minimum predicted salary", examples=[Decimal(100000)])
    to_salary: Decimal = Field(description="Maximum predicted salary", examples=[Decimal(150000)])
    recommended_skills: list[str] = Field(description="Recommended skills to add", examples=[["Kubernetes", "Redis"]])

    model_config = {
        "json_schema_extra": {
            "example": {
                "from_salary": "100000",
                "to_salary": "150000",
                "recommended_skills": ["Kubernetes", "Redis"],
            }
        }
    }


class ResumeResponse(BaseModel):
    id: ResumeId = Field(description="Resume ID")
    position: str = Field(description="Job position")
    about_me: str = Field(description="About me section")
    key_skills: list[str] = Field(description="List of key skills")
    experience_type: ExperienceType = Field(description="Experience type")
    prediction: SalaryPrediction | None = Field(None, description="Salary prediction (can be null)")

    model_config = {
        "json_schema_extra": {
            "example": {
                "position": "Python Developer",
                "about_me": "Experienced Python developer with 5 years of experience",
                "key_skills": ["Python", "FastAPI", "PostgreSQL", "Docker"],
                "experience_type": "between3And6",
                "prediction": {
                    "from_salary": "100000",
                    "to_salary": "150000",
                    "recommended_skills": ["Kubernetes", "Redis"],
                },
            }
        }
    }


class ResumeListItem(BaseModel):
    id: ResumeId = Field(description="Resume ID")
    position: str = Field(description="Job position")
    about_me: str = Field(description="About me section")
    key_skills: list[str] = Field(description="List of key skills")
    experience_type: ExperienceType = Field(description="Experience type")

    model_config = {
        "json_schema_extra": {
            "example": {
                "position": "Python Developer",
                "about_me": "Experienced Python developer with 5 years of experience",
                "key_skills": ["Python", "FastAPI", "PostgreSQL"],
                "experience_type": "between3And6",
            }
        }
    }


class GetResumeListRequest(BaseModel):
    limit: int = Field(ge=1, le=100, description="Number of resumes to return", examples=[10])
    offset: int = Field(ge=0, description="Number of resumes to skip", examples=[0])


class GetResumeListResponse(BaseModel):
    resumes: list[ResumeListItem] = Field(description="List of resumes")

    model_config = {
        "json_schema_extra": {
            "example": {
                "resumes": [
                    {
                        "position": "Python Developer",
                        "about_me": "Experienced Python developer",
                        "key_skills": ["Python", "FastAPI"],
                        "experience_type": "between3And6",
                    }
                ]
            }
        }
    }


class GetResumeHistoryRequest(BaseModel):
    limit: int = Field(ge=1, le=100, description="Number of resumes to return", examples=[10])
    offset: int = Field(ge=0, description="Number of resumes to skip", examples=[0])


class GetResumeHistoryResponse(BaseModel):
    resumes: list[ResumeListItem] = Field(description="List of resume history items")

    model_config = {
        "json_schema_extra": {
            "example": {
                "resumes": [
                    {
                        "position": "Python Developer",
                        "about_me": "Experienced Python developer",
                        "key_skills": ["Python", "FastAPI"],
                        "experience_type": "between3And6",
                    }
                ]
            }
        }
    }


@router.post(
    "/resume",
    summary="Create resume",
    description="Create a new resume with position, about me, key skills and experience type",
    responses={
        200: {"description": "Resume created successfully", "model": CreateResumeResponse},
        401: {"description": "Unauthorized - invalid or missing token"},
    },
)
async def create_resume(
    request: CreateResumeRequest,
    interactor: FromDishka[AddResumeInteractor],
) -> CreateResumeResponse:
    interactor_response = await interactor.execute(
        position=request.position,
        about_me=request.about_me,
        key_skills=request.key_skills,
        experience_type=request.experience_type,
    )
    return CreateResumeResponse(
        resume_id=interactor_response,
    )


@router.get(
    "/resume/list",
    summary="Get resume list",
    description="Get paginated list of latest resumes (without up_resume_id)",
    responses={
        200: {"description": "Resume list retrieved successfully", "model": GetResumeListResponse},
        401: {"description": "Unauthorized - invalid or missing token"},
    },
)
async def get_resume_list(
    limit: Annotated[int, Query(ge=1, le=100)],
    offset: Annotated[int, Query(ge=0)],
    interactor: FromDishka[GetResumeListInteractor],
) -> GetResumeListResponse:
    interactor_response = await interactor.execute(limit=limit, offset=offset)
    return GetResumeListResponse(
        resumes=[
            ResumeListItem(
                id=r.id,
                position=r.position,
                about_me=r.about_me,
                key_skills=r.key_skills,
                experience_type=r.experience_type,
            )
            for r in interactor_response
        ]
    )


@router.get(
    "/resume/{resume_id}",
    summary="Get resume",
    description="Get resume by ID with optional salary prediction",
    responses={
        200: {"description": "Resume retrieved successfully", "model": ResumeResponse},
        401: {"description": "Unauthorized - invalid or missing token"},
        404: {"description": "Resume not found"},
        403: {"descriptipn": "The resume does not belong to you"},
    },
)
async def get_resume(
    resume_id: ResumeId,
    interactor: FromDishka[GetResumeInteractor],
) -> ResumeResponse:
    try:
        interactor_response = await interactor.execute(resume_id)
    except ResumeNotFoundError as error:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND,
            detail="Resume not found",
        ) from error
    except ResumeDoesBelongUserError as error:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND,
            detail="The resume does not belong to you",
        ) from error

    return ResumeResponse(
        id=interactor_response.id,
        position=interactor_response.position,
        about_me=interactor_response.about_me,
        key_skills=interactor_response.key_skills,
        experience_type=interactor_response.experience_type,
        prediction=SalaryPrediction(
            from_salary=interactor_response.prediction.from_salary,
            to_salary=interactor_response.prediction.to_salary,
            recommended_skills=interactor_response.prediction.recommended_skills,
        )
        if interactor_response.prediction is not None
        else None,
    )


class PatchResumeRequest(BaseModel):
    position: str | None = Field(
        None, min_length=1, max_length=200, description="Job position", examples=["Python Developer"]
    )
    about_me: str | None = Field(
        None, min_length=1, max_length=2000, description="About me section", examples=["Experienced Python developer"]
    )
    key_skills: list[str] | None = Field(
        None, min_length=1, description="List of key skills", examples=[["Python", "FastAPI", "PostgreSQL"]]
    )
    experience_type: ExperienceType | None = Field(
        None, description="Experience type", examples=[ExperienceType.BETWEEN_3_AND_6]
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "position": "Python Developer",
                "about_me": "Experienced Python developer with 5 years of experience",
                "key_skills": ["Python", "FastAPI", "PostgreSQL", "Docker"],
                "experience_type": "between3And6",
            }
        }
    }


class PatchResumeResponse(BaseModel):
    id: ResumeId = Field(description="Resume ID")
    position: str = Field(description="Job position")
    about_me: str = Field(description="About me section")
    key_skills: list[str] = Field(description="List of key skills")
    experience_type: ExperienceType = Field(description="Experience type")

    model_config = {
        "json_schema_extra": {
            "example": {
                "position": "Python Developer",
                "about_me": "Experienced Python developer with 5 years of experience",
                "key_skills": ["Python", "FastAPI", "PostgreSQL", "Docker"],
                "experience_type": "between3And6",
            }
        }
    }


@router.get(
    "/resume/{resume_id}/history",
    summary="Get resume history",
    description="Get all versions of a resume by following down_resume_id chain",
    responses={
        200: {"description": "Resume history retrieved successfully", "model": GetResumeHistoryResponse},
        401: {"description": "Unauthorized - invalid or missing token"},
        404: {"description": "Resume not found"},
        403: {"description": "The resume does not belong to you"},
    },
)
async def get_resume_history(
    resume_id: ResumeId,
    interactor: FromDishka[GetResumeHistoryInteractor],
) -> GetResumeHistoryResponse:
    try:
        interactor_response = await interactor.execute(resume_id)
    except ResumeNotFoundError as error:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND,
            detail="Resume not found",
        ) from error
    except ResumeDoesBelongUserError as error:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN,
            detail="The resume does not belong to you",
        ) from error

    return GetResumeHistoryResponse(
        resumes=[
            ResumeListItem(
                id=r.id,
                position=r.position,
                about_me=r.about_me,
                key_skills=r.key_skills,
                experience_type=r.experience_type,
            )
            for r in interactor_response
        ]
    )


@router.patch(
    "/resume/{resume_id}",
    summary="Update resume",
    description="Update resume fields. All fields are optional.",
    responses={
        200: {"description": "Resume updated successfully", "model": PatchResumeResponse},
        401: {"description": "Unauthorized - invalid or missing token"},
        404: {"description": "Resume not found"},
        403: {"descriptipn": "The resume does not belong to you"},
    },
)
async def patch_resume(
    resume_id: ResumeId,
    request: PatchResumeRequest,
    interactor: FromDishka[EditResumeInteractor],
) -> PatchResumeResponse:
    try:
        interactor_response = await interactor.execute(
            resume_id=resume_id,
            position=request.position,
            about_me=request.about_me,
            key_skills=request.key_skills,
            experience_type=request.experience_type,
        )
    except ResumeDoesBelongUserError as error:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN,
            detail="The resume does not belong to you",
        ) from error
    except ResumeNotFoundError as error:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND,
            detail="Resume not found",
        ) from error

    return PatchResumeResponse(
        id=interactor_response.id,
        position=interactor_response.position,
        about_me=interactor_response.about_me,
        key_skills=interactor_response.key_skills,
        experience_type=interactor_response.experience_type,
    )
