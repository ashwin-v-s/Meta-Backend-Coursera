@echo off
echo ========================================
echo Push to GitHub
echo ========================================
echo.
echo Please enter your GitHub username:
set /p username=Username: 
echo.
echo Please enter your repository name:
set /p reponame=Repository: 
echo.

echo Connecting to GitHub repository...
git remote add origin https://github.com/%username%/%reponame%.git
if %errorlevel% neq 0 (
    echo NOTE: Remote 'origin' might already exist
    git remote set-url origin https://github.com/%username%/%reponame%.git
)
echo.

echo Setting main branch...
git branch -M main
echo.

echo Pushing to GitHub...
git push -u origin main
echo.

if %errorlevel% equ 0 (
    echo ========================================
    echo SUCCESS! Repository uploaded to GitHub
    echo ========================================
    echo.
    echo View your repository at:
    echo https://github.com/%username%/%reponame%
    echo.
) else (
    echo ========================================
    echo ERROR: Push failed
    echo ========================================
    echo.
    echo Possible reasons:
    echo - Invalid username or repository name
    echo - Repository doesn't exist on GitHub
    echo - Authentication failed
    echo.
    echo Please check and try again.
)

pause
