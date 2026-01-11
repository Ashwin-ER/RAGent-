import os
from azure.search.documents import SearchClient
from azure.core.credentials import AzureKeyCredential
from openai import AzureOpenAI
from typing import List

class RAG:
    def __init__(self):
        self.endpoint = os.getenv('AZURE_SEARCH_ENDPOINT')
        if self.endpoint:
            self.search_client = SearchClient(
                endpoint=self.endpoint,
                index_name=os.getenv('AZURE_SEARCH_INDEX'),
                credential=AzureKeyCredential(os.getenv('AZURE_SEARCH_KEY'))
            )
            self.openai_client = AzureOpenAI(
                api_key=os.getenv('AZURE_OPENAI_API_KEY'),
                api_version='2023-12-01-preview',
                azure_endpoint=os.getenv('AZURE_OPENAI_ENDPOINT')
            )
        else:
            self.search_client = None
            self.openai_client = None
        self.sources = []

    def retrieve(self, query: str) -> str:
        if not self.search_client or not self.openai_client:
            # Mock retrieval
            self.sources = ['mock_doc1.txt', 'mock_doc2.txt']
            return 'Mock context from documents.'
        # Embed query
        embedding = self.get_embedding(query)
        # Search
        results = self.search_client.search(
            search_text=query,
            vectors=[{'value': embedding, 'fields': 'contentVector', 'k': 3}],
            select=['content', 'source']
        )
        context = ''
        self.sources = []
        for result in results:
            context += result['content'] + '\n'
            self.sources.append(result['source'])
        return context

    def get_embedding(self, text: str) -> List[float]:
        if not self.openai_client:
            return [0.0] * 1536  # Mock embedding
        response = self.openai_client.embeddings.create(
            input=text,
            model=os.getenv('AZURE_OPENAI_EMBEDDING_MODEL', 'text-embedding-ada-002')
        )
        return response.data[0].embedding

    def get_sources(self) -> List[str]:
        return self.sources
