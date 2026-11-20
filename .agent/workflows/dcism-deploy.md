---
description: Reusable production deployment workflow for DCISM and VPS servers using PM2 and a dual-branch bundle strategy
---

# /dcism-deploy — DCISM Server Deployment Workflow

---

## description: Reusable production deployment workflow for DCISM and VPS servers using PM2 and a dual-branch bundle strategy

> **Role**: DevOps Engineer
> **Goal**: Safe, repeatable, low-friction deployment for full-stack applications (SPA + Backend) on DCISM or custom VPS environments using a dual-branch (`main` / `prod`) packaging strategy and PM2 process management.

---

## Architecture Overview

This workflow is optimized for resource-constrained or port-restricted university/VPS environments (such as DCISM):

```
Local Development (Workstation)               Remote Server (DCISM VPS)
┌──────────────────────────────────────┐       ┌──────────────────────────────────────┐
│  main branch: Source code only       │       │  prod branch: Source + dist bundle   │
│                                      │       │                                      │
│  1. git commit -m "..." (main)       │       │  1. git pull origin prod             │
│  2. git checkout prod && merge main  │       │  2. pip install -r requirements-prod │
│  3. npm run build (creates /dist)    │──────>│  3. pm2 startOrRestart ecosystem     │
│  4. git add -f frontend/dist         │ (push)│  4. Backend serves /dist on single   │
│  5. git push origin prod             │       │     assigned port (e.g. 20327)       │
└──────────────────────────────────────┘       └──────────────────────────────────────┘
```

### Why This Architecture Works Everywhere:
1. **Zero Build Burden on Server**: Compiling TypeScript/Angular/React/Vite locally means the remote server doesn't need Node.js, `npm install`, or heavy RAM to build assets.
2. **Unified Single-Port Serving**: The backend (Flask, FastAPI, or Express) serves both `/api/*` endpoints and the static SPA bundle (`frontend/dist/index.html`) from one assigned port, eliminating complex reverse-proxy / CORS setup.
3. **Dual-Branch Isolation**:
   - `main`: Development branch. `dist/` is gitignored so repo history stays clean.
   - `prod`: Deployment branch. Tracks `dist/` bundle via `git add -f` for immediate execution by the server.

---

## When to Use

- Deploying updates from local dev to DCISM (`*.dcism.org`) or any Linux VPS.
- Scaffolding or applying this deployment pattern to another project.
- Rolling back a failed production deployment.

---

## The Workflow Steps

### Phase 1: Local Pre-flight & Commit to `main`

1. **Verify working tree status**:
   ```bash
   git status
   ```
2. **Stage and commit all completed features/fixes to `main`**:
   ```bash
   git add <modified-files>
   git commit -m "feat: <description of changes>"
   git push origin main
   ```

---

### Phase 2: Local Build & Package to `prod`

1. **Switch to `prod` branch and synchronize with `main`**:
   ```bash
   git checkout prod
   git merge main
   ```
2. **Compile the production frontend bundle**:
   ```bash
   cd frontend
   npm run build
   cd ..
   ```
   *(Verify that `frontend/dist/index.html` exists)*
3. **Force-add the compiled bundle and commit**:
   ```bash
   git add -f frontend/dist/
   git commit -m "build(prod): update compiled frontend bundle"
   ```
4. **Push `prod` to remote repository**:
   ```bash
   git push origin prod
   ```
5. **Switch back to `main` for continued development**:
   ```bash
   git checkout main
   ```

---

### Phase 3: Remote Server Deployment (DCISM via SSH)

1. **SSH into the server**:
   ```bash
   ssh <user>@<server-ip-or-hostname>
   ```
2. **Navigate to the application root**:
   ```bash
   cd /path/to/project
   ```
3. **Pull latest deployment bundle**:
   ```bash
   git checkout prod
   git pull origin prod
   ```
4. **Execute the automated deployment script**:
   ```bash
   chmod +x deploy-prod.sh
   ./deploy-prod.sh
   ```

---

### Phase 4: Behind the Scenes in `deploy-prod.sh`

Any project adopting this pattern should maintain a `deploy-prod.sh` that automates:
1. **Frontend presence check**:
   ```bash
   if [ ! -f "frontend/dist/index.html" ]; then
       echo "❌ Missing frontend/dist/index.html. Push from prod branch!"
       exit 1
   fi
   ```
2. **Python virtual environment & lightweight dependencies**:
   ```bash
   if [ ! -d "backend/.venv" ]; then
       python3 -m venv backend/.venv
   fi
   backend/.venv/bin/pip install --upgrade pip
   backend/.venv/bin/pip install -r backend/requirements-prod.txt
   ```
3. **Production `.env` verification**:
   - Ensures secure `SECRET_KEY`, assigned `PORT`, and production flags.
4. **PM2 process reload**:
   ```bash
   pm2 startOrRestart ecosystem.config.cjs --update-env
   pm2 save
   ```

---

### Phase 5: Verification & Smoke Test

Run these verification commands on the server:

```bash
# 1. Check PM2 status
pm2 status

# 2. Query internal health check endpoint
curl -s http://127.0.0.1:<PORT>/api/health

# 3. View live server logs
pm2 logs <app-name> --lines 30 --nostream
```

**Expected checks**:
- HTTP 200 response from `/api/health`.
- Status `online` in PM2 with memory usage under configured limit (e.g., `< 512M`).
- Browser visit: Open `https://<your-subdomain>.dcism.org` in a browser.

---

### Phase 6: Emergency Rollback Procedure

If the new deployment throws errors or fails health checks:

```bash
# 1. Roll back to previous commit on prod
git reset --hard HEAD~1

# 2. Restart PM2 with restored files
pm2 restart <app-name> --update-env

# 3. Confirm health restores
curl -s http://127.0.0.1:<PORT>/api/health
```

---

## Template Files for New Projects

To replicate this setup in another project, copy and adapt these 3 files:

### 1. `ecosystem.config.cjs`
```javascript
const path = require('path');

module.exports = {
  apps: [
    {
      name: '<app-name>',
      cwd: path.join(__dirname, 'backend'),
      script: path.join(__dirname, 'backend', '.venv', 'bin', 'python'),
      interpreter: 'none',
      args: '-m gunicorn --bind 0.0.0.0:<PORT> --workers 2 --threads 2 --timeout 120 run:app',
      autorestart: true,
      max_memory_restart: '512M',
      env: {
        FLASK_ENV: 'production',
        PORT: '<PORT>',
        PYTHONUNBUFFERED: '1',
      },
    },
  ],
};
```

### 2. Backend SPA Static Route (`backend/app/__init__.py` or equivalent)
```python
@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve_frontend(path):
    if path.startswith('api'):
        return {'error': 'API endpoint not found'}, 404
    target = os.path.join(static_folder, path)
    if path != '' and os.path.exists(target) and not os.path.isdir(target):
        return send_from_directory(static_folder, path)
    return send_from_directory(static_folder, 'index.html')
```

### 3. `deploy-prod.sh`
```bash
#!/bin/bash
set -e
cd "$(dirname "$0")"

[ ! -f "frontend/dist/index.html" ] && echo "Missing dist!" && exit 1
[ ! -d "backend/.venv" ] && python3 -m venv backend/.venv

backend/.venv/bin/pip install -r backend/requirements-prod.txt
pm2 startOrRestart ecosystem.config.cjs --update-env
pm2 save

echo "Live at port <PORT>! Health: curl -s http://127.0.0.1:<PORT>/api/health"
```
