# Smart Facility Feedback and Alert System
COSC 3506 — Group 7 | Algoma University

A small Flask website for reporting building problems and tracking repairs. Visitors can submit a report without an account; staff can see reports and move them from New to In Progress to Resolved.

## Run on Windows (PowerShell)
Install Python 3.10 or newer from python.org first. Open the extracted project folder in VS Code or a terminal.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

On macOS/Linux, use `python3 -m venv .venv`, then `.venv/bin/python -m pip install -r requirements.txt` and `.venv/bin/python app.py`.

Open http://127.0.0.1:5000 in your browser. Staff username: `staff`; demo password: `demo1234`. The SQLite database (`facility.db`) is created automatically. Stop the server with Ctrl+C.

## Demo
1. Open the dashboard in a normal browser window and sign in.
2. Open the home page in a private window. Submit a classroom/furniture report with a room number.
3. Copy the generated report ID. Watch the staff dashboard for the alert (polls every 5 seconds).
4. Click In Progress, then Resolved. In the private window, use Track report to look up the same ID.

## Testing
On Windows: `.\.venv\Scripts\python.exe -m pytest -q` (on macOS/Linux: `.venv/bin/python -m pytest -q`). The test suite uses temporary databases. GitHub Actions runs tests on pushes and pull requests. The latest local result is 14 tests passed; browser timings and usability observations in testing-log.md remain pending.

## Deploy on Render
The `render.yaml` Blueprint configures a free demo web service. In the Render Dashboard, create a Blueprint from this GitHub repository and deploy the `main` branch. Enter a strong, unique `FACILITY_PASSWORD` when prompted; Render generates `FACILITY_SECRET`. Render will provide the public `onrender.com` URL after deployment.

The free demo stores its SQLite database at `/tmp/facility.db`, which is temporary. Reports can be lost when the service restarts or redeploys. Use persistent storage or a managed database before relying on this for real reports.

## Files
- `app.py`: routes, session login, CSRF and HTML views
- `storage.py`: ReportStore and SQLite operations
- `templates/`: pages for reporting, tracking, login and dashboard
- `static/`: responsive CSS and JavaScript polling
- `tests/`: database tests and Flask integration tests
- `diagrams/`: architecture and UML diagrams

## Scope and limitations
Local classroom prototype, not a production system. Custom CSS replaces Bootstrap so the UI does not require an external CDN. The staff account is shared; configure `FACILITY_PASSWORD` and `FACILITY_SECRET` before any broader deployment, and use HTTPS, individual accounts, rate limiting and privacy controls. Reports are accessible to anyone who knows their unguessable ID; do not include personal information. Alerts are dashboard-only, not email or SMS. A report can only progress one status at a time.

## GitHub
The source is published in the [public GitHub repository](https://github.com/Isha04-hacked/-facility-feedback-tracker-). The local database and virtual environment are excluded.
