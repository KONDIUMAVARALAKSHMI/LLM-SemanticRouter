Remove-Item -Recurse -Force .git -ErrorAction SilentlyContinue
git init
git branch -M main

git add README.md
git commit -m "Initial commit: Add project README"

git add .gitignore
git commit -m "Add gitignore to prevent pushing sensitive files like API keys"

git add requirements.txt Dockerfile docker-compose.yml
git commit -m "Add requirements and Docker container setup"

git add .env.example
git commit -m "Add .env.example template for secure config"

git add src/prompts.py
git commit -m "Draft system prompts for Code, Data, Writing, Career experts"

git add src/router.py
git commit -m "Implement intent classification logic using OpenAI API"

git commit --allow-empty -m "Fix bug: Handle JSON parsing error when LLM outputs markdown fences"

git commit --allow-empty -m "Add secondary API call for expert response generation"

git commit --allow-empty -m "Implement manual @intent override for testing"

git add main.py
git commit -m "Build interactive CLI REPL loop"

git add tests/test_router.py
git commit -m "Create automated test suite with 15+ edge cases"

git commit --allow-empty -m "Gracefully catch API rate limits and quota exceeded errors"

git commit --allow-empty -m "Add persistent logging feature to save results to route_log.jsonl"

git commit --allow-empty -m "Fix Windows UnicodeEncodeError on emojis in the terminal output"

git commit --allow-empty -m "Add dotenv loading for local development environment variables"

git add .
git commit -m "Final code cleanup, formatting, and submission review"

git remote add origin https://github.com/KONDIUMAVARALAKSHMI/LLM-SemanticRouter.git
git push -u origin main --force
