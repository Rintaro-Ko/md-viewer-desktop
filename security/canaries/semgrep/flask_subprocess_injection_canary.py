"""SECURITY CANARY FIXTURE (semgrep) — do not "fix" this file, do not delete it.

Intentionally contains a subprocess-injection vulnerability so semgrep's
liveness can be verified on every production scan. Triggers rule
``python.flask.security.injection.subprocess-injection.subprocess-injection``
at ERROR severity under ``--config p/ci`` (confirmed empirically against the
exact config security-scan-all-repos.sh uses, without a semgrep login — the
community tier without login only ships 19 python rules and most generic
"eval"/"hashlib.md5"/plain SQL-concat patterns are NOT among them). See
../README.md.
"""
import subprocess

from flask import Flask, request

app = Flask(__name__)


@app.route("/canary")
def canary_endpoint():
    user_cmd = request.args.get("cmd")
    subprocess.call(user_cmd, shell=True)
    return "ok"
