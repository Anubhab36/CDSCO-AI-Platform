import json

from fastapi import FastAPI

from app.core.database import Base, SessionLocal, engine
from app.models.assessment import AssessmentRequest
from app.models.database_models import AssessmentRecord
from app.services.final_assessment import (
    run_final_assessment
)


app = FastAPI(
    title="CDSCO AI Platform",
    description=(
        "AI-assisted regulatory assessment platform "
        "for medical device software."
    ),
    version="0.1.0"
)


Base.metadata.create_all(
    bind=engine
)


@app.get("/")
def root():
    return {
        "message": "CDSCO AI Platform is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.post("/assess")
def create_assessment(
    assessment: AssessmentRequest
):
    # ---------------------------------------------
    # Step 1: Run complete assessment pipeline
    # ---------------------------------------------

    final_result = run_final_assessment(
        assessment
    )

    # ---------------------------------------------
    # Step 2: Save assessment to SQLite
    # ---------------------------------------------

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

    # ---------------------------------------------
    # Step 3: Return complete assessment
    # ---------------------------------------------

    return {
        "status": "completed",

        "assessment": (
            final_result.model_dump()
        )
    }


@app.get("/assessments")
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


@app.get("/assessments/{assessment_id}")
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
            return {
                "status": "not_found",

                "message": (
                    "Assessment not found."
                )
            }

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