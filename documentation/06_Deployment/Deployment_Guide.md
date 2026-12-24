# Deployment and Setup Guide

1. Install Python 3.10 or later.
2. Extract the project folder.
3. Open the folder in VS Code.
4. Create a virtual environment: `py -m venv .venv`
5. Activate it in PowerShell: `.venv\Scripts\Activate.ps1`
6. Install dependencies: `pip install -r requirements.txt`
7. Copy `.env.example` to `.env`.
8. Add your Gemini API key to `.env`.
9. Start the app: `streamlit run app.py`
10. Open the local URL printed by Streamlit.

To run without a Gemini key, local note/task management still works; AI actions will show a configuration message.
