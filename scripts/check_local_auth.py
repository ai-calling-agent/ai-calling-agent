"""Exercise only this project's disposable local Supabase authentication stack.

Run from the repository root after starting the documented local stack and
applying Alembic migrations. No credentials or email contents are printed.
"""
from __future__ import annotations

import html
import json
import os
import re
import secrets
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT = "ai-calling-agent-local-auth"
NETWORK = "ai-calling-agent-local-auth-private"
DB = "supabase_db_" + PROJECT
API = "http://127.0.0.1:55421"
MAIL = "http://127.0.0.1:55424"
NPX = "npx.cmd" if os.name == "nt" else "npx"


def command(*args: str, input_text: str | None = None) -> str:
    result = subprocess.run(args, cwd=ROOT, input=input_text, text=True,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    if result.returncode:
        raise RuntimeError(f"Command failed: {args[0]} (exit {result.returncode}); output withheld")
    return result.stdout


def request(method: str, url: str, key: str | None = None,
            token: str | None = None, body: dict | None = None) -> tuple[int, dict]:
    headers = {"Content-Type": "application/json"}
    if key:
        headers["apikey"] = key
    if token:
        headers["Authorization"] = "Bearer " + token
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            content = response.read()
            return response.status, json.loads(content) if content else {}
    except urllib.error.HTTPError as error:
        return error.code, {}


def expect(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def main() -> None:
    config = json.loads((ROOT / "supabase/config.jsonc").read_text(encoding="utf-8-sig"))
    expect(config.get("project_id") == PROJECT, "Unexpected project ID")
    env_output = command(NPX, "--yes", "supabase@3.8.0", "status", "-o", "env")
    values = {}
    for line in env_output.splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            values[key] = value.strip().strip('"')
    expect(values.get("API_URL") == API and values.get("MAILPIT_URL") == MAIL,
           "Refusing nonlocal or unexpected service URLs")
    anon, admin = values.get("ANON_KEY"), values.get("SERVICE_ROLE_KEY")
    expect(bool(anon and admin), "Missing local API keys")
    audit_sql = """
SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'public' AND c.relkind IN ('r', 'p') AND (
  NOT c.relrowsecurity OR
  has_table_privilege('anon', c.oid, 'SELECT,INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER') OR
  has_table_privilege('authenticated', c.oid, 'SELECT,INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER') OR
  has_table_privilege('service_role', c.oid, 'SELECT,INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER'));
"""
    audit = command("docker", "exec", "-i", DB, "psql", "-U", "postgres", "-d", "postgres",
                    "-At", "-v", "ON_ERROR_STOP=1", input_text=audit_sql)
    expect(audit.strip() == "0", "Run the local lockdown script before checking authentication")
    print("Local application table grants and row-level security: PASS")
    email = f"fixture-{uuid.uuid4().hex}@example.com"
    password, replacement = secrets.token_urlsafe(24), secrets.token_urlsafe(24)
    user_id = None
    try:
        status, _ = request("POST", API + "/auth/v1/signup", key=anon,
                            body={"email": email, "password": password})
        expect(status in (400, 403, 422), "Public signup was not rejected")
        status, user = request("POST", API + "/auth/v1/admin/users", key=admin, token=admin,
                               body={"email": email, "password": password, "email_confirm": True})
        expect(status in (200, 201) and bool(user.get("id")), f"Fixture creation failed ({status})")
        user_id = str(uuid.UUID(user["id"]))
        sql = ("WITH fixture_team AS (INSERT INTO public.teams (name) VALUES "
               "('issue-69-' || :'auth_id') RETURNING id) "
               "INSERT INTO public.users (auth_reference, email, role, team_id) "
               "SELECT :'auth_id', :'email', 'admin', id FROM fixture_team;\n")
        command("docker", "exec", "-i", DB, "psql", "-U", "postgres", "-d", "postgres",
                "-v", "ON_ERROR_STOP=1", "-v", "auth_id=" + user_id, "-v", "email=" + email,
                input_text=sql)
        print("Public signup rejected; synthetic Admin fixture created: PASS")
        status, _ = request("POST", API + "/auth/v1/token?grant_type=password", key=anon,
                            body={"email": email, "password": password})
        expect(status == 200, f"Login failed ({status})")
        print("Local sign-in: PASS")
        status, _ = request("POST", API + "/auth/v1/recover", key=anon, body={"email": email})
        expect(status == 200, f"Recovery request failed ({status})")
        found = []
        for _ in range(30):
            _, messages = request("GET", MAIL + "/api/v1/messages")
            found = [m for m in messages.get("messages", [])
                     if any(t.get("Address") == email for t in m.get("To", []))]
            if found:
                break
            time.sleep(0.5)
        expect(bool(found), "Recovery email was not captured locally")
        _, message = request("GET", MAIL + "/api/v1/message/" + found[0]["ID"])
        links = [html.unescape(link) for link in re.findall(r'href=["\']([^"\']+)', message.get("HTML", ""))
                 if "/verify?" in link]
        expect(len(links) == 1 and links[0].startswith(API + "/auth/v1/verify?"),
               "Unexpected recovery link")

        class NoRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, req, fp, code, msg, headers, newurl):
                return None

        try:
            urllib.request.build_opener(NoRedirect).open(links[0], timeout=15)
            raise RuntimeError("Recovery link did not redirect")
        except urllib.error.HTTPError as error:
            expect(error.code in (302, 303), "Recovery link was not accepted")
            fragment = urllib.parse.parse_qs(urllib.parse.urlparse(error.headers["Location"]).fragment)
        recovery_token = fragment.get("access_token", [None])[0]
        expect(bool(recovery_token), "No recovery session returned")
        status, _ = request("PUT", API + "/auth/v1/user", key=anon, token=recovery_token,
                            body={"password": replacement})
        expect(status == 200, f"Password update failed ({status})")
        try:
            urllib.request.build_opener(NoRedirect).open(links[0], timeout=15)
            raise RuntimeError("Recovery link replay was accepted")
        except urllib.error.HTTPError as error:
            expect(error.code in (302, 303, 400, 401, 403, 422), "Unexpected recovery replay response")
            if error.code in (302, 303):
                replay = urllib.parse.parse_qs(urllib.parse.urlparse(error.headers["Location"]).fragment)
                expect(bool(replay.get("error")) and not replay.get("access_token"),
                       "Recovery link replay returned a session")
        delete_mail = urllib.request.Request(
            MAIL + "/api/v1/messages", data=json.dumps({"IDs": [found[0]["ID"]]}).encode(),
            headers={"Content-Type": "application/json"}, method="DELETE")
        with urllib.request.urlopen(delete_mail, timeout=15) as response:
            expect(response.status == 200, "Fixture email cleanup failed")
        status, _ = request("POST", API + "/auth/v1/token?grant_type=password", key=anon,
                            body={"email": email, "password": password})
        expect(status in (400, 401), "Old password was not rejected")
        status, session = request("POST", API + "/auth/v1/token?grant_type=password", key=anon,
                                  body={"email": email, "password": replacement})
        expect(status == 200, "New password login failed")
        print("Local reset email, password update, old-password and replay rejection: PASS")
        status, _ = request("POST", API + "/auth/v1/logout", key=anon,
                            token=session["access_token"], body={})
        expect(status in (200, 204), "Logout failed")
        status, _ = request("POST", API + "/auth/v1/token?grant_type=refresh_token", key=anon,
                            body={"refresh_token": session["refresh_token"]})
        expect(status in (400, 401), "Logged-out refresh token was accepted")
        print("Logout refresh-token revocation: PASS")
        command(NPX, "--yes", "supabase@3.8.0", "stop", "--project-id", PROJECT)
        command(NPX, "--yes", "supabase@3.8.0", "start", "--network-id", NETWORK)
        status, _ = request("POST", API + "/auth/v1/token?grant_type=password", key=anon,
                            body={"email": email, "password": replacement})
        expect(status == 200, "Login failed after Supabase restart")
        sql = "SELECT count(*) FROM public.users WHERE auth_reference = :'auth_id' AND role = 'admin';\n"
        result = command("docker", "exec", "-i", DB, "psql", "-U", "postgres", "-d", "postgres",
                         "-At", "-v", "ON_ERROR_STOP=1", "-v", "auth_id=" + user_id, input_text=sql)
        expect(result.strip() == "1", "Application Admin fixture missing after restart")
        print("Auth account and application Admin fixture survive Supabase restart: PASS")
    finally:
        if user_id:
            sql = ("DELETE FROM public.users WHERE auth_reference = :'auth_id';\n"
                   "DELETE FROM public.teams WHERE name = 'issue-69-' || :'auth_id';\n")
            command("docker", "exec", "-i", DB, "psql", "-U", "postgres", "-d", "postgres",
                    "-v", "ON_ERROR_STOP=1", "-v", "auth_id=" + user_id, input_text=sql)
            status, _ = request("DELETE", API + "/auth/v1/admin/users/" + user_id, key=admin, token=admin)
            expect(status in (200, 204), "Fixture Auth account cleanup failed")
            print("Synthetic account and application fixture removed: PASS")


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as exc:
        print(f"Local authentication check failed: {exc}", file=sys.stderr)
        sys.exit(1)
    except Exception as exc:
        # Keep tokens, email contents and connection strings out of logs.
        print(f"Local authentication check failed: {type(exc).__name__}", file=sys.stderr)
        sys.exit(1)
