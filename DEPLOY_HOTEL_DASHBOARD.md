# Publish the Hotel Booking dashboard on Render (free tier)

This setup publishes the existing Python dashboard as a public HTTPS website. It does **not** make your Windows PC a public server. The published data comes from the project's public, historical Hotel Booking Demand dataset.

## What the deployment does

- Builds the Python package and creates the SQLite fact database from the cited public dataset.
- Runs the existing dashboard server behind Render's HTTPS endpoint.
- Keeps the normal local launch private: localhost remains the default. Public binding requires both `--host 0.0.0.0` and the explicit `--public` flag.
- Rebuilds the database at service startup only if it is missing or incomplete. This is a fallback for free hosting's ephemeral filesystem.
- Does not commit the 57 MB SQLite database, raw dataset, or generated outputs to Git.

## Before publishing

1. Ensure the dashboard directory is already present in the repository:
   `projects/01-hotel-booking-intelligence/dashboard/`
   It must contain `server.py` and `index.html`.
2. Copy the files in this deployment pack into the repository root, replacing the existing dashboard `server.py` with the supplied version.
3. From PowerShell at the repository root, check the changed files:

   ```powershell
   git status --short
   ```

4. Commit and push the source/configuration files (not the generated database):

   ```powershell
   git add .python-version render.yaml render_start.py DEPLOY_HOTEL_DASHBOARD.md projects/01-hotel-booking-intelligence/dashboard/server.py
   git commit -m "Prepare hotel dashboard for public deployment"
   git push
   ```

## Deploy on Render

1. Sign in at https://render.com/ using GitHub.
2. Choose **New → Blueprint**.
3. Connect the repository `mesureshanalyst/data-analytics-portfolio` and select branch `main`.
4. Render should detect the root `render.yaml`. Review the service and choose the **Free** plan if asked.
5. Start the deployment. The build installs the project and runs the data pipeline; the SQLite database is generated from the public source during deployment.
6. Wait for the service health check `/health` to pass. Render will provide an HTTPS URL ending in `.onrender.com`.
7. Open that URL in a private/incognito browser window to verify it is publicly viewable, then share that URL in your portfolio README and CV.

## Important free-tier limitations

Render's free web services sleep after 15 minutes without traffic and usually take about a minute to wake up. Files written to a free service's local filesystem are ephemeral. This setup therefore includes a startup fallback that regenerates the SQLite database if it is missing. The first cold start after a filesystem reset can take longer while the public data is downloaded and processed.

This is a portfolio demonstration, not production hotel software. The data is historical, anonymised and publicly available. Do not replace it with private customer or employer data. The dashboard is public to anyone who has its URL (and may be discoverable depending on platform settings).

## Local use remains private

Your usual command still binds only to localhost:

```powershell
.\.venv\Scripts\python.exe .\projects\01-hotel-booking-intelligence\dashboard\server.py
```

Do not add `--public` when running locally. Do not open Windows Firewall ports or enable router port forwarding for this deployment.
