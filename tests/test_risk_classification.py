from app.models.assessment import AssessmentRequest
from app.rules.risk_classification import classify_risk


def test_published_cdsco_classification_match():

    assessment = AssessmentRequest(
        product_name="Ventilator software",
        intended_medical_purpose=(
            "Controls and supports ventilator operation"
        )
    )

    result = classify_risk(
        assessment,
        "SaMD"
    )

    assert result["status"] == "DETERMINED"
    assert result["risk_classification"] == "C"
    assert (
        result["decision_method"]
        == "PUBLISHED_CLASSIFICATION"
    )


def test_unknown_samd_requires_review():

    assessment = AssessmentRequest(
        product_name="AI ECG Analysis System",
        intended_medical_purpose="Analyzes ECG data",
        software_role=(
            "Standalone software performing medical analysis"
        )
    )

    result = classify_risk(
        assessment,
        "SaMD"
    )

    assert result["status"] == "REQUIRES_REVIEW"
    assert result["risk_classification"] == "UNKNOWN"


def test_unknown_simd_requires_review():

    assessment = AssessmentRequest(
        product_name="Patient Monitor Software",
        intended_medical_purpose=(
            "Monitors patient vital signs"
        ),
        software_role=(
            "Embedded software integrated "
            "into medical device hardware"
        )
    )

    result = classify_risk(
        assessment,
        "SiMD"
    )

    assert result["status"] == "REQUIRES_REVIEW"
    assert result["risk_classification"] == "UNKNOWN"

def test_published_classification_preserves_provenance():

    assessment = AssessmentRequest(
        product_name="Ventilator software",
        intended_medical_purpose=(
            "Controls and supports ventilator operation"
        )
    )

    result = classify_risk(
        assessment,
        "SaMD"
    )

    assert result["status"] == "DETERMINED"

    provenance = result["provenance"]

    assert (
        provenance["source_document_id"]
        == "CDSCO-SW-2021"
    )

    assert (
        provenance["source_id"]
        == "SRC-SW-2021"
    )

    assert (
        provenance["source_type"]
        == "CLASSIFICATION_LIST"
    )


def test_near_published_name_requires_review():

    assessment = AssessmentRequest(
        product_name="Ventilator software system",
        intended_medical_purpose=(
            "Controls and supports ventilator operation"
        )
    )

    result = classify_risk(
        assessment,
        "SaMD"
    )

    assert result["status"] == "REQUIRES_REVIEW"
    assert result["risk_classification"] == "UNKNOWN"


def test_published_classification_has_exact_match_metadata():

    assessment = AssessmentRequest(
        product_name="Ventilator software",
        intended_medical_purpose=(
            "Controls and supports ventilator operation"
        )
    )

    result = classify_risk(
        assessment,
        "SaMD"
    )

    assert result["match_type"] == "EXACT_NORMALIZED"
    assert result["match_confidence"] == 1.0


def test_unmatched_product_has_no_match_metadata():

    assessment = AssessmentRequest(
        product_name="Completely Unknown Medical Software",
        intended_medical_purpose=(
            "Supports medical assessment"
        )
    )

    result = classify_risk(
        assessment,
        "SaMD"
    )

    assert result["status"] == "REQUIRES_REVIEW"
    assert result["match_type"] == "NONE"
    assert result["match_confidence"] == 0.0


def test_published_match_metadata_reaches_decision_trace():

    from app.rag.decision_trace import build_decision_trace
    from app.models.evidence import RegulatoryEvidencePackage
    from app.rules.classification import determine_software_type

    assessment = AssessmentRequest(
        product_name="Ventilator software",
        intended_medical_purpose=(
            "Controls and supports ventilator operation"
        )
    )

    software_result = determine_software_type(
        assessment
    )

    risk_result = classify_risk(
        assessment,
        "SaMD"
    )

    evidence = RegulatoryEvidencePackage(
        query="ventilator software",
        result_count=0,
        evidence=[]
    )

    trace = build_decision_trace(
        assessment_id="TEST-TRACE-001",
        software_type_result=software_result,
        risk_result=risk_result,
        evidence_package=evidence
    )

    assert trace.match_type == "EXACT_NORMALIZED"
    assert trace.match_confidence == 1.0


def test_missing_classification_parameters_are_detected():

    from app.rules.parameter_validation import (
        validate_classification_parameters
    )

    assessment = AssessmentRequest(
        product_name="AI ECG Analysis System",
        intended_medical_purpose="Analyzes ECG data"
    )

    result = validate_classification_parameters(
        assessment
    )

    assert result["can_classify"] is False

    assert "healthcare_situation" in (
        result["missing_parameters"]
    )

    assert "significance_of_information" in (
        result["missing_parameters"]
    )

    assert "target_user" in (
        result["missing_parameters"]
    )


def test_complete_classification_parameters_are_accepted():

    from app.rules.parameter_validation import (
        validate_classification_parameters
    )

    assessment = AssessmentRequest(
        product_name="AI ECG Analysis System",
        intended_medical_purpose="Analyzes ECG data",
        healthcare_situation="Serious",
        significance_of_information="Treat or Diagnose",
        target_user="Healthcare Professional"
    )

    result = validate_classification_parameters(
        assessment
    )

    assert result["can_classify"] is True
    assert result["missing_parameters"] == []


def test_samd_with_missing_regulatory_parameters_requires_review():

    assessment = AssessmentRequest(
        product_name="Unknown AI Medical Software",
        intended_medical_purpose=(
            "Supports medical assessment"
        ),
        software_role=(
            "Standalone software performing medical analysis"
        )
    )

    result = classify_risk(
        assessment,
        "SaMD"
    )

    assert result["status"] == "REQUIRES_REVIEW"
    assert result["risk_classification"] == "UNKNOWN"
    assert (
        result["decision_method"]
        == "INSUFFICIENT_INFORMATION"
    )

    assert "healthcare_situation" in (
        result["missing_parameters"]
    )


def test_samd_risk_matrix_critical_treat_or_diagnose():

    assessment = AssessmentRequest(
        product_name="Critical Diagnostic Software",
        intended_medical_purpose="Diagnoses a life-threatening condition",
        software_role="Standalone software",
        healthcare_situation="Critical",
        significance_of_information="Treat or Diagnose",
        target_user="Healthcare Professional"
    )

    result = classify_risk(assessment, "SaMD")

    assert result["risk_classification"] == "D"


def test_samd_risk_matrix_critical_drive_management():

    assessment = AssessmentRequest(
        product_name="Critical Clinical Decision Software",
        intended_medical_purpose="Supports treatment decisions",
        software_role="Standalone software",
        healthcare_situation="Critical",
        significance_of_information="Drive Clinical Management",
        target_user="Healthcare Professional"
    )

    result = classify_risk(assessment, "SaMD")

    assert result["risk_classification"] == "C"


def test_samd_risk_matrix_critical_inform_management():

    assessment = AssessmentRequest(
        product_name="Critical Information Software",
        intended_medical_purpose="Provides clinical information",
        software_role="Standalone software",
        healthcare_situation="Critical",
        significance_of_information="Inform",
        target_user="Healthcare Professional"
    )

    result = classify_risk(assessment, "SaMD")

    assert result["risk_classification"] == "B"


def test_samd_risk_matrix_serious_treat_or_diagnose():

    assessment = AssessmentRequest(
        product_name="Serious Diagnostic Software",
        intended_medical_purpose="Diagnoses a serious condition",
        software_role="Standalone software",
        healthcare_situation="Serious",
        significance_of_information="Treat or Diagnose",
        target_user="Healthcare Professional"
    )

    result = classify_risk(assessment, "SaMD")

    assert result["risk_classification"] == "C"


def test_samd_risk_matrix_serious_drive_management():

    assessment = AssessmentRequest(
        product_name="Serious Decision Support Software",
        intended_medical_purpose="Supports clinical treatment decisions",
        software_role="Standalone software",
        healthcare_situation="Serious",
        significance_of_information="Drive Clinical Management",
        target_user="Healthcare Professional"
    )

    result = classify_risk(assessment, "SaMD")

    assert result["risk_classification"] == "B"


def test_samd_risk_matrix_serious_inform_management():

    assessment = AssessmentRequest(
        product_name="Serious Information Software",
        intended_medical_purpose="Provides clinical information",
        software_role="Standalone software",
        healthcare_situation="Serious",
        significance_of_information="Inform",
        target_user="Healthcare Professional"
    )

    result = classify_risk(assessment, "SaMD")

    assert result["risk_classification"] == "A"


def test_samd_risk_matrix_non_serious_treat_or_diagnose():

    assessment = AssessmentRequest(
        product_name="Non Serious Diagnostic Software",
        intended_medical_purpose="Supports diagnosis of a minor condition",
        software_role="Standalone software",
        healthcare_situation="Non-Serious",
        significance_of_information="Treat or Diagnose",
        target_user="Healthcare Professional"
    )

    result = classify_risk(assessment, "SaMD")

    assert result["risk_classification"] == "B"


def test_samd_risk_matrix_non_serious_drive_management():

    assessment = AssessmentRequest(
        product_name="Non Serious Decision Support Software",
        intended_medical_purpose="Supports routine clinical management",
        software_role="Standalone software",
        healthcare_situation="Non-Serious",
        significance_of_information="Drive Clinical Management",
        target_user="Healthcare Professional"
    )

    result = classify_risk(assessment, "SaMD")

    assert result["risk_classification"] == "A"


def test_samd_risk_matrix_non_serious_inform_management():

    assessment = AssessmentRequest(
        product_name="Non Serious Information Software",
        intended_medical_purpose="Provides routine clinical information",
        software_role="Standalone software",
        healthcare_situation="Non-Serious",
        significance_of_information="Inform",
        target_user="Healthcare Professional"
    )

    result = classify_risk(assessment, "SaMD")

    assert result["risk_classification"] == "A"


def test_serious_non_clinical_user_escalates_to_critical():

    assessment = AssessmentRequest(
        product_name="Serious Home Decision Software",
        intended_medical_purpose="Supports management of a serious condition",
        software_role="Standalone software",
        healthcare_situation="Serious",
        significance_of_information="Inform",
        target_user="Non-Clinical User"
    )

    result = classify_risk(assessment, "SaMD")

    assert result["risk_classification"] == "B"
    assert result["effective_healthcare_situation"] == "Critical"


def test_samd_matrix_result_contains_regulatory_provenance():

    assessment = AssessmentRequest(
        product_name="Provenance Test Software",
        intended_medical_purpose=(
            "Diagnoses a serious condition"
        ),
        software_role="Standalone software",
        healthcare_situation="Serious",
        significance_of_information="Treat or Diagnose",
        target_user="Healthcare Professional"
    )

    result = classify_risk(
        assessment,
        "SaMD"
    )

    assert result["status"] == "DETERMINED"
    assert result["risk_classification"] == "C"

    provenance = result["provenance"]

    assert (
        provenance["source_document_id"]
        == "CDSCO-MDSW-2026"
    )

    assert (
        provenance["source_id"]
        == "SRC-MDSW-2026"
    )

    assert (
        provenance["source_type"]
        == "GUIDANCE"
    )

    assert (
        provenance["provision"]
        == "Section 7.1, Table 2"
    )


def test_simd_inherits_associated_device_class():

    assessment = AssessmentRequest(
        product_name="Ventilator Control Software",
        intended_medical_purpose=(
            "Controls operation of a ventilator"
        ),
        software_role=(
            "Software drives associated medical device"
        ),
        healthcare_situation="Critical",
        significance_of_information="Treat or Diagnose",
        target_user="Healthcare Professional",
        associated_device_class="C"
    )

    result = classify_risk(
        assessment,
        "SiMD"
    )

    assert result["status"] == "DETERMINED"
    assert result["risk_classification"] == "C"
    assert result["decision_method"] == "ASSOCIATED_DEVICE_CLASS"


def test_simd_inherits_class_a():

    assessment = AssessmentRequest(
        product_name="Low Risk Device Control Software",
        intended_medical_purpose=(
            "Controls an associated medical device"
        ),
        software_role=(
            "Software drives associated medical device"
        ),
        healthcare_situation="Non-Serious",
        significance_of_information="Inform",
        target_user="Healthcare Professional",
        associated_device_class="A"
    )

    result = classify_risk(
        assessment,
        "SiMD"
    )

    assert result["status"] == "DETERMINED"
    assert result["risk_classification"] == "A"


def test_simd_missing_associated_device_class_requires_review():

    assessment = AssessmentRequest(
        product_name="Unknown Device Control Software",
        intended_medical_purpose=(
            "Controls an associated medical device"
        ),
        software_role=(
            "Software drives associated medical device"
        ),
        healthcare_situation="Critical",
        significance_of_information="Treat or Diagnose",
        target_user="Healthcare Professional"
    )

    result = classify_risk(
        assessment,
        "SiMD"
    )

    assert result["status"] == "REQUIRES_REVIEW"
    assert result["risk_classification"] == "UNKNOWN"
    assert result["decision_method"] == "HUMAN_REVIEW"
