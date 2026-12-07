import sys

from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_postgres import PGVector
import os

load_dotenv()

# loading embedding model
embedding_model = os.getenv("EMBEDDING_MODEL")

# loading the PDF file
loader = PyPDFLoader(os.getenv("PDF_PATH")).load()

# splitting the PDF into chunks
splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)

chunks = splitter.split_documents(loader)

# setting embeddings model up
embeddings = GoogleGenerativeAIEmbeddings(model=embedding_model)

# turning embeddings into vectors
# handling errors when connecting to PostgreSQL
try:
    chunks_pg_vector = PGVector(
        embeddings=embeddings,
        collection_name=os.getenv("PGVECTOR_COLLECTION"),
        connection=os.getenv("PGVECTOR_CONNECTION_STRING"),
        use_jsonb=True,
        # Fail after 3 seconds instead of hanging if Docker is closed
        engine_args={"connect_args": {"connect_timeout": 3}},
    )
except Exception as e:
    # Extract only the core driver message without SQLAlchemy's extra clutter
    reason = str(e.orig).splitlines()[0] if getattr(e, "orig", None) else str(e)
    print(f"Database connection failed: {reason}")
    print("Hint: Make sure Docker Desktop and your Postgres container are running.")
    sys.exit(1)


# the code cannot call len directly because it is a python's built-in function, so we need to convert into
# ids using PGVector's method to get the number of vectors in the collection
ids = chunks_pg_vector.add_documents(chunks)

# get the user's input
user_input = input("Enter your question: ")

# PGVector automatically embeds `user_input` and searches PostgreSQL
# k=10 returns the top 10 most relevant PDF chunks
matching_chunks = chunks_pg_vector.similarity_search_with_score(user_input, k=10)

for i, (doc, score) in enumerate(matching_chunks, 1):
    print(f"\n--- Match {i} ---")
    print(f"Score: {score} | Content: {doc.page_content}")

# print(f"Number of pages: {len(loader)}")

# print(f"First Page: {loader[0].page_content}")

# print(f"Number of chunks: {len(chunks)}")

# print(f"Number of Vectors: {len(ids)}")

# input_user = input("Enter your username: ")

# print(f"Username: {input_user}")
