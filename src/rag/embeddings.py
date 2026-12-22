"""Create the local Hugging Face embedding model."""

from langchain_huggingface import HuggingFaceEmbeddings

# The course PDFs are French. This compact multilingual model supports French
# and English without requiring special query/document prefixes.
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


def get_embeddings(model_name: str = MODEL_NAME) -> HuggingFaceEmbeddings:
    return HuggingFaceEmbeddings(
        model_name=model_name,
        encode_kwargs={"normalize_embeddings": True},
    )
