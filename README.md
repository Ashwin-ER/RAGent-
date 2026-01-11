# AI Agent with RAG

## Architecture Overview

The application is an AI agent that answers user queries, either directly using LLM or by retrieving relevant information from documents via RAG.

- **AI Agent**: Decides query type, handles prompt engineering, tool calling, and session memory.
- **RAG System**: Retrieves relevant document chunks from Azure AI Search using embeddings.
- **Backend API**: FastAPI service with /ask endpoint.
- **Deployment**: Dockerized for Azure App Service.

Diagram (text):
```
User Query -> FastAPI /ask -> AI Agent -> Decide: Direct or RAG
If RAG: Query -> Embed -> Search Azure AI Search -> Retrieve Chunks -> Pass to LLM
LLM Response -> Structured Answer with Sources
```

## Tech Stack

- Python 3.9
- FastAPI
- Azure OpenAI
- Azure AI Search
- Docker (optional)

## Setup Instructions

### Local Setup

1. Clone the repo
2. Install dependencies: `pip install -r requirements.txt`
3. Set up Azure resources:
   - Azure OpenAI service (deploy gpt-4 and text-embedding-ada-002)
   - Azure AI Search service
   - Create index with fields: id (string, key), content (string, searchable), contentVector (Collection(Single), vector), source (string)
4. Run setup_search.py to create index and upload documents: `python setup_search.py`
5. Copy .env.example to .env and fill in values (add AZURE_OPENAI_DEPLOYMENT and AZURE_OPENAI_EMBEDDING_MODEL if different)
6. Run: `uvicorn app.main:app --reload`

### Azure Deployment

1. Create Azure App Service (Linux, Python)
2. Set environment variables in App Service Configuration
3. Deploy code via Git deployment or ZIP upload
4. For Docker: Build image, push to Azure Container Registry, then deploy to App Service with Docker

## Design Decisions

- Used Azure services for consistency and scalability
- Simple in-memory session memory (for demo purposes)
- Tool calling implemented with a basic calculator function
- RAG retrieves top 3 similar chunks

## Limitations & Future Improvements

- Memory is not persistent across restarts
- No user authentication or rate limiting
- Basic error handling
- Calculator tool uses eval (unsafe for prod)
- Add more tools, database for memory, logging with Azure Monitor, PDF support