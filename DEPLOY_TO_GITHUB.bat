@echo off
echo ========================================
echo Little Lemon API - GitHub Deployment
echo ========================================
echo.

echo Step 1: Initializing Git Repository...
git init
if %errorlevel% neq 0 (
    echo ERROR: Git is not installed or not in PATH
    echo Please install Git from: https://git-scm.com/download/win
    pause
    exit /b 1
)
echo [OK] Git initialized
echo.

echo Step 2: Adding all files...
git add .
echo [OK] Files staged
echo.

echo Step 3: Creating initial commit...
git commit -m "Initial commit: Little Lemon Restaurant API - Complete implementation with authentication, menu management, cart, and order system"
echo [OK] Commit created
echo.

echo ========================================
echo NEXT STEPS (Manual):
echo ========================================
echo.
echo 1. Go to GitHub: https://github.com/new
echo.
echo 2. Create a new repository:
echo    - Name: little-lemon-api (or your choice)
echo    - Description: Django REST API for Little Lemon Restaurant
echo    - Public or Private: Your choice
echo    - DO NOT initialize with README
echo.
echo 3. After creating, run these commands:
echo.
echo    git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git
echo    git branch -M main
echo    git push -u origin main
echo.
echo 4. Replace YOUR_USERNAME and REPO_NAME with your actual values
echo.
echo ========================================
echo Git repository is ready!
echo ========================================
pause
