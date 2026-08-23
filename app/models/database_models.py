from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, String, Text

from app.core.database import Base


class AssessmentRecord(Base):

    __tablename__ = "assessments"

    assessment_id = Column(
        String,
        primary_key=True,
        index=True
    )

    product_name = Column(
        String,
        nullable=False
    )

    intended_medical_purpose = Column(
        Text,
        nullable=False
    )

    software_type = Column(
        String,
        nullable=False
    )

    risk_classification = Column(
        String,
        nullable=False
    )

    decision_status = Column(
        String,
        nullable=False
    )

    decision_method = Column(
        String,
        nullable=False
    )

    decision_reason = Column(
        Text,
        nullable=False
    )

    decision_trace = Column(
        Text,
        nullable=False
    )

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(
            timezone.utc
        ),
        nullable=False
    )