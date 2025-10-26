from utils.rag_tool import RagDatabase
from utils.form_generator import generate_form_verifikasi_inacbg, get_record_structure

import time
import json
import os

from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

def run_pipeline(medical_record:str, output_path:str):

    """Builds a document from a medical record by extracting, summarizing, and storing its content.
    based on the provided regulation document.
    Args:
        medical_record (str): The medical record to be processed.
    Returns:
        None
    Raises:
        ValueError: If the medical record is empty or invalid.
        Exception: For any other errors that occur during processing.
    Note:
        Ensure that the environment variable OPENAI_API_KEY is set for OpenAI embeddings.
        Resulting document is stored in a local file store ./output
    """

    print("[Build Document Pipeline] Starting Pipeline....")
    print("[Build Document Pipeline] Started at: ", time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()))

    model = ChatOllama(temperature=0.5, model=os.getenv('AGENT_MODEL'))

    print("[Build Document Pipeline] Loading Vector Store....")
    retriever = RagDatabase()
    
    print("[Build Document Pipeline] Retrieving Relevant Chunks....")

    # Retrieve relevant chunks
    query_prompt = f"""
        Given this medical record, extract keywords relevant for regulation matching:
        {medical_record}

        Output only a short query string (diagnosis, procedure codes, important terms).
    """
    query = model.invoke(query_prompt).content
    print(query)
    relevant_chunks = retriever.retrieve(query, k=5)

    print(relevant_chunks)
    
    print("[Build Document Pipeline] Building Document....")
    schema = get_record_structure()

    prompt = f"""
        Extract medical information from the provided record and return ONLY a valid JSON object.

        REQUIRED JSON STRUCTURE:
        {schema}

        SOURCE DOCUMENTS:
        Medical Record: {medical_record}
        Regulation Reference: {relevant_chunks}

        EXTRACTION RULES:

        1. STRICT KEY COMPLIANCE:
        - Use ONLY the keys specified in the structure above
        - Keys must match EXACTLY (case-sensitive, spelling, no variations)
        - Do NOT add, remove, or rename any keys

        2. DATA ACCURACY:
        - Extract information ONLY from the medical record
        - If information is not explicitly stated, use empty string "" for text fields or empty array [] for lists
        - Do NOT infer, assume, or generate information not present in the source
        - Cross-reference with regulation document only for validation, not for filling missing data

        3. ENTITY IDENTIFICATION:
        - Patient name and doctor name are different entities
        - Verify you are assigning names to the correct role

        4. DATA FORMATTING:
        - Dates: Use YYYY-MM-DD format only (e.g., "2024-03-15")
        - Lists/Arrays: Use JSON array format ["item1", "item2"]
        - Paired fields: Ensure corresponding fields have matching element counts
            Example: If diagnosis_codes has 3 items, diagnosis_descriptions must also have 3 items in the same order

        5. CODE-DESCRIPTION PAIRING:
        - Every code MUST have a corresponding description at the same index position
        - If code exists but description is missing, use ""
        - If description exists but code is missing, use ""
        - Maintain array length parity between paired fields

        6. LANGUAGE CONSISTENCY:
        - Return values in the same language as the medical record
        - If medical record is in Indonesian, use Indonesian
        - If medical record is in English, use English

        7. VALIDATION CHECKLIST (verify before output):
        ☐ All keys from structure are present
        ☐ No extra keys added
        ☐ All dates in YYYY-MM-DD format
        ☐ All lists are JSON arrays
        ☐ Paired fields have equal lengths
        ☐ Empty values use "" or [] (not null, "N/A", "Unknown", etc.)
        ☐ Valid JSON syntax (proper quotes, commas, brackets)

        OUTPUT REQUIREMENTS:
        - Return ONLY the JSON object
        - No explanatory text before or after
        - No markdown code blocks
        - No comments within the JSON
        - Ensure the output can be directly parsed by JSON.parse() or json.loads()

        Begin extraction:
    """

    result = model.invoke(prompt)

    try:
        content = result.content

        print("Content:")
        print(content)
        # Extract JSON string from the content
        json_start_index = content.find('</think>', 0) + len("</think>")
        json_string = content[json_start_index:]

        json_start_index = json_string.find('```json') + len("```json") - 1
        json_end_index = json_string.find('```', json_start_index)

        json_string = json_string[json_start_index:json_end_index].strip()

        # Load the JSON string into a Python dictionary
        data = json.loads(json_string)
        print(data)
        
        print("[Build Document Pipeline] Generating Form....")
        generate_form_verifikasi_inacbg(data, output_path)

        print("[Build Document Pipeline] Document Built Successfully.")
        print("[Build Document Pipeline] Output Path: ", output_path)
    except json.JSONDecodeError as e:
        print("Error decoding JSON:", e)
        print("Raw JSON string:\n", json_string)
    finally:
        print("[Build Document Pipeline] Finished at: ", time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()))

