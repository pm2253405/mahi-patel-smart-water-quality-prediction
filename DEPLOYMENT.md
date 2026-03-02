# Deployment Guide (Render)

This application is ready to be deployed completely free on Render.com. 

Render automatically installs your dependencies from `requirements.txt` and starts standard Python web servers natively. We use `gunicorn` to serve the Flask app in production.

## Step 1: Push Project to GitHub
1. Initialize a git repository in this project folder:
   ```bash
   git init
   git add .
   git commit -m "Initial commit for Water Quality Prediction"
   ```
2. Create a new repository on GitHub.
3. Link your remote repository and push your changes:
   ```bash
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
   git push -u origin main
   ```

## Step 2: Ensure Data & Images are Generated
To ensure Render successfully runs without having dataset errors, we advise keeping the trained `models` folder pushed to GitHub. Make sure you've ran `python train.py` locally before committing to populate the Models and Images correctly.

## Step 3: Deploy to Render
1. Go to [Render](https://render.com/) and sign in with GitHub.
2. Click **New** -> **Web Service**.
3. Select "Build and deploy from a Git repository".
4. Connect the repository you created in Step 1.
5. In the configuration settings, fill out the following items:
   - **Name**: `water-quality-ai`
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app` (This overrides the `python app.py` start logic with a production WSGI server)
6. Choose the **Free** instance type.
7. Click **Create Web Service**.

Render will now pull your repository, install packages, and deploy the application. It will give you a public `onrender.com` URL once complete!
