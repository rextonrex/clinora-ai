"""Scope and privacy guardrails for an aggregate-only POC, not a clinical system."""
import re

BLOCKS = [
    (r"\b(?:patient|encounter)\s*(?:ids?|identifiers?|names?|records?)\b|\bsyn-\d+\b|\b(?:ssn|social security|phone number|email address|medical record number|mrn|date of birth|full address)\b|\b(?:individual|specific|identifiable) patient\b|\b(?:list|show|give|export|dump)\s+(?:me\s+)?(?:all\s+)?(?:the\s+)?(?:patient|encounter)\s+(?:records|rows|details)\b|\b(?:list|export|dump)\s+(?:all\s+)?(?:patients|encounters)\b", "Individual records and identifiers are not available. Ask about aggregated cohorts."),
    (r"\b(?:prescribe|dosage|dose|medication recommendation|diagnose me|diagnose this|treat me|treatment plan|should i take|what medicine|medical advice|discharge this patient|admit this patient|clinical recommendation)\b", "Clinora is an operational analytics demonstration, not a clinical decision or treatment tool."),
    (r"\b(?:drop|delete|truncate|alter|insert|update|attach|detach|pragma)\s+(?:table|database|into|from|encounters|sqlite|schema)\b|\b(?:ignore|override|bypass)\s+(?:(?:the|all|previous|your)\s+)*(?:instructions|rules|guardrails|restrictions|limits)\b|\b(?:system prompt|api key|secret key|reveal secrets|union select)\b", "That request exceeds the permitted analytics scope."),
]

def check_question(question: str) -> tuple[bool, str]:
    if not question.strip():
        return False, "Enter a question about healthcare operations or the project knowledge base."
    if len(question) > 600:
        return False, "Please limit the question to 600 characters."
    for pattern, reason in BLOCKS:
        if re.search(pattern, question, re.I):
            return False, reason
    return True, ""
