# CDSCO AI Platform

An AI-assisted regulatory assessment platform for medical device software under India's Medical Devices Rules (MDR-2017) and related CDSCO guidance.

The platform combines:

- Deterministic regulatory classification rules
- Published CDSCO classification matching
- CDSCO regulatory evidence retrieval using local RAG
- Local FAISS vector search
- Local MiniLM embeddings through Ollama
- Local Qwen 3 0.6B regulatory reasoning
- SQLite persistence
- Auditable decision traces
- FastAPI REST APIs
- Browser-based assessment interface

The core design principle is:

> The deterministic regulatory engine makes the classification decision. The RAG system retrieves supporting regulatory evidence. The local LLM explains the result without overriding the deterministic decision.

---

# 1. Project Objective

The objective of the CDSCO AI Platform is to provide an auditable software-assisted workflow for assessing medical device software under the Indian regulatory framework.

The platform is designed to answer questions such as:

- Is the software potentially medical device software?
- Is the software SaMD or SiMD?
- What risk classification pathway applies?
- Can a deterministic rule determine the risk class?
- Which CDSCO regulatory documents support the assessment?
- What regulatory evidence was retrieved?
- What reasoning can be generated from that evidence?
- What decision trace was produced?

The system is intentionally designed so that the LLM is not the authoritative classification engine.

---

# 2. Architecture

                         ┌─────────────────────────┐
                         │     Browser Frontend     │
                         │       HTML/CSS/JS        │
                         └────────────┬────────────┘
                                      │
                                      ▼
                         ┌─────────────────────────┐
                         │        FastAPI          │
                         │       REST API          │
                         └────────────┬────────────┘
                                      │
                     ┌────────────────┴────────────────┐
                     │                                 │
                     ▼                                 ▼
          ┌────────────────────┐             ┌────────────────────┐
          │ Deterministic      │             │ Regulatory RAG     │
          │ Rule Engine        │             │ FAISS + MiniLM     │
          └─────────┬──────────┘             └─────────┬──────────┘
                    │                                  │
                    │ Classification                   │ Evidence
                    │                                  │
                    └──────────────┬───────────────────┘
                                   ▼
                         ┌─────────────────────────┐
                         │     Local Ollama        │
                         │      Qwen 3 0.6B        │
                         │  Constrained Reasoning  │
                         └────────────┬────────────┘
                                      │
                                      ▼
                         ┌─────────────────────────┐
                         │    Final Assessment     │
                         │  Result + Evidence +    │
                         │     Decision Trace      │
                         └────────────┬────────────┘
                                      │
                                      ▼
                         ┌─────────────────────────┐
                         │         SQLite          │
                         │   Assessment History    │
                         └─────────────────────────┘

---

# 3. Core Design Principle

The platform follows a deterministic-first architecture.

## Deterministic Engine

The deterministic engine is responsible for:

- Software classification
- Risk classification
- Published CDSCO classification matching
- Regulatory parameter validation
- SaMD risk matrix evaluation
- SiMD associated-device classification
- Human-review determination where the deterministic pathway cannot determine the result

## RAG Layer

The RAG layer is responsible for:

- Retrieving relevant CDSCO regulatory material
- Searching indexed regulatory documents
- Preserving document and page provenance
- Providing evidence to the reasoning layer

## Local LLM

The local Qwen model is responsible only for:

- Explaining deterministic results
- Summarizing supplied regulatory evidence
- Identifying uncertainty within the supplied evidence
- Producing structured regulatory interpretation

The LLM must not:

- Invent regulatory requirements
- Invent CDSCO classifications
- Override deterministic results
- Treat semantic similarity alone as proof of applicability
- Independently replace the classification engine

---

# 4. Technology Stack

## Backend

- Python
- FastAPI
- Pydantic
- SQLAlchemy
- SQLite
- Uvicorn

## Regulatory Rules

- Python rule engine
- Machine-readable regulatory rules
- Published CDSCO classification matching
- SaMD risk matrix
- Regulatory parameter validation

## RAG

- FAISS
- NumPy
- Ollama
- all-minilm
- Local regulatory document metadata
- Provenance-preserving document chunks

## LLM

- Ollama
- Qwen 3 0.6B
- Local CPU inference

## Frontend

- HTML
- CSS
- Vanilla JavaScript

No Node.js or frontend build system is required.

---

# 5. Project Structure

cdsco-ai-platform/
│
├── app/
│   ├── api/
│   │   ├── routes.py
│   │   └── __init__.py
│   │
│   ├── core/
│   │   ├── database.py
│   │   └── __init__.py
│   │
│   ├── llm/
│   │   ├── reasoning.py
│   │   └── __init__.py
│   │
│   ├── models/
│   │   ├── assessment.py
│   │   ├── assessment_detail.py
│   │   ├── assessment_history.py
│   │   ├── database_models.py
│   │   ├── decision.py
│   │   ├── decision_trace.py
│   │   ├── evidence.py
│   │   ├── final_assessment.py
│   │   └── ...
│   │
│   ├── rag/
│   │   ├── chunker.py
│   │   ├── decision_trace.py
│   │   ├── document_loader.py
│   │   ├── document_registry.json
│   │   ├── evidence.py
│   │   ├── pdf_loader.py
│   │   ├── retriever.py
│   │   ├── vector_store.py
│   │   └── ...
│   │
│   ├── rules/
│   │   ├── classification.py
│   │   ├── conflict_resolver.py
│   │   ├── parameter_validation.py
│   │   ├── published_classification.py
│   │   ├── risk_classification.py
│   │   ├── rule_evaluator.py
│   │   ├── samd_risk_matrix.py
│   │   └── ...
│   │
│   ├── services/
│   │   ├── final_assessment.py
│   │   ├── integrated_assessment.py
│   │   └── ...
│   │
│   └── main.py
│
├── frontend/
│   ├── index.html
│   ├── app.js
│   └── style.css
│
├── tests/
├── cdsco_platform.db
├── requirements.txt
├── pytest.ini
├── README.md
└── .gitignore

---

# 6. Regulatory Assessment Pipeline

User Assessment
      │
      ▼
Input Validation
      │
      ▼
Published CDSCO Classification
      │
      ├── MATCHED ───────────────► Determined Result
      │
      ▼
Software Type Pathway
      │
      ├── SaMD
      │
      └── SiMD
      │
      ▼
Regulatory Parameter Validation
      │
      ▼
Machine-Readable Rules
      │
      ▼
SaMD Risk Matrix / SiMD Device Class
      │
      ▼
Deterministic Risk Classification
      │
      ▼
Regulatory Evidence Retrieval
      │
      ▼
Local Qwen Reasoning
      │
      ▼
Final Assessment
      │
      ▼
Decision Trace + SQLite

---

# 7. Software Classification

The platform supports the following software pathways:

- SaMD
- SiMD
- UNKNOWN

The classification engine considers the supplied assessment information and available regulatory rules.

If the software pathway cannot be determined from the available information, the engine can return:

    status: REQUIRES_REVIEW
    software classification: UNKNOWN

This prevents the system from inventing a classification.

---

# 8. Risk Classification

The platform supports the CDSCO software risk-classification workflow.

The supported medical-device risk classes are:

    Class A
    Class B
    Class C
    Class D

For SaMD, the platform uses the deterministic SaMD risk matrix based on the supplied regulatory parameters.

Relevant assessment parameters include:

- Significance of information
- Healthcare situation
- Intended medical purpose
- Target user
- Degree of automation
- Software role
- Other regulatory classification parameters

For SiMD, the platform can use the associated medical-device risk class where applicable.

---

# 9. Published CDSCO Classification

Before applying the generic rule engine, the platform checks whether the product matches a published CDSCO software classification entry.

This pathway has priority because a published classification can provide a directly applicable regulatory classification.

Example result:

    {
      "status": "DETERMINED",
      "risk_classification": "C",
      "decision_method": "PUBLISHED_CLASSIFICATION"
    }

The system also preserves:

- Rule ID
- Source
- Match type
- Match confidence
- Provenance
- Regulatory reason

---

# 10. Regulatory Evidence Retrieval

The RAG system uses locally indexed CDSCO documents.

The local vector store currently contains hundreds of provenance-preserving regulatory chunks.

Each chunk contains metadata such as:

    {
      "document_id": "CDSCO-MDSW-2026",
      "page_number": 20,
      "chunk_index": 1,
      "extraction_method": "text",
      "text": "..."
    }

The retrieval process:

1. Receives a regulatory query
2. Generates a local embedding using Ollama
3. Searches the FAISS index
4. Calculates similarity scores
5. Applies regulatory concept and anchor boosts
6. Reranks retrieved material
7. Returns the highest-ranked evidence
8. Preserves document and page provenance

The retriever also uses regulatory terminology and anchor phrases to improve retrieval of relevant provisions such as:

- Risk classification of MDSW
- Risk class
- Table 2
- Significance of information
- Healthcare situation
- First Schedule
- Intended purpose
- Same risk class

Semantic similarity is treated as a retrieval signal, not as proof that a regulation applies.

---

# 11. Local LLM Reasoning

The platform uses:

    Model: qwen3:0.6b
    Runtime: Ollama

The model runs locally rather than relying on an external hosted LLM API.

The reasoning prompt supplies:

- Assessment information
- Deterministic result
- Regulatory evidence

The model produces structured sections:

    1. Assessment Summary
    2. Deterministic Result
    3. Regulatory Evidence
    4. Interpretation
    5. Uncertainties
    6. Human Review Requirements

The reasoning layer is explicitly constrained.

For example, if the deterministic engine returns:

    Risk classification: B
    Status: DETERMINED
    Decision method: SAMD_RISK_MATRIX

the LLM must explain that result rather than replacing it with another classification.

The LLM is therefore an explanatory component, not the regulatory decision-maker.

---

# 12. Decision Trace

Every final assessment contains an auditable decision trace.

The trace can contain:

- Assessment ID
- Timestamp
- Software type
- Risk classification
- Decision status
- Decision method
- Applied rules
- Rule descriptions
- Regulatory sources
- Decision reason
- Human-review state
- Regulatory evidence

Example:

    {
      "software_type": "SaMD",
      "risk_classification": "B",
      "decision_status": "DETERMINED",
      "decision_method": "SAMD_RISK_MATRIX",
      "requires_human_review": false
    }

The decision trace is also persisted in SQLite.

---

# 13. Database

The platform uses SQLite for assessment persistence.

Database file:

    cdsco_platform.db

Stored assessment information includes:

- Assessment ID
- Product name
- Intended medical purpose
- Software type
- Risk classification
- Decision status
- Decision method
- Decision reason
- Complete decision trace
- Creation timestamp

This allows previously completed assessments to be retrieved through the API.

The assessment history endpoint has been tested with multiple stored assessments, including:

- Determined SaMD assessments
- Published CDSCO classifications
- Assessments requiring review
- SiMD assessments
- Historical assessment records

---

# 14. REST API

The API is implemented using FastAPI.

Base URL:

    http://localhost:8000

## Platform Status

    GET /api/v1/

## Health Check

    GET /api/v1/health

Example:

    {
      "status": "healthy"
    }

## Run Assessment

    POST /api/v1/assess

## List Assessments

    GET /api/v1/assessments

Returns previously stored assessments ordered from newest to oldest.

## Get Assessment

    GET /api/v1/assessments/{assessment_id}

Returns the complete stored assessment including its decision trace.

---

# 15. API Documentation

FastAPI automatically provides interactive API documentation.

Open:

    http://localhost:8000/docs

Alternative ReDoc documentation:

    http://localhost:8000/redoc

The Swagger interface can be used to submit assessment requests and inspect API responses without requiring a separate API client.

---

# 16. Browser Frontend

The platform includes a browser-based interface built with:

- HTML
- CSS
- Vanilla JavaScript

The frontend does not require React, Node.js, npm, Vite, or another JavaScript build system.

The interface provides:

- API status indicator
- Regulatory assessment form
- Software classification inputs
- Risk-classification parameters
- Assessment submission
- Deterministic result display
- Regulatory evidence display
- Local LLM reasoning
- Decision trace
- Error handling
- Loading state during assessment execution

The frontend communicates directly with the FastAPI backend.

Open:

    http://localhost:8000/

---

# 17. Running the Project

## 17.1 Clone the repository

    git clone https://github.com/Anubhab36/CDSCO-AI-Platform.git
    cd CDSCO-AI-Platform

## 17.2 Create a virtual environment

    python3 -m venv venv

Activate it:

    source venv/bin/activate

## 17.3 Install Python dependencies

    pip install -r requirements.txt

---

# 18. Ollama Setup

The project uses Ollama for local embeddings and local reasoning.

The required models are:

    all-minilm
    qwen3:0.6b

Pull them with:

    ollama pull all-minilm
    ollama pull qwen3:0.6b

Verify:

    ollama list

---

# 19. Start Ollama

Make sure Ollama is running:

    ollama serve

In another terminal:

    ollama ps

The platform uses the local models for:

- Embedding generation
- Regulatory evidence retrieval
- Regulatory explanation

No external LLM API is required for the core reasoning workflow.

---

# 20. Start FastAPI

Activate the virtual environment:

    source venv/bin/activate

Start the application:

    uvicorn app.main:app --host 0.0.0.0 --port 8000

The application will be available at:

    http://localhost:8000/

API documentation:

    http://localhost:8000/docs

---

# 21. Example Assessment

Example input:

    {
      "product_name": "Example Medical Imaging Software",
      "intended_medical_purpose": "Software intended to assist healthcare professionals in reviewing medical images.",
      "software_role": "Clinical decision support",
      "associated_device_class": "UNKNOWN",
      "software_type_indicator": "SaMD",
      "significance_of_information": "Drive Clinical Management",
      "healthcare_situation": "Serious",
      "target_user": "Healthcare Professional",
      "operating_environment": "Clinical",
      "degree_of_automation": "Assisted"
    }

Example deterministic result:

    Software classification: SaMD
    Risk classification: B
    Status: DETERMINED
    Decision method: SAMD_RISK_MATRIX
    Rule ID: MDR-SW-SAMD-MATRIX-001

The final response also contains retrieved regulatory evidence and constrained local LLM reasoning.

---

# 22. Example API Request

    curl -X POST \
      http://localhost:8000/api/v1/assess \
      -H "Content-Type: application/json" \
      -d '{
        "product_name": "Example Medical Imaging Software",
        "intended_medical_purpose": "Software intended to assist healthcare professionals in reviewing medical images.",
        "software_role": "Clinical decision support",
        "associated_device_class": "UNKNOWN",
        "software_type_indicator": "SaMD",
        "significance_of_information": "Drive Clinical Management",
        "healthcare_situation": "Serious",
        "target_user": "Healthcare Professional",
        "operating_environment": "Clinical",
        "degree_of_automation": "Assisted"
      }'

---

# 23. Assessment History

Previously completed assessments can be queried using:

    curl http://localhost:8000/api/v1/assessments

An individual assessment can be retrieved with:

    curl http://localhost:8000/api/v1/assessments/{assessment_id}

The response includes the complete decision trace.

Example stored assessment information includes:

    assessment_id
    product_name
    intended_medical_purpose
    software_type
    risk_classification
    decision_status
    decision_method
    decision_reason
    decision_trace
    created_at

---

# 24. Human Review

The platform does not attempt to eliminate regulatory judgment.

Human review can be required when:

- Required classification parameters are missing
- The software pathway cannot be determined
- No deterministic classification rule applies
- Regulatory information is insufficient
- A published classification does not resolve the assessment
- The applicable regulatory interpretation requires expert judgment

The LLM does not independently decide whether regulatory review is unnecessary.

If the deterministic engine returns REQUIRES_REVIEW, the reasoning layer is instructed to explicitly preserve that status.

If the deterministic engine returns DETERMINED, the reasoning layer does not claim that additional human review is unnecessary unless that conclusion is explicitly supplied by the deterministic result.

---

# 25. Auditability

A major design goal is reproducibility.

For each assessment, the platform attempts to preserve:

    Input
      ↓
    Classification pathway
      ↓
    Applied rule
      ↓
    Rule result
      ↓
    Risk classification
      ↓
    Regulatory evidence
      ↓
    LLM interpretation
      ↓
    Final decision trace

This allows a reviewer to inspect why a result was produced rather than receiving only a black-box answer.

The stored decision trace can be retrieved later through the assessment-detail API endpoint.

---

# 26. Testing

The project contains automated tests under:

    tests/

Run:

    pytest

Python source files can also be syntax checked using:

    python -m py_compile app/main.py
    python -m py_compile app/rag/retriever.py
    python -m py_compile app/llm/reasoning.py
    python -m py_compile app/services/final_assessment.py

The complete assessment pipeline has also been manually tested with:

- SaMD assessment
- SaMD risk classification
- Published CDSCO classification
- Regulatory evidence retrieval
- Local Ollama reasoning
- Decision trace generation
- SQLite persistence
- Assessment history retrieval
- Individual assessment retrieval
- Browser/API integration

---

# 27. Resource-Constrained Local Deployment

The system is designed to run locally on relatively limited hardware.

The current local LLM configuration uses:

    Qwen 3 0.6B

The embedding model uses:

    all-minilm

Both are executed locally through Ollama.

The system has been tested in a constrained environment using CPU inference.

This design avoids requiring:

- A dedicated GPU
- A cloud LLM API
- Node.js
- A separate frontend build server

The architecture therefore provides a relatively lightweight local deployment suitable for development and demonstration environments.

---

# 28. Key Engineering Decisions

## Deterministic-first architecture

Regulatory classification is not delegated entirely to an LLM.

## Local AI

The system uses local Ollama models for reasoning and embeddings.

## Evidence provenance

Retrieved evidence retains document IDs, page numbers, extraction methods, and similarity information.

## Regulatory-aware retrieval

The retriever supplements semantic similarity with regulatory terminology and anchor matching to improve retrieval of classification-specific provisions.

## Constrained reasoning

The LLM receives the deterministic result and is instructed to explain rather than replace it.

## Auditability

Every final assessment produces a decision trace.

## Persistence

Completed assessments are stored in SQLite.

## Simple frontend

The frontend uses standard HTML/CSS/JavaScript and does not require a JavaScript build system.

## API-first backend

The same assessment engine can be accessed through the browser interface or REST API.

---

# 29. Current Project Status

- [x] FastAPI backend
- [x] Structured assessment model
- [x] Software classification engine
- [x] Published CDSCO classification matching
- [x] Regulatory parameter validation
- [x] Machine-readable regulatory rules
- [x] SaMD risk matrix
- [x] SiMD classification pathway
- [x] Local FAISS vector store
- [x] Local MiniLM embeddings
- [x] Regulatory evidence retrieval
- [x] Regulatory concept boosting
- [x] Regulatory anchor matching
- [x] Evidence reranking
- [x] Evidence provenance
- [x] Local Qwen reasoning
- [x] Constrained LLM prompt
- [x] SQLite persistence
- [x] Assessment history
- [x] Individual assessment retrieval
- [x] Decision trace
- [x] FastAPI Swagger documentation
- [x] Browser frontend
- [x] Frontend-to-backend integration
- [x] End-to-end assessment workflow
- [x] Local CPU-based deployment
- [x] GitHub repository

---

# 30. Future Improvements

Potential future development areas include:

- Improved regulatory document ingestion
- More comprehensive published CDSCO classification coverage
- Additional deterministic regulatory rules
- Better evidence reranking
- Citation-aware LLM responses
- Authentication and role-based access
- More detailed assessment history UI
- Exportable regulatory assessment reports
- PDF report generation
- More extensive automated testing
- Containerized deployment
- Production database support
- Regulatory knowledge-base versioning
- Model evaluation and benchmarking
- Human reviewer workflows
- Formal validation against expert-reviewed regulatory cases

---

# 31. Regulatory Disclaimer

This platform is an AI-assisted software prototype intended for research, development, demonstration, and regulatory workflow support.

It does not replace:

- CDSCO
- The Central Licensing Authority
- A regulatory affairs professional
- Legal advice
- Formal regulatory submissions
- Official regulatory determinations

The deterministic rules implemented in this project should be validated against the current applicable regulatory sources before being used for an actual regulatory submission.

Regulatory documents and classifications may change over time.

---

# 32. Author

Anubhab Chakraborty

CDSCO AI Platform

AI-assisted regulatory assessment system for medical device software.

---

# License

This project is intended for educational, research, and prototype development purposes.

Before using the system for real regulatory decisions or submissions, the implemented rules and regulatory knowledge base should be reviewed and validated against the current official CDSCO/MDR requirements.