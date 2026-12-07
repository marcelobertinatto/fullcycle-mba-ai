from pathlib import Path

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_postgres import PGVector
from langchain_core.prompts import PromptTemplate
import os

# Always finds .env in the project folder regardless of where you run python from
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path, override=True)

conn_str = os.getenv("PGVECTOR_CONNECTION_STRING")
if not conn_str:
    raise RuntimeError(
        f"PGVECTOR_CONNECTION_STRING não encontrada. Verifique o arquivo: {env_path}"
    )

PROMPT_TEMPLATE = """
CONTEXT:

{context}

RULES:
- Answer only based on the CONTEXT.
- If the information is not explicitly in the CONTEXT, answer:

"I don't have the necessary information to answer your question."
- Never invent or use external knowledge.
- Never produce opinions or interpretations beyond what is written.

EXAMPLES OF OUT-OF-CONTEXT QUESTIONS:
Question: "What is the capital of France?"
Answer: "I don't have the necessary information to answer your question."

Question: "How many customers will we have in 2024?"
Answer: "I don't have the necessary information to answer your question."

Question: "Do you think this is good or bad?"
Answer: "I don't have the necessary information to answer your question."

USER QUESTION:
{question}

ANSWER THE "USER QUESTION"
"""


def search_prompt(question=None):
    try:
        # carrega o embbeding model da arquivo .env
        embedding_model = os.getenv("EMBEDDING_MODEL")

        # carrega o modelo de chat da arquivo .env
        llm_model = os.getenv("MODEL_CHAT_GOOGLE_GENERATIVE_AI")

        # configura embeddings baseado no modelo do Google Generative AI para transformar
        # o texto em vetores
        embeddings = GoogleGenerativeAIEmbeddings(model=embedding_model)

        # carrega a LLM do Google Generative AI para responder perguntas com base no contexto
        llm = ChatGoogleGenerativeAI(model=llm_model, temperature=0)

        # configura PGVector para conectar ao banco de dados PostgreSQL e buscar os vetores
        chunks_pg_vector = PGVector(
            embeddings=embeddings,
            collection_name=os.getenv("PGVECTOR_COLLECTION"),
            connection=os.getenv("PGVECTOR_CONNECTION_STRING"),
            use_jsonb=True,
        )

        prompt = PromptTemplate.from_template(PROMPT_TEMPLATE)

        # PGVector automatically embeds `user_input` and searches PostgreSQL
        # k=10 returns the top 10 most relevant PDF chunks
        matching_chunks = chunks_pg_vector.similarity_search(question, k=10)

        # garantir que matching_chunks não está vazio antes de tentar concatenar os conteúdos
        if not matching_chunks:
            return "Não tenho informações necessárias para responder sua pergunta."

        # contenar o conteúdo dos documentos correspondentes em uma única string
        doc_content_concat = "\n".join([doc.page_content for doc in matching_chunks])

        # passando o contexto concatenado e a pergunta do usuário para o prompt
        final_text = prompt.format(context=doc_content_concat, question=question)

        # Passo D: Chama a IA e devolve a resposta em texto
        resposta = llm.invoke(final_text)

        return resposta.content

    except Exception as e:
        # aplicando um try/exception para capturar erros de conexão com o banco de dados
        print(f"Erro ao conectar: {str(e).splitlines()[0]}")
        return None
