from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import re
import uvicorn

# -----------------------------
# APP SETUP
# -----------------------------
app = FastAPI(title="AI-on-FHIR Backend")

# Enable CORS (so frontend can call the API)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins (you can restrict later)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# MODELS
# -----------------------------
class QueryIn(BaseModel):
    query: str


# -----------------------------
# FAKE FHIR DATA
# -----------------------------
CONDITION_MAP = {
    "diabetes": {"system": "http://snomed.info/sct", "code": "44054006", "display": "Diabetes mellitus"},
    "hypertension": {"system": "http://snomed.info/sct", "code": "38341003", "display": "Hypertensive disorder"},
    "asthma": {"system": "http://snomed.info/sct", "code": "195967001", "display": "Asthma"},
}

# -----------------------------
# HELPER FUNCTION
# -----------------------------
def extract_age_conditions(text):
    """
    Return dict with possible filters: age_operator, age_value, condition
    Examples:
        "over 50" -> {">", 50}
        "between 20 and 40" -> {min: 20, max: 40}
    """
    text_low = text.lower()
    found_condition = None
    for k in CONDITION_MAP:
        if k in text_low:
            found_condition = k
            break

    age_operator, age_value, age_min, age_max = None, None, None, None
    m = re.search(r"between\s+(\d{1,3})\s+and\s+(\d{1,3})", text_low)
    if m:
        age_min, age_max = int(m.group(1)), int(m.group(2))
    elif re.search(r"over\s+(\d{1,3})", text_low):
        age_operator, age_value = ">", int(re.search(r"over\s+(\d{1,3})", text_low).group(1))
    elif re.search(r"under\s+(\d{1,3})", text_low):
        age_operator, age_value = "<", int(re.search(r"under\s+(\d{1,3})", text_low).group(1))

    return {"condition": found_condition, "age_operator": age_operator, "age_value": age_value, "age_min": age_min, "age_max": age_max}


# -----------------------------
# ROUTES
# -----------------------------
@app.post("/query")
def query_fhir(input: QueryIn):
    parsed = extract_age_conditions(input.query)
    fhir_request = {"resourceType": "Patient", "query": {}}

    if parsed["condition"]:
        fhir_request["query"]["Condition.code"] = CONDITION_MAP[parsed["condition"]]
    if parsed["age_operator"] and parsed["age_value"]:
        fhir_request["query"]["Patient.birthDate"] = f"{parsed['age_operator']}{parsed['age_value']}"
    elif parsed["age_min"] and parsed["age_max"]:
        fhir_request["query"]["Patient.birthDateRange"] = {"min": parsed["age_min"], "max": parsed["age_max"]}

    fake_patients = [
        {"name": "John Doe", "age": 55, "condition": "Diabetes"},
        {"name": "Jane Smith", "age": 63, "condition": "Hypertension"},
        {"name": "Alex Johnson", "age": 47, "condition": "Asthma"},
        {"name": "Mary Brown", "age": 52, "condition": "Diabetes"},
    ]

    results = [
        p for p in fake_patients
        if (not parsed["condition"] or p["condition"].lower() == parsed["condition"])
        and (not parsed["age_value"] or (
            (parsed["age_operator"] == ">" and p["age"] > parsed["age_value"]) or
            (parsed["age_operator"] == "<" and p["age"] < parsed["age_value"])
        ))
    ]

    return {"query": input.query, "parsed": parsed, "fhir_request": fhir_request, "results": results}


@app.post("/parse")
async def parse_text(request: Request):
    data = await request.json()
    query = data.get("query", "").lower()

    # Simple text interpretation logic
    if "fever" in query or "temperature" in query:
        result = "Possible fever detected"
    elif "heart" in query or "cardiac" in query:
        result = "Heart-related condition"
    elif "normal" in query:
        result = "All values within normal range"
    elif "diabetes" in query:
        result = "Condition suggests diabetes risk"
    else:
        result = "Unable to determine condition"

    return {"result": result}


# -----------------------------
# MAIN ENTRY
# -----------------------------
@app.get("/")
def read_root():
    return {"message": "FHIR Backend is running successfully!"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
