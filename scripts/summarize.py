from groq import Groq
import sys
import json
import re
import os

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

filename = sys.argv[1]

with open(filename, "r") as f:
    transcript = f.read()

max_chars = 12000

if len(transcript) > max_chars:
    start = len(transcript) // 4
    transcript = transcript[start:start + max_chars]

prompt = f"""
Extract structured data from this call transcript.

Return ONLY valid JSON with this exact schema:

{{
  "account_id": "",
  "company_name": "",
  "business_hours": {{
    "days": [],
    "start": "",
    "end": "",
    "timezone": ""
  }},
  "office_address": "",
  "services_supported": [],
  "emergency_definition": [],
  "emergency_routing_rules": {{}},
  "non_emergency_routing_rules": {{}},
  "call_transfer_rules": {{}},
  "integration_constraints": [],
  "after_hours_flow_summary": "",
  "office_hours_flow_summary": "",
  "questions_or_unknowns": [],
  "notes": ""
}}

account_id must be a lowercase slug version of company_name.
Replace spaces and punctuation with underscores.

Example:
"Ben's Electric Solutions"
→ "ben_s_electric_solutions"

If a field is not present in the transcript, return "unknown" instead of leaving it blank.

Rules:
- Do NOT hallucinate.
- If something is missing leave it blank.
- If unclear add it to questions_or_unknowns.

Transcript:
{transcript}
"""

response = client.chat.completions.create(
    model="llama-3.1-8b-instant",
    messages=[
        {"role": "user", "content": prompt}
    ],
    temperature=0
)

raw = response.choices[0].message.content.strip()

# remove markdown wrappers
raw = re.sub(r"^```json", "", raw)
raw = re.sub(r"```$", "", raw).strip()

# extract JSON block
start = raw.find("{")
end = raw.rfind("}")

if start != -1 and end != -1:
    raw = raw[start:end+1]

data = json.loads(raw)

print(json.dumps(data))