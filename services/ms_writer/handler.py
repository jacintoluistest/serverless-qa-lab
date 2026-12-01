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


def _extract_item_id(event: dict, body: dict) -> str:
    path_params = event.get("pathParameters") or {}
    query_params = event.get("queryStringParameters") or {}
    raw_id = (
        path_params.get("id")
        or path_params.get("item_id")
        or query_params.get("id")
        or body.get("id")
        or ""
    )
    return str(raw_id).strip()


def lambda_handler(event, context):
    headers = {
        "Content-Type": "application/json",
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "POST, DELETE, OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type"
    }

    http_method = (
        event.get("requestContext", {}).get("http", {}).get("method")
        or event.get("httpMethod")
        or "POST"
    ).upper()

    if http_method == "OPTIONS":
        return {
            "statusCode": 204,
            "headers": headers,
            "body": ""
        }

    try:
        body = json.loads(event.get("body") or "{}")
        table = dynamodb.Table(TABLE_NAME)

        if http_method == "DELETE":
            item_id = _extract_item_id(event, body)
            if not item_id:
                return {
                    "statusCode": 400,
                    "headers": headers,
                    "body": json.dumps({"error": "El parámetro 'id' es obligatorio para borrar"})
                }

            response = table.delete_item(
                Key={"id": item_id},
                ReturnValues="ALL_OLD"
            )

            if "Attributes" not in response:
                return {
                    "statusCode": 404,
                    "headers": headers,
                    "body": json.dumps({"error": f"Item '{item_id}' no encontrado"})
                }

            return {
                "statusCode": 200,
                "headers": headers,
                "body": json.dumps({"message": "Item eliminado", "id": item_id})
            }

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

        table.put_item(Item=item)

        return {
            "statusCode": 201,
            "headers": headers,
            "body": json.dumps({"message": "Item creado", "item": item})
        }

    except json.JSONDecodeError:
        return {
            "statusCode": 400,
            "headers": headers,
            "body": json.dumps({"error": "JSON inválido en el cuerpo de la petición"})
        }
    except Exception as e:
        return {
            "statusCode": 500,
            "headers": headers,
            "body": json.dumps({"error": str(e)})
        }