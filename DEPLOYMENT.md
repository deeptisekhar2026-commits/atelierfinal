# Atelier Curriculum — Production Deployment

Target stack:
- **React (frontend)** → Vercel
- **FastAPI (backend)** → Render
- **MongoDB (data)** → MongoDB Atlas (Free M0 cluster)

## 1) MongoDB Atlas
1. Sign up at https://www.mongodb.com/cloud/atlas → create a free **M0** cluster.
2. In *Database Access* create a user (username + password).
3. In *Network Access* add IP `0.0.0.0/0` (allow from anywhere; Render's IPs are dynamic on the free tier).
4. Click **Connect → Drivers → Python**. Copy the SRV connection string, e.g.
   `mongodb+srv://<user>:<password>@cluster0.abcd.mongodb.net/?retryWrites=true&w=majority`

## 2) Backend on Render
1. Push this repo to GitHub.
2. Render dashboard → **New → Blueprint** and point to the repo. Render will read `/app/render.yaml`.
3. In the newly created service → **Environment** tab, set:
   - `MONGO_URL` — the Atlas SRV string from step 1.
   - `DB_NAME` — e.g. `atelier_curriculum`.
   - `CORS_ORIGINS` — your Vercel URL, e.g. `https://atelier-curriculum.vercel.app`.
   - `JWT_SECRET` — a long random string (`python -c "import secrets;print(secrets.token_urlsafe(48))"`).
4. Save. Render auto-builds and runs:
   `uvicorn server:app --host 0.0.0.0 --port $PORT`
5. Once live, note the URL (e.g. `https://atelier-curriculum-api.onrender.com`).

## 3) Frontend on Vercel
1. Vercel dashboard → **New Project** → import the repo.
2. Set **Root Directory** to `frontend`.
3. Framework preset auto-detects **Create React App**.
4. Under **Environment Variables** add:
   - `REACT_APP_BACKEND_URL` = the Render URL from step 2 (no trailing slash).
5. Deploy. Vercel will run `yarn install && yarn build` and serve `build/`.

## 4) Post-deploy
1. Open the Vercel URL. You should see the Atelier login screen.
2. Sign in with the admin password (see `/app/memory/test_credentials.md`), then immediately go to **Admin → Passwords** and rotate all five.
3. On the very first backend startup the seed logic creates the singleton config + all 40 (4 classes × 10 months) curricula. Subsequent restarts are idempotent.

## Notes
- The backend reads all secrets from environment variables (`MONGO_URL`, `DB_NAME`, `CORS_ORIGINS`, `JWT_SECRET`). No hardcoded connection strings.
- CORS is env-driven — set `CORS_ORIGINS` to your Vercel domain (comma-separated list supported).
- Render's free tier sleeps after 15 min of idle; first request may take ~30 s to wake. Upgrade to a paid instance for always-on.
- MongoDB Atlas M0 is limited to 512 MB — plenty for this app's data footprint.
