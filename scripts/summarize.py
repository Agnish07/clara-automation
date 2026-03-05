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
    first = transcript[:6000]
    last = transcript[-6000:]
    transcript = first + "\n...\n" + last

prompt = f"""
You are an information extraction system.

Your task is to extract structured configuration data for a phone answering agent
from a business call transcript.

Carefully read the ENTIRE transcript before answering.

Return ONLY valid JSON matching the exact schema below.

Do NOT include explanations, markdown, or extra text.

SCHEMA:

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

EXTRACTION RULES:

1. account_id
Convert company_name into a lowercase slug.
Replace spaces and punctuation with underscores.

Example:
"Ben's Electric Solutions"
→ "ben_s_electric_solutions"

2. BUSINESS HOURS
If the transcript contains phrases like:

- Monday to Friday
- weekdays
- open from 8 to 4:30
- 8am to 4:30pm

Convert them to:

days → explicit list
start → HH:MM 24h format
end → HH:MM 24h format

Example:

"Monday to Friday 8 to 4:30"

→

"business_hours": {{
  "days": ["Monday","Tuesday","Wednesday","Thursday","Friday"],
  "start": "08:00",
  "end": "16:30",
  "timezone": ""
}}

3. SERVICES
Extract services customers may call about, such as:

- service calls
- scheduling appointments
- requesting quotes
- support

4. EMERGENCIES
If the transcript defines emergency callers (ex: builders, gas stations),
add them to:

emergency_definition

and describe routing rules.

5. CALL ROUTING
Extract instructions like:

- forward to Clara
- transfer to second number
- patch through

Store these under call_transfer_rules or routing rules.

6. AFTER HOURS / OFFICE HOURS
Summarize how calls are handled during:

after_hours
office_hours

7. UNKNOWN INFORMATION
If something is missing or unclear,
add it to:

questions_or_unknowns

Example:

"office address not mentioned"

8. IMPORTANT
Do NOT hallucinate information.
Only extract what is present in the transcript.
Think step-by-step internally before producing the final JSON.

If a field is missing, leave it empty and record the question.

TRANSCRIPT:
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