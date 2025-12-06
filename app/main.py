from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Dict, Any
import tempfile
import os
from pathlib import Path
from app.parse_resume import resume_parser
# ============================================================================
# FASTAPI APP INITIALIZATION
# ============================================================================
app = FastAPI(
    title="CV Parser API",
    description="AI-powered CV parsing and scoring system",
    version="1.0.0"
)
# ============================================================================
# CORS MIDDLEWARE (Allow frontend to access API)
# ============================================================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change to specific domain in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# ============================================================================
# RESPONSE MODELS
# ============================================================================
class CVParseResponse(BaseModel):
    """Response model for CV parsing"""
    success: bool
    message: str
    data: Dict[str, Any] = None
    score: Dict[str, Any] = None
    error: str = None
# ============================================================================
# HEALTH CHECK ENDPOINT
# ============================================================================
@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "online",
        "service": "CV Parser API",
        "version": "1.0.0"
    }
@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "endpoints": {
            "parse": "/api/parse-cv",
            "health": "/health"
        }
    }
# ============================================================================
# CV PARSING ENDPOINT
# ============================================================================
@app.post("/api/parse-cv", response_model=CVParseResponse)
async def parse_cv(
    file: UploadFile = File(..., description="CV file (PDF, DOCX, TXT)")
):
    # Validate file type
    allowed_extensions = {".pdf", ".docx", ".txt"}
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {', '.join(allowed_extensions)}"
        )
    # Create temporary file to store upload
    temp_file = None
    try:
        # Create temp file with original extension
        with tempfile.NamedTemporaryFile(
            delete=False, 
            suffix=file_ext,
            prefix="cv_"
        ) as temp_file:
            # Write uploaded content to temp file
            content = await file.read()
            temp_file.write(content)
            temp_file_path = temp_file.name
        
        # Process CV
        print(f"Processing CV: {file.filename}")
        extracted_data, cv_score = resume_parser(temp_file_path)
        
        # Return response
        return CVParseResponse(
            success=True,
            message=f"Successfully parsed {file.filename}",
            data=extracted_data,
            score=cv_score
        )
    
    except Exception as e:
        print(f"Error processing CV: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return CVParseResponse(
            success=False,
            message="Failed to parse CV",
            error=str(e)
        )
    
    finally:
        # Clean up temp file
        if temp_file and os.path.exists(temp_file_path):
            try:
                os.unlink(temp_file_path)
            except Exception as e:
                print(f"Warning: Could not delete temp file: {e}")

# ============================================================================
# BATCH PROCESSING ENDPOINT (Optional)
# ============================================================================
@app.post("/api/parse-cv-batch")
async def parse_cv_batch(
    files: list[UploadFile] = File(..., description="Multiple CV files")
):
    
    if len(files) > 5:
        raise HTTPException(
            status_code=400,
            detail="Maximum 10 files allowed per batch"
        )
    results = []
    for file in files:
        # Validate file type
        allowed_extensions = {".pdf", ".docx", ".txt"}
        file_ext = Path(file.filename).suffix.lower()
        
        if file_ext not in allowed_extensions:
            results.append({
                "filename": file.filename,
                "success": False,
                "error": "Invalid file type"
            })
            continue
        
        temp_file = None
        try:
            # Create temp file
            with tempfile.NamedTemporaryFile(
                delete=False, 
                suffix=file_ext,
                prefix="cv_"
            ) as temp_file:
                content = await file.read()
                temp_file.write(content)
                temp_file_path = temp_file.name
            
            # Process CV
            extracted_data, cv_score = resume_parser(temp_file_path)
            
            results.append({
                "filename": file.filename,
                "success": True,
                "data": extracted_data,
                "score": cv_score
            })
        
        except Exception as e:
            results.append({
                "filename": file.filename,
                "success": False,
                "error": str(e)
            })
        
        finally:
            if temp_file and os.path.exists(temp_file_path):
                try:
                    os.unlink(temp_file_path)
                except:
                    pass
    
    return {"results": results, "total": len(files), "processed": len(results)}

# ============================================================================
# ERROR HANDLERS
# ============================================================================
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "message": exc.detail,
            "error": exc.detail
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "Internal server error",
            "error": str(exc)
        }
    )