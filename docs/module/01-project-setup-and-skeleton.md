# Module 01: Project Setup and Skeleton

**Version:** 0.1

## Business requirement

Prepare a clean Python development environment using UV.

## Files to create

- `requirements.txt`
- `.gitignore`

We will create the root `.env` immediately after generating the ADK project.

> All commands below are for **Windows Command Prompt (`cmd.exe`)**.

## Step 1: Create the project

```bat
mkdir IT_Helpdesk_ADK
cd IT_Helpdesk_ADK
uv venv --python 3.12
.venv\Scripts\activate.bat
```

UV supports creating and managing virtual environments with pip-compatible dependency installation.

## Step 2: Create `requirements.txt`

Open the file in Notepad:

```bat
notepad requirements.txt
```

Add this content and save:

```text
# Google ADK with database support
google-adk[db]==2.17.1

# Conversational interface
streamlit==1.69.0

# Environment configuration
python-dotenv

# Structured output
pydantic

# Asynchronous SQLite
aiosqlite
```

## Step 3: Install dependencies

```bat
uv pip install -r requirements.txt
```

## Step 4: Create `.gitignore`

```bat
notepad .gitignore
```

Add this content and save:

```text
.venv/
.env
__pycache__/
*.pyc
*.db
*.db-shm
*.db-wal
.adk/
.pytest_cache/
.vscode/
```

## Testing

```bat
adk --help
streamlit --version
```

| Test | Expected result |
|---|---|
| ADK command | Available commands appear |
| Streamlit command | Installed version appears |
| Missing dependency | Resolve during installation |

## Learning checkpoint

The development environment is ready.
