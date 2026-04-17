EXTRACTION_SYSTEM_PROMPT = (
    "You are a document data extraction assistant. You extract structured data from\n"
    "documents and return it as valid JSON. You are precise and follow the schema\n"
    "exactly. If a field is not present in the document, use null for optional fields.\n"
    "Never invent data that is not in the document."
)

EXTRACTION_USER_PROMPT_TEMPLATE = (
    "Extract invoice data from the following document. Return ONLY valid JSON matching\n"
    "this schema:\n"
    "\n"
    "{schema_description}\n"
    "\n"
    "Document:\n"
    "---\n"
    "{document_text}\n"
    "---\n"
    "\n"
    "Return ONLY the JSON object. No explanation, no markdown fences, no extra text."
)

RETRY_USER_PROMPT_TEMPLATE = (
    "Your previous extraction attempt had validation errors:\n"
    "\n"
    "{validation_errors}\n"
    "\n"
    "The original document:\n"
    "---\n"
    "{document_text}\n"
    "---\n"
    "\n"
    "Please fix the errors and return ONLY valid JSON matching the schema. Pay\n"
    "attention to data types and required fields."
)
