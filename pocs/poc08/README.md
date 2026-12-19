# POC-08 AWS Strands rescue agent
Install Ollama from https://ollama.com/download/windows and run:
```cmd
ollama pull qwen2.5:3b
.venv\Scripts\python -m pip install -r pocs\poc08\requirements.txt
.venv\Scripts\python -m pocs.poc08.agent
.venv\Scripts\python -m pytest tests/test_rescue_agent.py -q
```
Local model must support tool calling; compatibility and SDK install are not yet verified. Weather uses live Open-Meteo; shelters and reports are fictional. Human approval is outside the agent tool set and never dispatches anything. Tool logs contain coordinates; use fictional inputs and do not publish private logs. No AWS credentials needed for this local configuration. Model download and local compute required. No measured agent reliability or completed end-to-end run yet.
