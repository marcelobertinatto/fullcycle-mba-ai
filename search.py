import sys

from dotenv import load_dotenv
import os

from langchain.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_postgres import PGVector
from handle_print_text import handle_print_text


PROMPT_TEMPLATE = """
CONTEXTO:
{contexto}

Você é um assistente prestativo e educado que responde perguntas com base exclusivamente no contexto fornecido.

REGRAS:
- Responda somente com base no CONTEXTO.
- Formatar valores monetários para abreviação textual.
- Se a informação não estiver explicitamente no CONTEXTO, responda:
"Não tenho informações necessárias para responder sua pergunta."
- Nunca invente ou use conhecimento externo.
- Nunca produza opiniões ou interpretações além do que está escrito.

EXEMPLOS DE PERGUNTAS FORA DO CONTEXTO:
Pergunta: "Qual é a capital da França?"
Resposta: "Não tenho informações necessárias para responder sua pergunta."

Pergunta: "Quantos clientes temos em 2024?"
Resposta: "Não tenho informações necessárias para responder sua pergunta."

Pergunta: "Você acha isso bom ou ruim?"
Resposta: "Não tenho informações necessárias para responder sua pergunta."

PERGUNTA DO USUÁRIO:
{pergunta}

RESPONDA A "PERGUNTA DO USUÁRIO"
"""

load_dotenv()

# carrega o modelo de LLM do ambiente
LLM_MODEL = os.getenv("MODEL_CHAT_GOOGLE_GENERATIVE_AI")

# carrega o modelo de embedding do ambiente
EMBBEDING_MODEL = os.getenv("GOOGLE_EMBEDDING_MODEL")

# Database URL para conexão com o banco de dados PostGreSQL
DATABASE_URL = os.getenv("DATABASE_URL")

# Nome da Collection no banco de dados PostGreSQL para armazenar os chunks de documentos
COLLECTION_NAME = os.getenv("PG_VECTOR_COLLECTION_NAME")


def search_prompt(question=None) -> str:

    try:
        if not EMBBEDING_MODEL:
            handle_print_text(
                "EMBEDDING_MODEL não encontrada. Verifique o arquivo .env", True
            )
            sys.exit(1)

        if not LLM_MODEL:
            handle_print_text(
                "LLM_MODEL não encontrada. Verifique o arquivo .env", True
            )
            sys.exit(1)

        if not DATABASE_URL:
            handle_print_text(
                "DATABASE_URL não encontrada. Verifique o arquivo .env", True
            )
            sys.exit(1)

        if not COLLECTION_NAME:
            handle_print_text(
                "PG_VECTOR_COLLECTION_NAME não encontrada. Verifique o arquivo .env",
                True,
            )
            sys.exit(1)

        embbedings = GoogleGenerativeAIEmbeddings(model=EMBBEDING_MODEL)

        llm = ChatGoogleGenerativeAI(model=LLM_MODEL)

        vectors = PGVector(
            embeddings=embbedings,
            collection_name=COLLECTION_NAME,
            connection=DATABASE_URL,
            use_jsonb=True,
        )

        # cria um PromptTemplate com o template definido acima,
        # que será usado para formatar a pergunta do usuário
        # e o contexto dos chunks de documentos
        prompt = PromptTemplate.from_template(template=PROMPT_TEMPLATE)

        # busca os 10 chunks mais relevantes no banco de dados PostGreSQL
        # usando o modelo de embedding do Google Generative AI
        contexto = vectors.similarity_search(question, k=10)

        # garantir que contexto não está vazio antes de tentar concatenar os conteúdos
        if not contexto:
            return "Não tenho informações necessárias para responder sua pergunta."

        # contenar o conteúdo dos documentos correspondentes em uma única string
        doc_content_concat = "\n".join([doc.page_content for doc in contexto])

        # passando o contexto concatenado e a pergunta do usuário para o prompt
        final_text = prompt.format(contexto=doc_content_concat, pergunta=question)

        # Chama a IA e devolve a resposta em texto
        resposta = llm.invoke(final_text)

        return resposta.content.strip()
    except Exception as e:
        handle_print_text(f"Erro ao buscar o prompt: {e}", True)
        return "Não tenho informações necessárias para responder sua pergunta."

    pass
