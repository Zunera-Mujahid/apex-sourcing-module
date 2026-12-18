
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.rank_api import router
from backend.apify_source import router as apify_router
app = FastAPI(
    title="APEX Candidate Ranking API",
    description="CV and Job Description Matching System",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
app.include_router(apify_router)

@app.get("/")
def home():
    return {
        "message": "APEX Backend is running",
        "status": "success"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}

from fastapi.openapi.utils import get_openapi


def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )

    request_schema = openapi_schema["components"]["schemas"].get(
        "Body_rank_api_rank_post", {}
    )

    cvs_schema = request_schema.get("properties", {}).get("cvs", {})
    cvs_schema.get("items", {})["format"] = "binary"

    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi
