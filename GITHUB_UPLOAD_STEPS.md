# 🚀 Upload to GitHub - Step by Step

## Quick Method (Using Scripts)

### Option 1: Automated (Easiest)

1. **Double-click** `DEPLOY_TO_GITHUB.bat`
   - This will initialize Git and create the first commit
   
2. **Go to GitHub** and create a new repository:
   - Visit: https://github.com/new
   - Repository name: `little-lemon-api`
   - Make it **Public** or **Private** (your choice)
   - **DON'T** check "Initialize with README"
   - Click **Create repository**

3. **Double-click** `PUSH_TO_GITHUB.bat`
   - Enter your GitHub username
   - Enter your repository name (e.g., `little-lemon-api`)
   - Wait for upload to complete

4. **Done!** Visit your repository on GitHub

---

## Manual Method (If scripts don't work)

### Step 1: Open PowerShell/CMD
```bash
cd d:\Meta-Backend-Lemon-Project
```

### Step 2: Initialize Git
```bash
git init
git add .
git commit -m "Initial commit: Little Lemon API"
```

### Step 3: Create GitHub Repository

1. Go to: https://github.com/new
2. Fill in:
   - **Repository name**: `little-lemon-api`
   - **Description**: `Django REST API for Little Lemon Restaurant - Meta Capstone Project`
   - **Visibility**: Public or Private
   - **DON'T** check any initialization options
3. Click **Create repository**

### Step 4: Connect and Push

Replace `YOUR_USERNAME` with your actual GitHub username:

```bash
git remote add origin https://github.com/YOUR_USERNAME/little-lemon-api.git
git branch -M main
git push -u origin main
```

### Step 5: Authenticate

You'll be prompted to login. Options:

**A) GitHub Desktop (Easiest)**
- Install GitHub Desktop
- It will handle authentication automatically

**B) Personal Access Token**
1. Go to: https://github.com/settings/tokens
2. Generate new token (classic)
3. Select scopes: `repo`
4. Use token as password when pushing

**C) GitHub CLI**
```bash
# Install GitHub CLI first
gh auth login
git push -u origin main
```

---

## ✅ Verify Upload

After pushing, visit:
```
https://github.com/YOUR_USERNAME/little-lemon-api
```

You should see:
- ✅ All your files
- ✅ README.md displayed
- ✅ Green commits
- ✅ Project structure

---

## 🎨 Make it Look Professional

### Add Topics (Tags)
On your GitHub repo page:
1. Click ⚙️ next to "About"
2. Add topics:
   - `django`
   - `django-rest-framework`
   - `api`
   - `python`
   - `restaurant`
   - `meta-capstone`

### Edit About Section
Add description:
```
Complete RESTful API for Little Lemon Restaurant featuring authentication, 
role-based access control, menu management, cart, and order system. 
Built with Django REST Framework for Meta Back-End Developer Capstone Project.
```

### Add Website (Optional)
If you deploy, add the URL in the About section.

---

## 🔧 Troubleshooting

### "Git is not recognized"
**Solution**: Install Git
- Download: https://git-scm.com/download/win
- Install with default options
- Restart PowerShell/CMD

### Authentication Failed
**Solution**: Use Personal Access Token
1. GitHub Settings → Developer settings → Personal access tokens
2. Generate new token
3. Use as password when pushing

### Remote 'origin' already exists
**Solution**: Update remote URL
```bash
git remote set-url origin https://github.com/YOUR_USERNAME/REPO_NAME.git
git push -u origin main
```

### Push rejected
**Solution**: Force push (only if it's a new repo)
```bash
git push -u origin main --force
```

---

## 📱 Quick Commands Reference

```bash
# Check status
git status

# View commit history
git log --oneline

# View remote URL
git remote -v

# Change remote URL
git remote set-url origin NEW_URL

# Add more changes
git add .
git commit -m "Description"
git push
```

---

## 🎯 After Upload

### Share Your Work
Your repository URL:
```
https://github.com/YOUR_USERNAME/little-lemon-api
```

### Add to Resume/Portfolio
- ✅ Working Django REST API
- ✅ Authentication & Authorization
- ✅ Role-based access control
- ✅ Complete documentation
- ✅ Professional code structure

---

## 📊 Expected Repository Structure on GitHub

```
little-lemon-api/
├── 📄 README.md                    ← Displays automatically
├── 📄 QUICKSTART.md
├── 📄 IMPLEMENTATION_SUMMARY.md
├── 📄 TESTING_GUIDE.md
├── 📄 GIT_SETUP.md
├── 📄 PROJECT_SUMMARY.md
├── 📄 requirements.txt
├── 📄 manage.py
├── 📄 setup_groups.py
├── 📄 load_sample_data.py
├── 📄 .gitignore
├── 📂 LittleLemon/
│   ├── settings.py
│   ├── urls.py
│   └── ...
└── 📂 LittleLemonAPI/
    ├── models.py
    ├── views.py
    ├── serializers.py
    └── ...
```

---

## ✨ Success!

Once uploaded, your GitHub repository will show:
- ✅ Professional README with API documentation
- ✅ Complete Django REST Framework project
- ✅ All specification requirements implemented
- ✅ Ready for showcase/submission

---

**Need Help?**
- GitHub Docs: https://docs.github.com/en/get-started
- Git Cheat Sheet: https://education.github.com/git-cheat-sheet-education.pdf

---

**Good luck with your submission! 🍋**
