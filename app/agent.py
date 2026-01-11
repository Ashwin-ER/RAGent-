import os
from openai import AzureOpenAI
from app.rag import RAG
from app.models import QueryResponse
from typing import Dict
import json

class AI_Agent:
    def __init__(self, session_id=None):
        self.api_key = os.getenv('AZURE_OPENAI_API_KEY')
        if self.api_key:
            self.client = AzureOpenAI(
                api_key=self.api_key,
                api_version='2023-12-01-preview',
                azure_endpoint=os.getenv('AZURE_OPENAI_ENDPOINT')
            )
        else:
            self.client = None
        self.rag = RAG()
        self.session_id = session_id
        self.memory: Dict[str, str] = {}  # simple memory

    async def process_query(self, query: str) -> QueryResponse:
        try:
            if not self.client:
                # Mock response for demo
                answer = f'Mock answer for: {query}'
                sources = []
            else:
                # Decide if need RAG or direct answer
                if self.needs_rag(query):
                    context = self.rag.retrieve(query)
                    prompt = self.build_prompt_with_context(query, context)
                else:
                    prompt = self.build_direct_prompt(query)

                # Add memory
                if self.session_id:
                    history = self.memory.get(self.session_id, '')
                    prompt = f'{history}\n{prompt}'

                response = self.client.chat.completions.create(
                    model=os.getenv('AZURE_OPENAI_DEPLOYMENT', 'gpt-4'),
                    messages=[{'role': 'user', 'content': prompt}],
                    tools=self.get_tools()
                )

                # Handle tool calls if any
                if response.choices[0].message.tool_calls:
                    tool_call = response.choices[0].message.tool_calls[0]
                    if tool_call.function.name == 'calculate':
                        args = json.loads(tool_call.function.arguments)
                        expr = args.get('expression', '')
                        try:
                            result = eval(expr)
                            answer = f'The result of {expr} is {result}'
                        except:
                            answer = 'Error calculating expression'
                    else:
                        answer = response.choices[0].message.content or 'No answer'
                else:
                    answer = response.choices[0].message.content or 'No answer'
                sources = self.rag.get_sources() if self.needs_rag(query) else []

            # Update memory
            if self.session_id:
                self.memory[self.session_id] = f'Q: {query}\nA: {answer}'

            return QueryResponse(answer=answer, source=sources)
        except Exception as e:
            return QueryResponse(answer=f'Error: {str(e)}', source=[])

    def needs_rag(self, query: str) -> bool:
        # Simple logic: if query mentions 'policy' or 'document'
        return 'policy' in query.lower() or 'document' in query.lower()

    def build_prompt_with_context(self, query: str, context: str) -> str:
        return f'Context: {context}\nQuestion: {query}\nAnswer based on context.'

    def build_direct_prompt(self, query: str) -> str:
        return f'Answer the question: {query}'

    def get_tools(self):
        # At least one tool: calculate
        return [
            {
                'type': 'function',
                'function': {
                    'name': 'calculate',
                    'description': 'Calculate a simple math expression',
                    'parameters': {
                        'type': 'object',
                        'properties': {
                            'expression': {'type': 'string', 'description': 'Math expression like \'2+2\''}
                        },
                        'required': ['expression']
                    }
                }
            }
        ]
