from typing import Optional, Literal
from pydantic import BaseModel, Field


class AssessmentRequest(BaseModel):
    """
    Structured input for CDSCO medical device software assessment.
    """

    product_name: str = Field(
        ...,
        description="Name of the product or software."
    )

    intended_medical_purpose: str = Field(
        ...,
        description="Intended medical purpose of the software."
    )

    software_role: Optional[str] = Field(
        default=None,
        description="Description of how the software operates in relation to a medical device."
    )

    associated_device_class: Optional[
        Literal[
            "A",
            "B",
            "C",
            "D",
            "UNKNOWN"
        ]
    ] = Field(
        default="UNKNOWN",
        description=(
            "Risk class of the associated medical device "
            "for software that drives or influences that device."
        )
    )

    software_type_indicator: Optional[
        Literal["SaMD", "SiMD", "UNKNOWN"]
    ] = Field(
        default="UNKNOWN",
        description="Initial software type indicator."
    )

    significance_of_information: Optional[
        Literal[
            "Inform",
            "Drive Clinical Management",
            "Treat or Diagnose",
            "UNKNOWN"
        ]
    ] = Field(
        default="UNKNOWN",
        description="Significance of information provided by the software."
    )

    healthcare_situation: Optional[
        Literal[
            "Non-Serious",
            "Serious",
            "Critical",
            "UNKNOWN"
        ]
    ] = Field(
        default="UNKNOWN",
        description="Healthcare situation associated with the software."
    )

    target_user: Optional[
        Literal[
            "Healthcare Professional",
            "Trained User",
            "Non-Clinical User",
            "UNKNOWN"
        ]
    ] = Field(
        default="UNKNOWN",
        description="Intended user of the software."
    )

    operating_environment: Optional[
        Literal[
            "Clinical",
            "Home",
            "Remote",
            "Cloud-Based",
            "Embedded",
            "UNKNOWN"
        ]
    ] = Field(
        default="UNKNOWN",
        description="Environment in which the software operates."
    )

    analysis_methodology: Optional[str] = Field(
        default=None,
        description="Methodology used by the software for analysis or processing."
    )

    degree_of_automation: Optional[
        Literal[
            "Manual",
            "Assisted",
            "Semi-Automated",
            "Fully Automated",
            "UNKNOWN"
        ]
    ] = Field(
        default="UNKNOWN",
        description="Degree of automation involved in the software workflow."
    )

    predicate_device: Optional[str] = Field(
        default=None,
        description="Information about an equivalent or predicate device, if applicable."
    )

    deployment_model: Optional[str] = Field(
        default=None,
        description="Software deployment and infrastructure model."
    )