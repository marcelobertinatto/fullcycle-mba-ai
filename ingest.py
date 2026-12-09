import os
import sys
import time
from dotenv import load_dotenv
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_postgres import PGVector
from handle_print_text import handle_print_text

load_dotenv()

# carrega o caminho do PDF do ambiente
PDF_PATH = os.getenv("PDF_PATH")

# carrega o modelo de embedding do ambiente
EMBBEDING_MODEL = os.getenv("GOOGLE_EMBEDDING_MODEL")

# Database URL para conexão com o banco de dados PostGreSQL
DATABASE_URL = os.getenv("DATABASE_URL")

# Nome da Collection no banco de dados PostGreSQL para armazenar os chunks de documentos
COLLECTION_NAME = os.getenv("PG_VECTOR_COLLECTION_NAME")


def ingest_pdf() -> None:

    if not EMBBEDING_MODEL:
        handle_print_text(
            "EMBEDDING_MODEL não encontrada. Verifique o arquivo .env", True
        )
        sys.exit(1)

    if not PDF_PATH:
        handle_print_text("PDF_PATH não encontrada. Verifique o arquivo .env", True)
        sys.exit(1)

    if not DATABASE_URL:
        handle_print_text("DATABASE_URL não encontrada. Verifique o arquivo .env", True)
        sys.exit(1)

    if not COLLECTION_NAME:
        handle_print_text(
            "PG_VECTOR_COLLECTION_NAME não encontrada. Verifique o arquivo .env", True
        )
        sys.exit(1)

    # carrega o PDF usando o PyPDFLoader
    pdf = PyPDFLoader(PDF_PATH).load()

    # quebra em chunks
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)

    # depois de carregar o PDF, ele é dividido em documentos menores usando o splitter
    # que vem dos chunks
    docs = splitter.split_documents(pdf)

    # cria embeddings para cada chunk usando o modelo de embedding do Google Generative AI
    embbedings = GoogleGenerativeAIEmbeddings(model=EMBBEDING_MODEL)

    # chama interface PGVector para conectar no banco de dados PostGreSQL e armazenar os embeddings
    # e os chunks de texto no banco de dados
    vectors = PGVector(
        embeddings=embbedings,
        connection=DATABASE_URL,
        collection_name=COLLECTION_NAME,
        use_jsonb=True,
        pre_delete_collection=True,  # Automaticamente delete a collection antiga
        # e a recria novamente com as novas dimensões
    )

    # ids para diferenciar os chunks de documentos no banco de dados
    ids = [f"chunk_{i}" for i in range(len(docs))]

    # processa os documentos em batches para evitar rate limiting da modelo de embbeding do Google
    batch_size = 5

    for i in range(0, len(docs), batch_size):
        batch_docs = docs[i : i + batch_size]
        batch_ids = ids[i : i + batch_size]

        # salva os chunks de documentos e seus embeddings no banco de dados
        vectors.add_documents(batch_docs, ids=batch_ids)

        handle_print_text(f"Processed {min(i + batch_size, len(docs))}/{len(docs)}")
        # adiciona esse sleep para evitar rate limiting do modelo de embedding
        # do Google Generative AI
        time.sleep(10)

    handle_print_text(
        f"PDF {PDF_PATH} processado e chunks armazenados no banco de dados com sucesso."
    )


if __name__ == "__main__":
    ingest_pdf()
