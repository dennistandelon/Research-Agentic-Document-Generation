import base64
from IPython.display import display, Image
from unstructured.partition.pdf import partition_pdf

class MultimodalExtract:
    def __init__(self, file_path):
        """
        Initializes the MultimodalExtract class by partitioning a PDF file.
        """
        self.file_path = file_path
        self.chunks = partition_pdf(
            filename=file_path,
            infer_table_structure=True,
            strategy="hi_res",
            extract_image_block_types=["Image"],
            extract_image_block_to_payload=True,
            chunking_strategy="by_title",
            max_characters=10000,
            combine_text_under_n_chars=2000,
            new_after_n_chars=6000,
        )

        self.tables = []
        self.texts = []
        self.images_b64 = []
        self._extract_chunks()

    def _extract_chunks(self):
        """
        Extracts tables, texts, and base64-encoded images from the partitioned PDF chunks.
        """
        for chunk in self.chunks:
            # Check for tables
            if "Table" in str(type(chunk)):
                self.tables.append(chunk)

            # Check for text elements
            if "CompositeElement" in str(type(chunk)):
                self.texts.append(chunk)
                
                # Check for images within composite elements
                chunk_els = chunk.metadata.orig_elements
                for el in chunk_els:
                    if "Image" in str(type(el)):
                        self.images_b64.append(el.metadata.image_base64)
                        
    def display_base64_image(self, base64_code):
        """
        Decodes and displays a base64-encoded image.
        """
        if base64_code:
            image_data = base64.b64decode(base64_code)
            display(Image(data=image_data))
        else:
            print("No base64 code provided.")