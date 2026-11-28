import json
import os
import uuid
from datetime import datetime, timezone
import boto3

# Si existe DYNAMODB_ENDPOINT (en local), se conecta a Docker; en AWS usa el servicio nativo
dynamodb = boto3.resource(
    "dynamodb",
    endpoint_url=os.getenv("DYNAMODB_ENDPOINT"),
    region_name=os.getenv("AWS_REGION", "us-east-1")
)
TABLE_NAME = os.getenv("TABLE_NAME", "items-table")

def lambda_handler(event, context):
    headers = {
        "Content-Type": "application/json",
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "POST, OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type"
    }

    try:
        body = json.loads(event.get("body") or "{}")
        title = body.get("title", "").strip()
        priority = body.get("priority", "Medium")

        if not title:
            return {
                "statusCode": 400,
                "headers": headers,
                "body": json.dumps({"error": "El campo 'title' es obligatorio"})
            }

        item = {
            "id": str(uuid.uuid4())[:8],
            "title": title,
            "priority": priority,
            "created_at": datetime.now(timezone.utc).isoformat()
        }

        table = dynamodb.Table(TABLE_NAME)
        table.put_item(Item=item)

        return {
            "statusCode": 201,
            "headers": headers,
            "body": json.dumps({"message": "Item creado", "item": item})
        }

    except Exception as e:
        return {
            "statusCode": 500,
            "headers": headers,
            "body": json.dumps({"error": str(e)})
        }