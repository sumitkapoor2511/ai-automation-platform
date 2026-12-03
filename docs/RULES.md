# Engineering & Security Rules — AI Automation Platform
1. Never hardcode API keys or database credentials; load via environment variables.
2. Enforce tenant/user isolation and page-cited RAG grounding on all `/rag/query` calls.
3. Validate uploaded PDF/DOCX payloads and keep Docker services health-checked.
