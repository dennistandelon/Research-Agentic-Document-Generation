from langchain_chroma import Chroma
from langchain.storage import LocalFileStore
from langchain_openai.embeddings import OpenAIEmbeddings
from sentence_transformers import SentenceTransformer
import numpy as np
import base64
from PIL import Image
from io import BytesIO

import os

PERSIST_DIR = os.getenv("PERSIST_DIR", "persist_dir")

class RagDatabase:
    _instance = None
    _is_initialized = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not self._is_initialized:
            print("Initializing RagDatabase...")

            self.embedder = SentenceTransformer("clip-ViT-B-32") 

            # ✅ Vectorstore
            self.vectorstore = Chroma(
                collection_name="multi_modal_rag",
                persist_directory=PERSIST_DIR
            )

            # ✅ Raw document storage
            self.store = LocalFileStore(PERSIST_DIR + "/doc_store")

            self._is_initialized = True
        else:
            print("RagDatabase already initialized. Skipping initialization.")
    
    def embed_text(self, text: str):
        emb = self.embedder.encode(text, convert_to_numpy=True)
        return emb.tolist()

    def embed_image(self, image_b64: str):
        img = Image.open(BytesIO(base64.b64decode(image_b64)))
        return self.embedder.encode(img, convert_to_numpy=True).tolist()


    def add_document(self, content, metadata):
        """Insert text or image into Chroma with proper embedding."""
        if metadata.get("type") == "image":
            embedding = self.embed_image(content)
        else:
            embedding = self.embed_text(content)

        doc_id = metadata.get("doc_id") or str(uuid.uuid4())

        self.vectorstore._collection.add(
            ids=[doc_id],
            embeddings=[embedding],
            documents=[content],
            metadatas=[metadata]
        )


    def retrieve(self, query: str, k=5):
        """Search using text embedding, return both text & image chunks."""
        query_embedding = self.embed_text(query)
        results = self.vectorstore.similarity_search_by_vector(query_embedding, k=k)
        return results
