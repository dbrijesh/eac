# EAaC Quick Command Reference

## 🚀 Getting Started

### Initial Setup

```bash
# Install Python dependencies for core system
pip install -r requirements.txt

# Install Flask API dependencies
cd api
pip install -r requirements.txt
cd ..

# Install React UI dependencies
cd ui
npm install
cd ..
```

## 💻 CLI Commands

### Basic Usage

```bash
# Validate architecture
python -m src.cli examples/enterprise-platform.yaml validate

# Show architecture summary
python -m src.cli examples/enterprise-platform.yaml summary

# List all components
python -m src.cli examples/enterprise-platform.yaml list

# List by tier
python -m src.cli examples/enterprise-platform.yaml list --tier application

# List by domain
python -m src.cli examples/enterprise-platform.yaml list --domain infrastructure
```

### Component Details

```bash
# Show component details
python -m src.cli examples/enterprise-platform.yaml show svc-business-logic

# Show dependency tree
python -m src.cli examples/enterprise-platform.yaml deps svc-business-logic
```

### Impact Analysis

```bash
# Analyze current impact
python -m src.cli examples/enterprise-platform.yaml impact svc-business-logic

# Analyze impact with new version
python -m src.cli examples/enterprise-platform.yaml impact db-primary-postgres --version 16.1
```

### Update Planning

```bash
# Generate update plan for Spring Boot
python -m src.cli examples/enterprise-platform.yaml update svc-business-logic 3.2.1

# Generate update plan for PostgreSQL
python -m src.cli examples/enterprise-platform.yaml update db-primary-postgres 16.1
```

## 🌐 Web UI Commands

### Start the Backend API

```bash
# Terminal 1: Start Flask API
cd api
python app.py
# Server runs on http://localhost:5000
```

### Start the Frontend

```bash
# Terminal 2: Start React app
cd ui
npm start
# App opens at http://localhost:3000
```

### Production Build

```bash
# Build React for production
cd ui
npm run build
# Output in ui/build/
```

## 🎬 Demo Commands

### Run Full Demo

```bash
# Windows (no emojis)
python demo_win.py

# Linux/Mac (with emojis)
python demo.py

# View saved output
cat demo_output.txt   # Linux/Mac
type demo_output.txt  # Windows
```

## 🧪 API Testing

### Test API Endpoints

```bash
# Health check
curl http://localhost:5000/api/health

# Get architecture
curl http://localhost:5000/api/architecture

# Get all components
curl http://localhost:5000/api/components

# Get component details
curl http://localhost:5000/api/components/svc-business-logic

# Analyze impact (POST)
curl -X POST http://localhost:5000/api/impact/db-primary-postgres \
  -H "Content-Type: application/json" \
  -d '{"version": "16.1"}'

# Generate update plan (POST)
curl -X POST http://localhost:5000/api/update/svc-business-logic \
  -H "Content-Type: application/json" \
  -d '{"target_version": "3.2.1"}'
```

## 📝 Common Workflows

### Workflow 1: Quick Check

```bash
# 1. Validate architecture
python -m src.cli examples/enterprise-platform.yaml validate

# 2. View summary
python -m src.cli examples/enterprise-platform.yaml summary

# 3. List critical components (in output)
python -m src.cli examples/enterprise-platform.yaml list | grep CRITICAL
```

### Workflow 2: Component Analysis

```bash
# 1. Show component
python -m src.cli examples/enterprise-platform.yaml show db-primary-postgres

# 2. See dependencies
python -m src.cli examples/enterprise-platform.yaml deps db-primary-postgres

# 3. Analyze impact
python -m src.cli examples/enterprise-platform.yaml impact db-primary-postgres
```

### Workflow 3: Plan Update

```bash
# 1. Check current version
python -m src.cli examples/enterprise-platform.yaml show svc-business-logic

# 2. Analyze impact of new version
python -m src.cli examples/enterprise-platform.yaml impact svc-business-logic --version 3.2.1

# 3. Generate update plan
python -m src.cli examples/enterprise-platform.yaml update svc-business-logic 3.2.1
```

### Workflow 4: Web UI Exploration

```bash
# 1. Start backend
cd api && python app.py &

# 2. Start frontend
cd ui && npm start

# 3. Open browser to http://localhost:3000

# 4. Navigate through:
#    - Dashboard (/)
#    - Dependency Graph (/graph)
#    - Component Explorer (/components)
#    - Impact Analysis (/impact)
#    - Update Planner (/update)
```

## 🛠️ Development Commands

### Create New Architecture

```bash
# 1. Copy example
cp examples/enterprise-platform.yaml my-architecture.yaml

# 2. Edit file
nano my-architecture.yaml  # or your editor

# 3. Validate
python -m src.cli my-architecture.yaml validate

# 4. View summary
python -m src.cli my-architecture.yaml summary
```

### Update API to Use New Architecture

```python
# Edit api/app.py
ARCHITECTURE_FILE = 'path/to/my-architecture.yaml'

# Restart API
python api/app.py
```

## 🔍 Debugging Commands

### Check Python Environment

```bash
# Check Python version
python --version

# Check installed packages
pip list | grep -E "PyYAML|Flask"

# Check imports
python -c "from src import ArchitectureParser; print('OK')"
```

### Check Node Environment

```bash
# Check Node version
node --version

# Check npm version
npm --version

# Check installed packages
cd ui && npm list
```

### Check API Status

```bash
# Test health endpoint
curl http://localhost:5000/api/health

# Test with verbose output
curl -v http://localhost:5000/api/architecture

# Check Flask logs (in terminal running app.py)
```

## 📊 Output Commands

### Save Output to Files

```bash
# Save validation results
python -m src.cli examples/enterprise-platform.yaml validate > validation.txt

# Save component list
python -m src.cli examples/enterprise-platform.yaml list > components.txt

# Save update plan
python -m src.cli examples/enterprise-platform.yaml update svc-business-logic 3.2.1 > update-plan.txt

# Save demo output
python demo_win.py > demo-output.txt 2>&1
```

### Format Output

```bash
# Show only errors
python -m src.cli examples/enterprise-platform.yaml validate 2>&1 | grep -E "Error|Failed"

# Show only component names
python -m src.cli examples/enterprise-platform.yaml list | grep -E "^   " | cut -d'-' -f1

# Count components
python -m src.cli examples/enterprise-platform.yaml list | grep -c "components"
```

## 🔄 Restart Commands

### Restart Everything

```bash
# Stop all (Ctrl+C in each terminal)

# Restart API
cd api && python app.py

# Restart UI (in new terminal)
cd ui && npm start
```

### Clear Caches

```bash
# Clear npm cache
cd ui
rm -rf node_modules package-lock.json
npm install

# Clear Python cache
find . -type d -name __pycache__ -exec rm -rf {} +
find . -type f -name "*.pyc" -delete
```

## 📦 Package Commands

### Install/Update Packages

```bash
# Update Python packages
pip install --upgrade -r requirements.txt
pip install --upgrade -r api/requirements.txt

# Update npm packages
cd ui
npm update
npm audit fix  # Fix security vulnerabilities
```

## 🎯 Quick Reference

| Task | Command |
|------|---------|
| Validate | `python -m src.cli <file> validate` |
| Summary | `python -m src.cli <file> summary` |
| List all | `python -m src.cli <file> list` |
| Show component | `python -m src.cli <file> show <id>` |
| Analyze impact | `python -m src.cli <file> impact <id>` |
| Update plan | `python -m src.cli <file> update <id> <version>` |
| Dependency tree | `python -m src.cli <file> deps <id>` |
| Run demo | `python demo_win.py` |
| Start API | `cd api && python app.py` |
| Start UI | `cd ui && npm start` |

## 🆘 Help Commands

```bash
# CLI help
python -m src.cli --help

# Command-specific help
python -m src.cli examples/enterprise-platform.yaml --help

# View README
cat README.md        # Linux/Mac
type README.md       # Windows

# View UI guide
cat UI_README.md     # Linux/Mac
type UI_README.md    # Windows
```

---

**Copy and paste these commands to get started quickly!**
