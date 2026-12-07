import time

from fastapi import APIRouter, Query, Request, File, UploadFile, HTTPException

from models.response import SearchResponse, SuggestionResponse, MatchSkillsRequest, MatchSkillsResponse, ResumeAnalysisResponse
from services.suggestions import get_suggestions
from services.scraper import scrape_all
from services.match import match_user_skills, extract_skills_from_text, calculate_comprehensive_match
from services.parser import extract_text_from_file
from services.analyzer import analyze_resume_text

router = APIRouter()


@router.get("/suggestions", response_model=SuggestionResponse)
async def suggestions(
    q: str = Query("", min_length=0),
    locale: str = Query("en"),
):
    return SuggestionResponse(suggestions=get_suggestions(q, locale=locale))


@router.get("/search", response_model=SearchResponse)
async def search(
    request: Request,
    query: str = Query(..., min_length=1),
    location: str | None = Query(None),
    remote_only: bool = Query(False),
    date_filter: str | None = Query(None),
    page: int = Query(1, ge=1),
    skills: str | None = Query(None),
):
    client = request.app.state.http_client
    start = time.perf_counter()

    results = await scrape_all(
        client=client,
        query=query,
        location=location,
        remote_only=remote_only,
        date_filter=date_filter,
    )

    # Perform skill matching if user skills are provided
    if skills:
        skills_list = [s.strip() for s in skills.split(",") if s.strip()]
        for job in results:
            match_res = match_user_skills(
                user_skills=skills_list,
                job_title=job.title,
                job_description=job.description,
            )
            job.match_score = match_res["match_score"]
            job.matching_skills = match_res["matching_skills"]
            job.missing_skills = match_res["missing_skills"]

        # Sort dynamically: highest match score first, then newest first
        from services.scraper import _parse_date
        results.sort(key=lambda r: (r.match_score or 0, _parse_date(r.date_posted)), reverse=True)

    duration_ms = (time.perf_counter() - start) * 1000

    # Paginate
    per_page = 50
    offset = (page - 1) * per_page
    page_results = results[offset : offset + per_page]

    return SearchResponse(
        results=page_results,
        total=len(results),
        query=query,
        duration_ms=round(duration_ms, 1),
    )


@router.post("/match-skills", response_model=MatchSkillsResponse)
async def match_skills(payload: MatchSkillsRequest):
    job_text = f"{payload.title}\n{payload.description}"
    required = extract_skills_from_text(job_text)
    
    user_profile = {
        "technical_skills": payload.technical_skills,
        "work_skills": payload.work_skills,
        "resume_skills": payload.resume_skills
    }
    
    result = calculate_comprehensive_match(user_profile, required)
    return MatchSkillsResponse(**result)


@router.post("/parse-resume")
async def parse_resume(file: UploadFile = File(...)):
    try:
        file_bytes = await file.read()
        extracted_text = extract_text_from_file(file_bytes, file.filename)
        skills = extract_skills_from_text(extracted_text)
        return {"skills": sorted(list(skills))}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/analyze-resume", response_model=ResumeAnalysisResponse)
async def analyze_resume(file: UploadFile = File(...)):
    try:
        file_bytes = await file.read()
        extracted_text = extract_text_from_file(file_bytes, file.filename)
        if not extracted_text.strip():
            raise HTTPException(status_code=400, detail="The uploaded resume contains no readable text.")
        
        analysis = await analyze_resume_text(extracted_text, file.filename)
        return analysis
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


