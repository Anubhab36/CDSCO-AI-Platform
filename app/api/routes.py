import json
import logging

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.core.database import SessionLocal
from app.models.assessment import AssessmentRequest
from app.models.database_models import AssessmentRecord
from app.models.api_response import AssessmentResponse
from app.models.api_error import APIError
from app.models.not_found import NotFoundResponse
from app.models.assessment_history import (
    AssessmentListResponse
)
from app.models.assessment_detail import (
    AssessmentDetailResponse
)
from app.services.final_assessment import (
    run_final_assessment
)


logger = logging.getLogger(__name__)

router = APIRouter(
    tags=["Regulatory Assessment"]
)


@router.get(
    "/",
    summary="Platform status",
    description=(
        "Returns a basic message confirming that "
        "the CDSCO AI Platform API is running."
    )
)
def root():
    return {
        "message": "CDSCO AI Platform is running"
    }


@router.get(
    "/health",
    summary="Health check",
    description=(
        "Returns the current API health status."
    )
)
def health_check():
    return {
        "status": "healthy"
    }


@router.post(
    "/assess",
    response_model=AssessmentResponse,
    responses={
        500: {
            "model": APIError,
            "description": (
                "Assessment processing failed."
            )
        }
    },
    summary="Run regulatory assessment",
    description=(
        "Execute the complete CDSCO medical-device "
        "software assessment pipeline. "
        "Deterministic rules determine the regulatory "
        "classification, while RAG retrieves supporting "
        "evidence and the explanation layer provides "
        "regulatory interpretation."
    )
)
def create_assessment(
    assessment: AssessmentRequest
):
    try:
        final_result = run_final_assessment(
            assessment
        )

    except Exception:
        logger.exception(
            "Assessment processing failed."
        )

        return JSONResponse(
            status_code=500,
            content={
                "status": "error",
                "message": "Assessment processing failed."
            }
        )

    db = SessionLocal()

    try:
        record = AssessmentRecord(
            assessment_id=(
                final_result.assessment_id
            ),

            product_name=(
                assessment.product_name
            ),

            intended_medical_purpose=(
                assessment.intended_medical_purpose
            ),

            software_type=(
                final_result.software_classification
            ),

            risk_classification=(
                final_result.risk_classification
            ),

            decision_status=(
                final_result.status
            ),

            decision_method=(
                final_result.decision_method
            ),

            decision_reason=(
                final_result.reason
            ),

            decision_trace=json.dumps(
                final_result.model_dump()
            )
        )

        db.add(record)
        db.commit()

    finally:
        db.close()

    return {
        "status": "completed",
        "assessment": (
            final_result.model_dump()
        )
    }


@router.get(
    "/assessments",
    response_model=AssessmentListResponse,
    summary="List assessments",
    description=(
        "Return previously stored regulatory assessments "
        "ordered from newest to oldest."
    )
)
def get_assessments():
    db = SessionLocal()

    try:
        records = (
            db.query(AssessmentRecord)
            .order_by(
                AssessmentRecord.created_at.desc()
            )
            .all()
        )

        return {
            "count": len(records),

            "assessments": [
                {
                    "assessment_id": (
                        record.assessment_id
                    ),

                    "product_name": (
                        record.product_name
                    ),

                    "software_type": (
                        record.software_type
                    ),

                    "risk_classification": (
                        record.risk_classification
                    ),

                    "decision_status": (
                        record.decision_status
                    ),

                    "decision_method": (
                        record.decision_method
                    ),

                    "created_at": (
                        record.created_at
                    )
                }

                for record in records
            ]
        }

    finally:
        db.close()


@router.get(
    "/assessments/{assessment_id}",
    response_model=AssessmentDetailResponse,
    responses={
        404: {
            "model": NotFoundResponse,
            "description": "Assessment not found."
        }
    },
    summary="Get assessment",
    description=(
        "Retrieve a previously stored assessment and "
        "its complete decision trace using its assessment ID."
    )
)
def get_assessment(
    assessment_id: str
):
    db = SessionLocal()

    try:
        record = (
            db.query(AssessmentRecord)
            .filter(
                AssessmentRecord.assessment_id
                == assessment_id
            )
            .first()
        )

        if record is None:
            return JSONResponse(
                status_code=404,
                content={
                    "status": "not_found",
                    "message": "Assessment not found."
                }
            )

        return {
            "assessment_id": (
                record.assessment_id
            ),

            "product_name": (
                record.product_name
            ),

            "intended_medical_purpose": (
                record.intended_medical_purpose
            ),

            "software_type": (
                record.software_type
            ),

            "risk_classification": (
                record.risk_classification
            ),

            "decision_status": (
                record.decision_status
            ),

            "decision_method": (
                record.decision_method
            ),

            "decision_reason": (
                record.decision_reason
            ),

            "decision_trace": json.loads(
                record.decision_trace
            ),

            "created_at": (
                record.created_at
            )
        }

    finally:
        db.close()
