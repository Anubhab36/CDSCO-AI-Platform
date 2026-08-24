# CDSCO AI Platform

AI-assisted regulatory assessment platform for medical device software.

The platform combines deterministic CDSCO classification rules, published classification matching, regulatory evidence retrieval, RAG, Gemini-based reasoning, and auditable decision traces.

# Features

SaMD / SiMD software classification

Published CDSCO software classification matching

Deterministic risk classification

SaMD risk matrix evaluation

SiMD associated-device risk inheritance

Regulatory parameter validation

Regulatory evidence retrieval using RAG

FAISS-based vector search

Gemini embeddings and reasoning

Regulatory provenance and evidence metadata

Structured decision traces

SQLite assessment persistence

Versioned FastAPI REST API

OpenAPI / Swagger documentation

Automated unit, API, and integration tests

# Architecture

Assessment Request
       |
       v
Software Classification
       |
       v
Published CDSCO Matching
       |
       v
Risk Classification Engine
       |
       +----------------------+
       |                      |
       v                      v
Deterministic Rules        RAG Retrieval
                              |
                              v
                         Regulatory Evidence
                              |
                              v
                         Gemini Reasoning
                              |
                              v
                        Final Assessment
                              |
                +-------------+-------------+
                |                           |
                v                           v
          Decision Trace                SQLite
                |
                v
             FastAPI

# Project Structure

cdsco-ai-platform/
├── app/
│   ├── api/
│   ├── core/
│   ├── data/
│   │   └── rules/
│   ├── llm/
│   ├── models/
│   ├── rag/
│   ├── rules/
│   ├── services/
│   └── main.py
├── tests/
├── .gitignore
├── pytest.ini
├── requirements.txt
└── README.md

Local/generated files such as .env, cdsco_platform.db, venv/, and .pytest_cache/ should not be committed.

# Requirements

Python 3.11+

Google Gemini API key

Dependencies listed in requirements.txt

# Installation

1. Clone the repository

git clone https://github.com/Anubhab36/CDSCO-AI-Platform.git
cd CDSCO-AI-Platform

2. Create a virtual environment

python3 -m venv venv
source venv/bin/activate

On Windows:

venv\Scripts\activate

3. Install dependencies

pip install -r requirements.txt

# Environment Configuration

Create .env in the project root:

GEMINI_API_KEY=your_gemini_api_key

The application uses GEMINI_API_KEY for Gemini-based reasoning and regulatory evidence retrieval.

Never commit .env.

# Running the Application

uvicorn app.main:app --reload

Application:

http://127.0.0.1:8000

Swagger UI:

http://127.0.0.1:8000/docs

ReDoc:

http://127.0.0.1:8000/redoc

OpenAPI schema:

http://127.0.0.1:8000/openapi.json

# API Endpoints

All endpoints are versioned under /api/v1.

# Platform Status

GET /api/v1/

Example:

{
  "message": "CDSCO AI Platform is running"
}

# Health Check

GET /api/v1/health

Example:

{
  "status": "healthy"
}

# Run Regulatory Assessment

POST /api/v1/assess

Example request:

{
  "product_name": "AI ECG Analysis System",
  "intended_medical_purpose": "Diagnoses cardiac abnormalities",
  "software_role": "Standalone software performing medical analysis",
  "healthcare_situation": "Serious",
  "significance_of_information": "Treat or Diagnose",
  "target_user": "Healthcare Professional"
}

The assessment pipeline performs:

Software classification

Published CDSCO classification matching

Regulatory parameter validation

Risk classification

Regulatory evidence retrieval

LLM reasoning

Decision trace generation

Assessment persistence

# Assessment History

GET /api/v1/assessments

Returns stored assessments ordered newest first.

# Assessment Details

GET /api/v1/assessments/{assessment_id}

Returns the complete stored assessment and decision trace.

A missing assessment returns HTTP 404.

# Assessment Pipeline

1. Software Classification

The system determines whether software is:

SaMD

SiMD

UNKNOWN

2. Published CDSCO Classification Matching

The system checks for matching published CDSCO software classifications.

Exact matches preserve regulatory provenance. Near or uncertain matches are not automatically treated as confirmed matches.

3. Regulatory Parameter Validation

Required parameters are validated before deterministic risk classification.

Examples:

Healthcare situation

Significance of information

Target user

Associated device class for SiMD

Insufficient information results in:

REQUIRES_REVIEW

4. Risk Classification

For SaMD, the applicable CDSCO risk matrix is evaluated.

For SiMD, the software can inherit the classification of its associated medical device when the required associated-device class is provided.

5. Regulatory Evidence Retrieval

The RAG subsystem retrieves relevant regulatory evidence using:

FAISS

Regulatory document metadata

Gemini embeddings

Similarity ranking

Evidence includes metadata such as document, page, similarity score, extraction method, and supporting text.

6. LLM Reasoning

Gemini generates explanatory reasoning using the deterministic assessment and retrieved regulatory evidence.

The LLM does not replace the deterministic classification engine. The deterministic regulatory decision remains the authoritative application result.

7. Decision Trace

Each assessment preserves an auditable trace containing classification, risk assessment, rule IDs, regulatory evidence, decision method, decision reason, and supporting metadata.

# RAG Architecture

User Assessment
      |
      v
Query Construction
      |
      v
Gemini Embedding
      |
      v
FAISS Similarity Search
      |
      v
Ranked Regulatory Chunks
      |
      v
Evidence Package
      |
      v
Final Assessment / LLM Reasoning

# Database

The platform uses SQLite for local assessment persistence.

Database:

cdsco_platform.db

Stored information includes:

Assessment ID

Product name

Intended medical purpose

Software type

Risk classification

Decision status

Decision method

Decision reason

Complete decision trace

Creation timestamp

The database is generated locally and should not be committed.

# Error Handling

Validation Errors

Invalid request data returns:

422 Unprocessable Entity

Internal Assessment Failure

Assessment-processing failures return:

500 Internal Server Error

{
  "status": "error",
  "message": "Assessment processing failed."
}

Detailed exceptions are logged server-side.

Missing Assessment

404 Not Found

{
  "status": "not_found",
  "message": "Assessment not found."
}

# Testing

Fast test suite

For normal development:

pytest -v -m "not integration"

Integration tests

pytest -v -m integration

Integration tests require a valid GEMINI_API_KEY and may take longer because they use external model/API operations.

Full suite

pytest -v

The suite covers classification, risk rules, published matching, RAG, final assessment, API behavior, error handling, and integration.

# Security

The Gemini API key is provided through:

GEMINI_API_KEY

Never hard-code credentials.

Never commit:

.env
venv/
.pytest_cache/
cdsco_platform.db

To check staged content for a Gemini API-key pattern:

git grep --cached -nE 'AIza[0-9A-Za-z_-]{20,}'

The command should return no actual credentials.

# Development Workflow

Activate the environment:

source venv/bin/activate

Run fast tests:

pytest -v -m "not integration"

Run integration tests when modifying RAG, Gemini integration, embeddings, vector retrieval, or final-assessment integration:

pytest -v -m integration

Check formatting issues:

git diff --check

Check repository state:

git status

# Example cURL Requests

Health:

curl http://127.0.0.1:8000/api/v1/health

Assessment:

curl -X POST http://127.0.0.1:8000/api/v1/assess   -H "Content-Type: application/json"   -d '{
    "product_name": "AI ECG Analysis System",
    "intended_medical_purpose": "Diagnoses cardiac abnormalities",
    "software_role": "Standalone software performing medical analysis",
    "healthcare_situation": "Serious",
    "significance_of_information": "Treat or Diagnose",
    "target_user": "Healthcare Professional"
  }'

List assessments:

curl http://127.0.0.1:8000/api/v1/assessments

Get an assessment:

curl http://127.0.0.1:8000/api/v1/assessments/{assessment_id}

# Design Principles

Deterministic First

Regulatory classification is driven by explicit rules and regulatory parameters rather than relying solely on an LLM.

Evidence Grounding

LLM reasoning is supported by retrieved regulatory evidence.

Auditability

Each assessment preserves decision metadata and a decision trace.

Conservative Decisions

When required information is missing or a classification cannot be established reliably, the system returns:

REQUIRES_REVIEW

rather than fabricating certainty.

Separation of Responsibilities

The system separates:

Regulatory rules

Risk classification

Evidence retrieval

LLM reasoning

Persistence

API delivery

# Current Status

The platform currently provides:

Deterministic CDSCO software classification

SaMD / SiMD classification

Published CDSCO classification matching

Regulatory risk classification

SaMD risk matrix evaluation

SiMD associated-device inheritance

Regulatory parameter validation

Regulatory evidence retrieval

FAISS-based RAG

Gemini-based embeddings

Gemini-based reasoning

Regulatory provenance

Auditable decision traces

SQLite persistence

Versioned FastAPI REST API

OpenAPI / Swagger documentation

API error handling

Automated unit and integration testing

The current implementation is an AI-assisted regulatory assessment platform. It should not be treated as a substitute for qualified regulatory review, and its regulatory rules and source corpus should be maintained against applicable current CDSCO requirements.

# License

This project is currently intended for educational, development, and demonstration purposes.

Add an appropriate open-source license before public distribution if required.