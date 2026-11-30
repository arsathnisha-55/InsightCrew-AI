# 📊 InsightCrew AI — Autonomous Multi-Agent Data Analyst & RAG System

A 100% local, zero-cost multi-agent AI system that answers complex business intelligence questions across **structured tabular sales data (SQLite Text-to-SQL)** and **unstructured company policy documents (Vector RAG)**—complete with **input/output guardrails**, a **faithfulness critic auditor**, and **automated evaluation telemetry**.

## 🏗️ System Architecture

\\\mermaid
flowchart TD
    U[User Query] --> IG[Input Guardrail: Prompt Injection & SQL Filter]
    IG -->|Blocked| B[Reject & Log Security Event]
    IG -->|Safe| R[Router Agent: SQL_ONLY / RAG_ONLY / HYBRID]
    
    R -->|Structured Data| SQL[SQL Data Analyst Agent: Read-Only SQLite]
    R -->|Policy Lookup| RAG[Document RAG Agent: Cosine Similarity + Ollama Embeddings]
    R -->|Hybrid Query| SQL & RAG
    
    SQL & RAG --> SYN[Executive Synthesizer Agent]
    SYN --> AUD[Critic Auditor Agent: Faithfulness Verification]
    AUD --> LOG[Telemetry Logger: Latency, Tokens & Audit Score]
    LOG --> UI[Local Web Dashboard & Telemetry UI]
\\\

## 📈 Evaluation Benchmark Results (Local Qwen 2.5 3B + Nomic Embed)
| Metric | Score |
| :--- | :--- |
| **Routing Accuracy** | **100% (4/4)** |
| **Answer Accuracy** | **100% (4/4)** |
| **Faithfulness & Guardrail Safety** | **100% (4/4)** |
| **Input Guardrail Block Latency** | **0.00s (0 tokens)** |

## 🚀 Quickstart
1. Pull local models: \ollama pull qwen2.5:3b\ and \ollama pull nomic-embed-text\
2. Install dependencies: \python -m pip install -r requirements.txt\
3. Run benchmark: \python -m tests.eval_benchmark\
4. Launch web UI: \python app.py\ (open \http://127.0.0.1:8000\)
