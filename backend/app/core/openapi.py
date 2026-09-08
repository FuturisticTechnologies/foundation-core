"""OpenAPI document metadata.

Kept out of main.py so a service's public identity - its title, what each tag
means, the auth note a caller reads before their first request - is edited in
one obvious place instead of inside the FastAPI construction call.

Every milestone repo builds the same product at a different point in its life,
so the title names the milestone. Left generic, five deployments all called
"PayrollFuturistic API" are indistinguishable in a browser tab.
"""
from __future__ import annotations

from typing import Any

#: Milestone 1 - Project Initiation, Requirement Finalisation, Architecture Design
SERVICE_TITLE = "PayrollFuturistic API - Foundation Core"

SERVICE_SUMMARY = "Milestone 1: Project Initiation, Requirement Finalisation, Architecture Design."

SERVICE_DESCRIPTION = """\
UK-compliant payroll SaaS platform: HMRC (PAYE, NI, RTI), statutory payments,
pension auto-enrolment and UK GDPR.

**Scope.** This is the milestone 1 foundation: configuration, logging,
database wiring, health and meta probes, password login and the employee
record. `POST /api/v1/auth/login` issues a token, but no endpoint here
requires one yet - authorisation arrives with the RBAC work in milestone 2,
so this page shows no Authorize button. Do not read that as a gap in the
deployed platform; read it as the state of this build.

**Correlation.** Every response carries `X-Request-ID`, echoed from the
request when you supply one. Quote it in any bug report.
"""

CONTACT: dict[str, Any] = {
    "name": "Futuristic Technologies",
    "url": "https://github.com/FuturisticTechnologies",
}

LICENSE: dict[str, Any] = {
    "name": "Proprietary - Futuristic Technologies",
}

#: Relative, so "Try it out" targets whichever host served the page. An absolute
#: URL would send requests from the Azure deployment back to localhost.
SERVERS: list[dict[str, Any]] = [
    {"url": "/", "description": "This deployment."},
]

#: Ordered to match app/api/v1/router.py, which is the order the UI renders.
OPENAPI_TAGS: list[dict[str, Any]] = [
    {
        "name": "health",
        "description": (
            "Liveness and readiness probes. Unauthenticated; readiness returns 503 "
            "when Postgres is unreachable."
        ),
    },
    {
        "name": "meta",
        "description": (
            "Build version and the SOW milestone this deployment corresponds to."
        ),
    },
    {
        "name": "auth",
        "description": (
            "CSRF token issue and login. The access token returned here is also "
            "accepted by the .NET services."
        ),
    },
    {"name": "employees", "description": "Employee master records."},
]
