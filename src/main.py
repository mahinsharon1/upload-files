
from fastapi import FastAPI, File, UploadFile, HTTPException
from pathlib import Path
from uuid import uuid4

app = FastAPI()

# Folder where uploaded files will be saved
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="No filename provided."
        )

    # Generate a unique filename to avoid overwriting files
    file_extension = Path(file.filename).suffix
    saved_filename = f"{uuid4().hex}{file_extension}"
    file_path = UPLOAD_DIR / saved_filename

    try:
        # Save the uploaded file to disk
        with file_path.open("wb") as buffer:
            while chunk := await file.read(1024 * 1024):
                buffer.write(chunk)

    except OSError:
        raise HTTPException(
            status_code=500,
            detail="Could not save the uploaded file."
        )

    finally:
        await file.close()

    return {
        "message": "File uploaded successfully.",
        "original_filename": file.filename,
        "saved_filename": saved_filename,
        "content_type": file.content_type,
        "file_size": file_path.stat().st_size
    }
