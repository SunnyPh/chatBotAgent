from langchain_core.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun
import numexpr
import os
import json
import base64
import io
from PIL import Image
import pytz
import datetime

# Initialize search tool
search_tool_instance = DuckDuckGoSearchRun()

@tool
def web_search(query: str) -> str:
    """
    Search the web for information using DuckDuckGo.
    Use this tool when you need current events, facts, or information not in your knowledge base.
    """
    try:
        return search_tool_instance.run(query)
    except Exception as e:
        return f"Error performing search: {str(e)}"

@tool
def calculator(expression: str) -> str:
    """
    Calculate mathematical expressions.
    Input should be a mathematical string like '2 + 2' or '3 * 4'.
    """
    try:
        return str(numexpr.evaluate(expression))
    except Exception as e:
        return f"Error evaluating expression: {str(e)}"

@tool
def read_text_file(file_path: str) -> str:
    """
    Read the content of a text file.
    The file_path must be relative to the project root or safe directory.
    """
    # Security check: prevent directory traversal
    if ".." in file_path or file_path.startswith("/"):
         return "Error: Access denied. Only relative paths in current directory are allowed."
    
    try:
        if not os.path.exists(file_path):
            return f"Error: File '{file_path}' not found."
        
        if not os.path.isfile(file_path):
            return f"Error: Path '{file_path}' is not a file."

        # Check if file is binary by looking for null bytes
        with open(file_path, 'rb') as f:
            chunk = f.read(1024)
            if b'\x00' in chunk:
                return f"Error: File '{file_path}' appears to be a binary file. Only text files are supported."

        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except UnicodeDecodeError:
        return f"Error: File '{file_path}' is not a valid UTF-8 text file."
    except Exception as e:
        return f"Error reading file: {str(e)}"

@tool
def list_dir(directory: str) -> str:
    """
    List all files and directories (including hidden ones) in the given directory
    and its immediate subdirectories (depth = 1).
    
    Args:
        directory (str): Relative path to the directory to scan.
    
    Returns:
        str: A JSON formatted string listing all items found, or an error message.
    """
    # Security check: prevent directory traversal
    if ".." in directory or directory.startswith("/"):
        return json.dumps({"error": "Access denied. Only relative paths in current directory are allowed."})

    try:
        if not os.path.exists(directory):
            return json.dumps({"error": f"Directory '{directory}' not found."})

        result = []
        # Walk only one level deep: current directory and its direct subdirectories
        for root, dirs, files in os.walk(directory):
            # Calculate current depth relative to the starting directory
            depth = root[len(directory):].count(os.sep)
            if depth > 1:
                # Skip deeper levels
                continue

            dir_entry = {
                "path": root,
                "directories": sorted(dirs),
                "files": sorted(files)
            }
            result.append(dir_entry)

        if not result:
            return json.dumps({"message": f"Directory '{directory}' is empty."})

        return json.dumps(result, indent=2)

    except Exception as e:
        return json.dumps({"error": f"Error listing files: {str(e)}"})
    

@tool
def write_file(file_path: str, content: str) -> str:
    """
    Write content to a file.
    If the file exists, it will be overwritten.
    """
    # Security check
    if ".." in file_path or file_path.startswith("/"):
         return "Error: Access denied. Only relative paths in current directory are allowed."
    
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return f"Successfully wrote to {file_path}"
    except Exception as e:
        return f"Error writing file: {str(e)}"

@tool
def read_image(file_path: str) -> str: # 暂时不用，还需要适配多模态LLM的工具调用，可能得重写_call()
    """
    Read an image file, encode it to Base64, and return it in a format suitable for LLM APIs.
    
    Features:
    - Supports common image formats (JPEG, PNG, GIF, BMP, WEBP).
    - Checks file existence and validity.
    - Compresses images larger than 5MB.
    - Returns a JSON string with "type": "image_url" and the data URL.
    
    Args:
        file_path (str): Relative path to the image file.
        
    Returns:
        str: JSON formatted string containing the image data URL, or an error message.
    """
    # Security check: prevent directory traversal
    if ".." in file_path or file_path.startswith("/"):
         return json.dumps({"error": "Access denied. Only relative paths in current directory are allowed."})
    
    try:
        if not os.path.exists(file_path):
            return json.dumps({"error": f"File '{file_path}' not found."})
        
        if not os.path.isfile(file_path):
            return json.dumps({"error": f"Path '{file_path}' is not a file."})

        try:
            with Image.open(file_path) as img:
                img_format = img.format
                if not img_format:
                    img_format = "JPEG" # Default to JPEG if format is unknown
                
                # Check for supported formats (basic check)
                supported_formats = ["JPEG", "PNG", "GIF", "BMP", "WEBP", "TIFF"]
                if img_format.upper() not in supported_formats:
                     return json.dumps({"error": f"Unsupported image format: {img_format}"})

                # Convert to RGB if necessary (e.g. for JPEG saving)
                if img.mode in ('RGBA', 'P') and img_format.upper() == 'JPEG':
                    img = img.convert('RGB')

                # Function to get byte size
                def get_img_bytes(image, format):
                    img_byte_arr = io.BytesIO()
                    image.save(img_byte_arr, format=format)
                    return img_byte_arr.getvalue()

                img_data = get_img_bytes(img, img_format)
                
                # Compression logic if > 5MB
                MAX_SIZE = 5 * 1024 * 1024
                quality = 95
                while len(img_data) > MAX_SIZE:
                    if quality < 10:
                        # If quality is too low, try resizing
                        width, height = img.size
                        img = img.resize((int(width * 0.8), int(height * 0.8)), Image.Resampling.LANCZOS)
                        quality = 85 # Reset quality for resized image
                    else:
                        quality -= 10
                    
                    # For formats that support quality (JPEG, WEBP)
                    if img_format.upper() in ["JPEG", "WEBP"]:
                        img_byte_arr = io.BytesIO()
                        img.save(img_byte_arr, format=img_format, quality=quality)
                        img_data = img_byte_arr.getvalue()
                    else:
                        # PNG/GIF/BMP don't support quality param effectively the same way
                        # So we rely on resizing
                         width, height = img.size
                         img = img.resize((int(width * 0.8), int(height * 0.8)), Image.Resampling.LANCZOS)
                         img_data = get_img_bytes(img, img_format)

                # Encode to Base64
                base64_encoded = base64.b64encode(img_data).decode('utf-8')
                mime_type = f"image/{img_format.lower()}"
                
                # Encapsulate in LLM API format
                result = {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:{mime_type};base64,{base64_encoded}"
                    }
                }
                return json.dumps(result)

        except Exception as e:
             return json.dumps({"error": f"Error processing image: {str(e)}"})

    except Exception as e:
        return json.dumps({"error": f"Unexpected error: {str(e)}"})

@tool
def get_time() -> str:
    """
    Get the current date and time in East 8th zone (Asia/Shanghai) and return a JSON string containing year, month, day, hour, minute, second.
    
    """
    tz = pytz.timezone('Asia/Shanghai')
    now = datetime.datetime.now(tz)
    result = {
        "year": now.year,
        "month": now.month,
        "day": now.day,
        "hour": now.hour,
        "minute": now.minute,
        "second": now.second
    }
    return json.dumps(result, ensure_ascii=False)

def get_tools():
    return [web_search, calculator, read_text_file, write_file, list_dir, get_time]
