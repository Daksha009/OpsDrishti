"""
Jenkins API client service.
Wraps python-jenkins library with error handling and demo mode fallback.
"""

import json
from typing import Optional, List, Dict
from datetime import datetime, timedelta
import random
from app.config import get_settings


# Sample demo data for when Jenkins is not available
DEMO_JOBS = [
    {
        "name": "frontend-app",
        "url": "http://jenkins:8080/job/frontend-app/",
        "color": "blue",
    },
    {
        "name": "backend-api",
        "url": "http://jenkins:8080/job/backend-api/",
        "color": "red",
    },
    {
        "name": "auth-service",
        "url": "http://jenkins:8080/job/auth-service/",
        "color": "blue",
    },
    {
        "name": "deploy-staging",
        "url": "http://jenkins:8080/job/deploy-staging/",
        "color": "yellow",
    },
    {
        "name": "deploy-production",
        "url": "http://jenkins:8080/job/deploy-production/",
        "color": "blue",
    },
]

DEMO_BUILD_LOG_FAILURE = """Started by user admin
Running as SYSTEM
Building in workspace /var/jenkins_home/workspace/backend-api
[backend-api] $ /bin/sh -xe /tmp/jenkins1234.sh
+ echo 'Starting build...'
Starting build...
+ pip install -r requirements.txt
Collecting fastapi==0.115.12
  Downloading fastapi-0.115.12.tar.gz (290 kB)
Collecting uvicorn==0.34.2
  Downloading uvicorn-0.34.2.tar.gz (78 kB)
Successfully installed fastapi-0.115.12 uvicorn-0.34.2
+ python -m pytest tests/ -v
============================= test session starts ==============================
platform linux -- Python 3.12.4, pytest-8.4.1
collected 15 items

tests/test_health.py::test_health_check PASSED                           [  6%]
tests/test_auth.py::test_login_valid PASSED                              [ 13%]
tests/test_auth.py::test_login_invalid PASSED                            [ 20%]
tests/test_users.py::test_create_user PASSED                             [ 26%]
tests/test_users.py::test_get_user PASSED                                [ 33%]
tests/test_users.py::test_update_user FAILED                             [ 40%]

FAILURES =====================================================================
_____________________________ test_update_user _______________________________

    def test_update_user():
        response = client.put("/api/users/1", json={"name": "Updated"})
>       assert response.status_code == 200
E       AssertionError: assert 422 == 200
E        +  where 422 = <Response [422]>.status_code

tests/test_users.py:45: AssertionError
_____________________________ test_delete_user _______________________________

    def test_delete_user():
        response = client.delete("/api/users/999")
>       assert response.status_code == 404
E       AssertionError: assert 500 == 404
E        +  where 500 = <Response [500]>.status_code
E       
E       Response body: {"detail": "Internal Server Error"}
E       Traceback: sqlalchemy.exc.IntegrityError: (sqlite3.IntegrityError) 
E       FOREIGN KEY constraint failed

tests/test_users.py:52: AssertionError
=========================== short test summary info ============================
FAILED tests/test_users.py::test_update_user - AssertionError: assert 422 == 200
FAILED tests/test_users.py::test_delete_user - AssertionError: assert 500 == 404
========================= 2 failed, 5 passed in 3.21s =========================
Build step 'Execute shell' marked build as failure
ERROR: Build failed with 2 test failures
Finished: FAILURE"""

DEMO_BUILD_LOG_SUCCESS = """Started by user admin
Running as SYSTEM
Building in workspace /var/jenkins_home/workspace/frontend-app
[frontend-app] $ /bin/sh -xe /tmp/jenkins5678.sh
+ echo 'Installing dependencies...'
Installing dependencies...
+ npm ci
added 1247 packages in 18.3s
+ npm run lint
> frontend-app@1.0.0 lint
> eslint src/ --ext .js,.jsx,.ts,.tsx
No lint errors found.
+ npm run test
> frontend-app@1.0.0 test
> vitest run
 ✓ src/components/Button.test.jsx (3 tests) 12ms
 ✓ src/components/Header.test.jsx (2 tests) 8ms
 ✓ src/features/auth/Login.test.jsx (4 tests) 15ms
 ✓ src/features/dashboard/Stats.test.jsx (3 tests) 10ms

 Test Files  4 passed (4)
      Tests  12 passed (12)
   Start at  14:32:01
   Duration  1.24s
+ npm run build
> frontend-app@1.0.0 build
> vite build
vite v6.0.0 building for production...
✓ 127 modules transformed.
dist/index.html                  0.45 kB │ gzip: 0.30 kB
dist/assets/index-DwR2.css      28.15 kB │ gzip: 5.21 kB
dist/assets/index-Bx4k.js      142.87 kB │ gzip: 45.62 kB
✓ built in 3.12s
+ docker build -t frontend-app:build-42 .
Successfully built abc123def456
Successfully tagged frontend-app:build-42
Build step 'Execute shell' completed successfully
Finished: SUCCESS"""


class JenkinsService:
    """Service for interacting with Jenkins API."""

    def __init__(self):
        self.settings = get_settings()
        self._server = None

    def _get_server(self):
        """Lazily connect to Jenkins server."""
        if self._server is None and not self.settings.DEMO_MODE:
            try:
                import jenkins
                self._server = jenkins.Jenkins(
                    self.settings.JENKINS_URL,
                    username=self.settings.JENKINS_USER,
                    password=self.settings.JENKINS_TOKEN,
                )
                # Test connection
                self._server.get_whoami()
            except Exception as e:
                print(f"⚠️  Jenkins connection failed: {e}. Falling back to demo mode.")
                self._server = None
        return self._server

    @property
    def is_demo_mode(self) -> bool:
        return self.settings.DEMO_MODE or self._get_server() is None

    def get_jobs(self) -> List[Dict]:
        """Get list of Jenkins jobs."""
        if self.is_demo_mode:
            return DEMO_JOBS

        server = self._get_server()
        jobs = server.get_jobs()
        return [
            {
                "name": job["name"],
                "url": job["url"],
                "color": job["color"],
            }
            for job in jobs
        ]

    def get_builds(self, job_name: str, limit: int = 10) -> List[Dict]:
        """Get build history for a job."""
        if self.is_demo_mode:
            return self._generate_demo_builds(job_name, limit)

        server = self._get_server()
        job_info = server.get_job_info(job_name)
        builds = []
        for build in job_info.get("builds", [])[:limit]:
            build_info = server.get_build_info(job_name, build["number"])
            builds.append({
                "number": build_info["number"],
                "status": build_info.get("result", "RUNNING"),
                "duration_ms": build_info.get("duration", 0),
                "timestamp": datetime.fromtimestamp(
                    build_info["timestamp"] / 1000
                ).isoformat(),
                "url": build_info["url"],
            })
        return builds

    def get_console_output(self, job_name: str, build_number: int) -> str:
        """Get console output for a specific build."""
        if self.is_demo_mode:
            # Return failure log for even builds, success for odd
            if build_number % 2 == 0:
                return DEMO_BUILD_LOG_FAILURE
            return DEMO_BUILD_LOG_SUCCESS

        server = self._get_server()
        return server.get_build_console_output(job_name, build_number)

    def trigger_build(self, job_name: str) -> Optional[int]:
        """Trigger a new build for a job."""
        if self.is_demo_mode:
            return random.randint(50, 100)

        server = self._get_server()
        queue_id = server.build_job(job_name)
        return queue_id

    def _generate_demo_builds(self, job_name: str, limit: int) -> List[Dict]:
        """Generate realistic demo build data."""
        builds = []
        now = datetime.now()
        statuses = ["SUCCESS", "SUCCESS", "FAILURE", "SUCCESS", "UNSTABLE",
                     "SUCCESS", "SUCCESS", "FAILURE", "SUCCESS", "SUCCESS"]
        for i in range(limit):
            build_num = 50 - i
            builds.append({
                "number": build_num,
                "status": statuses[i % len(statuses)],
                "duration_ms": random.randint(15000, 180000),
                "timestamp": (now - timedelta(hours=i * 3 + random.randint(0, 5))).isoformat(),
                "url": f"http://jenkins:8080/job/{job_name}/{build_num}/",
            })
        return builds


# Singleton
_jenkins_service = None


def get_jenkins_service() -> JenkinsService:
    global _jenkins_service
    if _jenkins_service is None:
        _jenkins_service = JenkinsService()
    return _jenkins_service
