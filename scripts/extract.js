const fs = require('fs');

const transcript = fs.readFileSync(process.argv[2], 'utf8').toLowerCase();
let memo = JSON.parse(fs.readFileSync('./schema_memo.json'));

// Basic identity
memo.account_id = "bens-electric-solutions";
memo.company_name = "Ben's Electric Solutions";

// Detect CRM
if (transcript.includes("jobber")) {
  memo.notes = "Uses Jobber CRM";
}

// Services detection
const services = [
  { keyword: "ev", name: "EV charger installation" },
  { keyword: "hot tub", name: "Hot tub electrical hookup" },
  { keyword: "panel", name: "Panel changes" },
  { keyword: "renovation", name: "Renovations" },
  { keyword: "troubleshooting", name: "Troubleshooting" },
  { keyword: "custom home", name: "Custom home electrical" },
  { keyword: "tenant", name: "Tenant improvements" }
];

services.forEach(service => {
  if (transcript.includes(service.keyword)) {
    memo.services_supported.push(service.name);
  }
});

// Emergency detection
if (transcript.includes("emergency")) {
  memo.emergency_definition.push(
    "Mentions emergency services but details not confirmed"
  );
}

// After hours logic
if (transcript.includes("after hours")) {
  memo.after_hours_flow_summary =
    "Ben personally handles after-hours calls.";
}

// Missing required fields
if (!transcript.includes("monday") &&
    !transcript.includes("tuesday") &&
    !transcript.includes("am") ) {
  memo.questions_or_unknowns.push("Exact business hours");
}

if (!transcript.includes("timezone")) {
  memo.questions_or_unknowns.push("Timezone not specified");
}

console.log(JSON.stringify(memo, null, 2));