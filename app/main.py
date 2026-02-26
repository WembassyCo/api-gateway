from fastapi import FastAPI, Request, HTTPException
import requests
import os

app = FastAPI(title="Wembassy API Gateway")

UPSTREAM_SERVICES = {
    "linkedin": os.getenv("LINKEDIN_SERVICE", "http://localhost:8000"),
    "mautic": os.getenv("MAUTIC_SERVICE", "http://localhost:8001"),
    "freshbooks": os.getenv("FRESHBOOKS_SERVICE", "http://localhost:8002"),
}

@app.get("/health")
def health():
    return {"status": "healthy", "services": list(UPSTREAM_SERVICES.keys())}

@app.api_route("/proxy/{service}/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_request(service: str, path: str, request: Request):
    if service not in UPSTREAM_SERVICES:
        raise HTTPException(status_code=404, detail="Service not found")
    
    upstream = UPSTREAM_SERVICES[service]
    url = f"{upstream}/{path}"
    
    body = await request.body()
    headers = dict(request.headers)
    
    response = requests.request(
        method=request.method,
        url=url,
        headers=headers,
        data=body,
        timeout=30
    )
    
    return response.json()