import os
import shutil
import tempfile
import fitz
import requests
from pathlib import Path

from docmintservice.utils.file_manager import get_minio_file_manager
from docmintservice.settings import Settings

def download_file(url: str, destination: Path) -> None:
    response = requests.get(url, stream=True)
    response.raise_for_status()

    with destination.open("wb") as file:
        for chunk in response.iter_content(chunk_size=8192):
            file.write(chunk)


def extract_pdf_info(url: str, pdf_name: str):
    temp_file = Path("temp.pdf")
    
    try:
        download_file(url, temp_file)
    except requests.exceptions.RequestException as e:
        raise ValueError(f"Error downloading PDF file: {e}")

    try:
        doc = fitz.open(temp_file)
    except Exception as e:
        raise ValueError(f"Error opening PDF file: {e}")

    try:
        metadata = doc.metadata
    except Exception as e:
        raise ValueError(f"Error extracting metadata from PDF file: {e}")

    extracted_data = {
        "text_data": "",
        "json_data": [],
        "pdf_info": {
            "title": metadata.get("title"),
            "author": metadata.get("author"),
            "subject": metadata.get("subject"),
            "keywords": metadata.get("keywords"),
            "format": metadata.get("format"),
            "trapped": metadata.get("trapped"),
            "creator": metadata.get("creator"),
            "producer": metadata.get("producer"),
            "creationDate": metadata.get("creationDate"),
            "modDate": metadata.get("modDate"),
            "size": str(temp_file.stat().st_size),
            "noOfPages": doc.page_count
        }
    }

    temp_image_dir = tempfile.mkdtemp()
    try:
        # images = {}
        minio_file_manager = get_minio_file_manager()
        for page_num in range(doc.page_count):
            page = doc.load_page(page_num)
            lines = []
            images_info = []
            object_urls = []
            try:
                blocks = page.get_text("dict")["blocks"]
            except Exception as e:
                raise ValueError(f"Error extracting text from page {page_num + 1}: {e}")
            
            try:
                extracted_data["text_data"] += page.get_text("text")
            except Exception as e:
                raise ValueError(f"Error adding text from page {page_num + 1}: {e}")

            line_num = 1
            image_list = page.get_images()
            count = 0
            for img_index, img in enumerate(image_list):
                xref = img[0]
                base_image = doc.extract_image(xref)
                image_bytes = base_image["image"]
                image_filename = f"page_{page_num + 1}_image_{count}.{base_image['ext']}"
                image_path = os.path.join(temp_image_dir, image_filename)
                with open(image_path, "wb") as f:
                    f.write(image_bytes)

                src_path = image_path
                count += 1
                dest_path = f"uploaded_pdf/{pdf_name}/images/{image_filename}"
                try:
                    object_url = minio_file_manager.upload(src_path, dest_path, Settings.BUCKET_NAME)
                    object_urls.append(object_url)
                except Exception as e:
                    raise ValueError(f"Error uploading image to minio: {e}")
            img_index = 0
            for block in blocks:
                if block["type"] == 0:
                    for line in block["lines"]:
                        for span in line["spans"]:
                            json_data = {
                                "line_number": line_num,
                                "text": span["text"],
                                "font": span["font"],
                                "size": span["size"],
                                "flags": span["flags"],
                                "color": span["color"],
                                "origin": span["origin"],
                                "bbox": span["bbox"],
                            }
                            lines.append(json_data)
                        line_num += 1
                elif block["type"] == 1:
                    images_info.append({
                                "image_number": img_index,
                                "image_path": image_path,
                                "ext": block["ext"],
                                "width": block["width"],
                                "height": block["height"],
                                "size": block["size"],
                                "colorspace": block["colorspace"],
                                "bbox": block["bbox"],
                                "number": block["number"],
                                "xres": block["xres"],
                                "yres": block["yres"],
                                "transform": block["transform"],
                                "image_url": object_urls[img_index],
                        })
                    img_index += 1
                    
                    

            extracted_data["json_data"].append({
                "page_number": page_num + 1,
                "lines": lines,
                "images": images_info
            })
    except Exception as e:
        raise ValueError(f"Error extracting PDF info: {e}")
    finally:
        shutil.rmtree(temp_image_dir)
        temp_file.unlink(missing_ok=True)
    doc.close()
    return extracted_data
