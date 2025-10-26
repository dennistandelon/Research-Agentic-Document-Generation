import uuid
import os
import time
import pickle

from langchain.schema.document import Document

from utils.pdf_extract import MultimodalExtract 
from utils.rag_tool import RagDatabase 

def run_pipeline(file_path: str):
    
    print("[Build Knowledge Pipeline] Starting Lazy-Summary Pipeline....")
    print("[Build Knowledge Pipeline] Started at:", time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()))

    print("[Build Knowledge Pipeline] Loading Vector Store....")
    db = RagDatabase() 

    try:
        print("[Build Knowledge Pipeline] Extracting Document....")

        extractor = MultimodalExtract(file_path)

        print(f"[Build Knowledge Pipeline] Number of text chunks: {len(extractor.texts)}")
        print(f"[Build Knowledge Pipeline] Number of tables: {len(extractor.tables)}")
        print(f"[Build Knowledge Pipeline] Number of images: {len(extractor.images_b64)}")

        for text in extractor.texts:
            doc_id = str(uuid.uuid4())
            db.add_document(
                content=text.text, 
                metadata={"doc_id": doc_id, "type": "text"}
            )

        print(f"[Build Knowledge Pipeline] Stored {len(extractor.texts)} raw text chunks.")

        # Store Tables as Text (HTML formatted)
        for table in extractor.tables:
            doc_id = str(uuid.uuid4())
            db.add_document(
                content=table.metadata.text_as_html,
                metadata={"doc_id": doc_id, "type": "table"}
            )

        print(f"[Build Knowledge Pipeline] Stored {len(extractor.tables)} raw table chunks.")

        # Store Images with CLIP Embeddings
        for img_b64 in extractor.images_b64:
            doc_id = str(uuid.uuid4())
            db.add_document(
                content=img_b64,
                metadata={"doc_id": doc_id, "type": "image"}
            )

        print(f"[Build Knowledge Pipeline] Stored {len(extractor.images_b64)} raw image chunks.")

    except FileNotFoundError:
        print(f"[Build Knowledge Pipeline] Error: The file '{file_path}' was not found.")
        return
    except Exception as e:
        print(f"[Build Knowledge Pipeline] Unexpected error: {e}")
        return
    finally:
        print("[Build Knowledge Pipeline] Pipeline Stopped.")
        print("[Build Knowledge Pipeline] Finished at:", time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()))
