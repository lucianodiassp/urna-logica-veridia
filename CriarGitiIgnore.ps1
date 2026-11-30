@"
# Python
__pycache__/
*.py[cod]
.venv/
venv/
.pytest_cache/

# Node / Web
node_modules/
dist/
.vite/

# Sistema / IDE
.DS_Store
Thumbs.db
.vscode/
.env
"@ | Out-File -FilePath ".gitignore" -Encoding utf8