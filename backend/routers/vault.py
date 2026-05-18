"""Vault API router — LAYER 5: VAULT credential proxy."""
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.db.database import get_db, VaultEntry, AuditLog
from backend.vault.store import encrypt, decrypt
from backend.vault.proxy import proxy_request

router = APIRouter()


class StoreCredentialRequest(BaseModel):
    name: str
    service: str
    api_key: str
    allowed_scopes: list[str] = []


class ProxyRequest(BaseModel):
    credential_name: str
    target_url: str
    method: str = "GET"
    headers: dict[str, str] = {}
    body: str | None = None


class CredentialInfo(BaseModel):
    name: str
    service: str
    allowed_scopes: list[str]
    created_at: str
    last_used: str | None


@router.post("/store")
async def store_credential(req: StoreCredentialRequest, db: Session = Depends(get_db)):
    """Store an API key in the encrypted vault."""
    # Check if name already exists
    existing = db.query(VaultEntry).filter(VaultEntry.name == req.name).first()
    if existing:
        raise HTTPException(409, f"Credential '{req.name}' already exists. Delete it first.")

    encrypted_key, nonce = encrypt(req.api_key)

    import json
    entry = VaultEntry(
        name=req.name,
        service=req.service,
        encrypted_key=encrypted_key,
        nonce=nonce,
        allowed_scopes=json.dumps(req.allowed_scopes),
    )
    db.add(entry)

    # Audit log
    db.add(AuditLog(
        event_type="vault_store",
        details_json=json.dumps({"name": req.name, "service": req.service}),
    ))
    db.commit()

    return {"status": "stored", "name": req.name, "service": req.service}


@router.get("/list", response_model=list[CredentialInfo])
async def list_credentials(db: Session = Depends(get_db)):
    """List stored credentials (names and services only, no raw keys)."""
    import json
    entries = db.query(VaultEntry).order_by(VaultEntry.created_at.desc()).all()
    return [
        CredentialInfo(
            name=e.name,
            service=e.service,
            allowed_scopes=json.loads(e.allowed_scopes) if e.allowed_scopes else [],
            created_at=e.created_at.isoformat(),
            last_used=e.last_used.isoformat() if e.last_used else None,
        )
        for e in entries
    ]


@router.delete("/{name}")
async def delete_credential(name: str, db: Session = Depends(get_db)):
    """Delete a stored credential."""
    entry = db.query(VaultEntry).filter(VaultEntry.name == name).first()
    if not entry:
        raise HTTPException(404, f"Credential '{name}' not found")

    db.delete(entry)

    import json
    db.add(AuditLog(
        event_type="vault_delete",
        details_json=json.dumps({"name": name}),
    ))
    db.commit()

    return {"status": "deleted", "name": name}


@router.post("/proxy")
async def proxy_api_call(req: ProxyRequest, db: Session = Depends(get_db)):
    """Proxy an API request, injecting credentials from the vault."""
    # Look up credential
    entry = db.query(VaultEntry).filter(VaultEntry.name == req.credential_name).first()
    if not entry:
        raise HTTPException(404, f"Credential '{req.credential_name}' not found in vault")

    import json
    allowed_domains = json.loads(entry.allowed_scopes) if entry.allowed_scopes else []

    # Execute proxied request
    result = await proxy_request(
        target_url=req.target_url,
        method=req.method,
        headers=req.headers,
        body=req.body,
        credential_key=entry.encrypted_key,
        credential_nonce=entry.nonce,
        service=entry.service,
        allowed_domains=allowed_domains,
    )

    # Update last_used
    entry.last_used = datetime.utcnow()

    # Audit log
    db.add(AuditLog(
        event_type="vault_proxy",
        details_json=json.dumps({
            "credential": req.credential_name,
            "service": entry.service,
            "target_url": req.target_url,
            "method": req.method,
            "status": result.get("status"),
            "proxied": result.get("proxied"),
        }),
    ))
    db.commit()

    return result


@router.get("/audit-log")
async def get_audit_log(limit: int = 50, db: Session = Depends(get_db)):
    """Get vault audit log."""
    import json
    logs = db.query(AuditLog).filter(
        AuditLog.event_type.like("vault_%")
    ).order_by(AuditLog.created_at.desc()).limit(limit).all()

    return [
        {
            "id": l.id,
            "event_type": l.event_type,
            "details": json.loads(l.details_json) if l.details_json else {},
            "created_at": l.created_at.isoformat(),
        }
        for l in logs
    ]
