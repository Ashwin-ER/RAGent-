import os
from app.rag import RAG
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchIndex,
    SearchField,
    SearchFieldDataType,
    SimpleField,
    SearchableField,
    VectorSearch,
    VectorSearchProfile,
    HnswAlgorithmConfiguration
)

def setup_index():
    index_client = SearchIndexClient(
        endpoint=os.getenv("AZURE_SEARCH_ENDPOINT"),
        credential=AzureKeyCredential(os.getenv("AZURE_SEARCH_KEY"))
    )

    fields = [
        SimpleField(name="id", type=SearchFieldDataType.String, key=True),
        SearchableField(name="content", type=SearchFieldDataType.String),
        SearchField(name="contentVector", type=SearchFieldDataType.Collection(SearchFieldDataType.Single), vector_search_dimensions=1536, vector_search_profile_name="myHnswProfile"),
        SimpleField(name="source", type=SearchFieldDataType.String)
    ]

    vector_search = VectorSearch(
        profiles=[VectorSearchProfile(name="myHnswProfile", algorithm_configuration_name="myHnsw")],
        algorithms=[HnswAlgorithmConfiguration(name="myHnsw")]
    )

    index = SearchIndex(name=os.getenv("AZURE_SEARCH_INDEX"), fields=fields, vector_search=vector_search)
    index_client.create_index(index)

def upload_documents():
    rag = RAG()
    documents = [
        {"id": "1", "content": open("documents/policy1.txt").read(), "source": "policy1.txt"},
        {"id": "2", "content": open("documents/faq1.txt").read(), "source": "faq1.txt"},
        {"id": "3", "content": open("documents/tech1.txt").read(), "source": "tech1.txt"},
        {"id": "4", "content": open("documents/policy2.txt").read(), "source": "policy2.txt"},
        {"id": "5", "content": open("documents/faq2.txt").read(), "source": "faq2.txt"}
    ]
    for doc in documents:
        embedding = rag.get_embedding(doc["content"])
        doc["contentVector"] = embedding
        rag.search_client.upload_documents(documents=[doc])

if __name__ == "__main__":
    setup_index()
    upload_documents()