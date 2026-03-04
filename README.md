# Clara AI Automation Pipeline

## Overview
This project builds an automation pipeline that converts customer calls into structured AI agent configurations for Clara.

The system processes two stages:

1. Demo Call → Preliminary Agent (v1)
2. Onboarding Call → Updated Agent (v2)

The pipeline extracts structured data, generates an agent specification, and stores versioned configurations.

---

## Architecture

Pipeline A (Demo Call)

Transcript → Flask API → LLM Extraction → n8n Workflow → Account Memo JSON (v1) → Agent Spec (v1) → Stored in /outputs

Pipeline B (Onboarding Call)

Transcript → Flask API → LLM Extraction → n8n Workflow → Updated Memo JSON (v2) → Updated Agent Spec (v2) → Versioned Storage

---

## Tech Stack

Python (Flask API)  
n8n (automation orchestrator)  
Groq API (free LLM)  
Whisper (local transcription)  
Docker (n8n hosting)  
JSON file storage  

All tools are used under free tiers only.

---

## Project Structure

clara-automation/

scripts/
    summarize.py
    server.py

files/
    demo_calls/
    onboarding_calls/

outputs/
    accounts/
        <account_id>/
            v1/
                memo.json
                agent.json
            v2/
                memo.json
                agent.json
                versions/
            changelog/
                changes.json

docker-compose.yml  
README.md

---

## Running the Project

Start n8n

docker compose up -d

Start Flask server

python scripts/server.py

Run demo pipeline

curl -X POST http://localhost:5001/process -H "Content-Type: application/json" -d '{"filename":"demo_call.txt"}'

Run onboarding update

curl -X POST http://localhost:5001/onboarding -H "Content-Type: application/json" -d '{"filename":"onboarding_call.txt"}'

---

## Outputs

Each account produces:

- Structured account memo
- Retell agent configuration
- Versioned updates (v1 → v2)
- Changelog showing differences

Example:

outputs/accounts/ben_s_electric_solutions/
    v1/
    v2/
    changelog/

---

## Notes

- System avoids hallucinating missing data
- Unknown fields are stored in questions_or_unknowns
- The pipeline is reproducible and runs locally
