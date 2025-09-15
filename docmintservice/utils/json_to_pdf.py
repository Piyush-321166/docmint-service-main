import io
import os
import tempfile
import fitz
import requests

from docmintservice.utils.file_manager import get_minio_file_manager
from docmintservice.utils.uuidutil import get_uuid
from docmintservice.settings import Settings


def json_to_pdf(json_data, output_file):
    
    doc = fitz.open()
    temp_pdf_dir = tempfile.mkdtemp()
    minio_file_manager = get_minio_file_manager()
    for page_data in json_data:
        page = doc.new_page()
        line_num = 1
        for line in page_data["lines"]:
            text = line["text"]
            font_name = line["font"]
            size = int(line["size"])
            origin = line["origin"]
            font_file = os.path.join("./fonts", f"{font_name}.ttf")

            try:
                page.insert_text(
                    point = fitz.Point(origin),
                    text = text,
                    fontfile = font_file,
                    fontname = font_name,
                    fontsize = size,
                    )
            except Exception as e:
                print(f"Error inserting text : {e}")
            line_num += 1
        if page_data["images"]:
            for image_info in page_data["images"]:
                image_url = image_info["image_url"]
                request = requests.get(image_url)
                filestream = io.BytesIO(request.content)
                page.insert_image(
                    rect = fitz.Rect(image_info["bbox"]),
                    stream = filestream,
                    )
    try:
        pdf_filename = f"{output_file}_{get_uuid()}.pdf"
        pdf_path = os.path.join(temp_pdf_dir, pdf_filename)
        doc.save(pdf_path)
        src_path = pdf_path
        dest_path = f"uploaded_pdf/{output_file}/json_to_pdf/{pdf_filename}"
        try:
            object_url = minio_file_manager.upload(src_path, dest_path, Settings.BUCKET_NAME)
        except Exception as e:
            error_message = f"Error uploading PDF to Minio: {e}"
            print(error_message)
        doc.close()
        return object_url
    except Exception as e:
        print(f"Error saving PDF : {e}")


