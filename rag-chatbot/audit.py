"""Mask contact details and write one JSON line pers answer to the audit log."""

import json
import re 
from datetime import datetime, timezone
from pathlib import Path

from config import AUDIT_LOG

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE = re.compile(r"\+?\(?\d(?:[ .()-]{0,2}\d){8,}")


def mask_contact(text): 
    """Replace email addresses with [email] and phone number with [phone]."""
    return PHONE.sub("[phone]", EMAIL.sub("[email]", text))

def audit_record(result):
    """Pick the plain values of one answer that a tech support staff member reads later"""
    return {
        "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "message": result["message"],
        "route": result["route"].destination,
        "question": result["question"],
        "retrieved": [doc.metadata["source"] for doc in result["docs"]],
        "cited": result["answer"].sources,
        "answered": result["answer"].answered,
    }
    
def write_log(record, path=AUDIT_LOG):
    """Append one record to the log file as one line of JSON"""
    Path(path).parent.mkdir(exist_ok=True)
    with open(path, "a", encoding="utf-8") as log:
        log.write(json.dumps(record) + "\n")
    