import sys

from langchain_community.document_loaders import PyPDFLoader

import os
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_postgres import PGVector
from langchain_text_splitters import RecursiveCharacterTextSplitter

# carregando variáveis de ambiente do arquivo .env
load_dotenv()

# carregando o modelo de embeddings do arquivo .env
embedding_model = os.getenv("EMBEDDING_MODEL")


def ingest_pdf():

    # loading the PDF file
    loader = PyPDFLoader(os.getenv("PDF_PATH")).load()

    # chunks
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)

    # separando o pdf em documentos menores para facilitar a busca e o processamento
    chunks = splitter.split_documents(loader)

    # setting embeddings model up
    embeddings = GoogleGenerativeAIEmbeddings(model=embedding_model)

    # usando um try-except para lidar com erros ao conectar ao PostgreSQL
    try:
        chunks_pg_vector = PGVector(
            embeddings=embeddings,
            collection_name=os.getenv("PGVECTOR_COLLECTION"),
            connection=os.getenv("PGVECTOR_CONNECTION_STRING"),
            use_jsonb=True,
        )

        # criar ids para os documentos para que sejam únicos e possam ser referenciados
        # posteriormente.
        # Isso é necessário porque o método add_documents do PGVector requer ids únicos
        # para cada documento.
        ids = [f"doc-{i}" for i in range(len(chunks))]

        # adiciona os documentos ao PGVector, associando cada chunk a um id único
        # e salva no banco de dados PostgreSQL
        chunks_pg_vector.add_documents(chunks, ids=ids)

        pass

    except Exception as e:
        # Extrair apenas a mensagem principal do driver sem o excesso de informações do SQLAlchemy
        reason = str(e.orig).splitlines()[0] if getattr(e, "orig", None) else str(e)
        print(f"Falha na conexão com a base de dados: {reason}")
        print(
            "Dica: Docker Desktop e seu container do Postgres devem estar em execução."
        )
        sys.exit(1)


if __name__ == "__main__":
    ingest_pdf()
