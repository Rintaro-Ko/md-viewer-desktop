"""SECURITY CANARY FIXTURE (semgrep) — do not "fix" this file, do not delete it.

Intentionally hardcodes a JWT secret so semgrep's liveness can be verified
on every production scan. Triggers rule
``python.jwt.security.jwt-hardcode.jwt-python-hardcoded-secret`` at ERROR
severity under ``--config p/ci`` (confirmed empirically). See ../README.md.
"""
import jwt


def sign_canary_token(payload):
    return jwt.encode(payload, "CANARY_HARDCODED_SECRET_DO_NOT_USE", algorithm="HS256")
