import os
import json
import boto3
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

# Configurar variables de entorno antes de importar los handlers
os.environ["DYNAMODB_ENDPOINT"] = "http://localhost:8000"
os.environ["AWS_ACCESS_KEY_ID"] = "local"
os.environ["AWS_SECRET_ACCESS_KEY"] = "local"
os.environ["AWS_REGION"] = "us-east-1"
os.environ["TABLE_NAME"] = "items-table"

from services.ms_writer.handler import lambda_handler as writer_handler
from services.ms_reader.handler import lambda_handler as reader_handler

app = FastAPI(title="Local API Gateway Emulator")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def init_local_db():
    dynamodb = boto3.resource(
        "dynamodb",
        endpoint_url=os.getenv("DYNAMODB_ENDPOINT", "http://localhost:8000"),
        region_name=os.getenv("AWS_REGION", "us-east-1"),
    )
    existing_tables = [t.name for t in dynamodb.tables.all()]
    if "items-table" not in existing_tables:
        dynamodb.create_table(
            TableName="items-table",
            KeySchema=[{"AttributeName": "id", "KeyType": "HASH"}],
            AttributeDefinitions=[{"AttributeName": "id", "AttributeType": "S"}],
            BillingMode="PAY_PER_REQUEST",
        )
        print("✅ Tabla local 'items-table' creada en DynamoDB Local.")


@app.post("/items")
async def post_item(request: Request):
    body_bytes = await request.body()
    event = {
        "httpMethod": "POST",
        "requestContext": {"http": {"method": "POST"}},
        "body": body_bytes.decode("utf-8"),
    }
    res = writer_handler(event, None)
    return JSONResponse(status_code=res["statusCode"], content=json.loads(res["body"]))


@app.delete("/items/{item_id}")
def delete_item(item_id: str):
    event = {
        "httpMethod": "DELETE",
        "requestContext": {"http": {"method": "DELETE"}},
        "pathParameters": {"id": item_id},
        "body": "{}",
    }
    res = writer_handler(event, None)
    body = json.loads(res["body"]) if res.get("body") else {}
    return JSONResponse(status_code=res["statusCode"], content=body)


@app.get("/items")
def get_items():
    res = reader_handler({}, None)
    return JSONResponse(status_code=res["statusCode"], content=json.loads(res["body"]))


# Servir el frontend estático en http://localhost:8080/
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")