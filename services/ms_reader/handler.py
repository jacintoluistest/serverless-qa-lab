import json
import os
import boto3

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
        "Access-Control-Allow-Methods": "GET, OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type"
    }

    try:
        table = dynamodb.Table(TABLE_NAME)
        response = table.scan()
        items = response.get("Items", [])
        # Ordenar por fecha de creación descendente
        items.sort(key=lambda x: x.get("created_at", ""), reverse=True)

        return {
            "statusCode": 200,
            "headers": headers,
            "body": json.dumps({"items": items})
        }

    except Exception as e:
        return {
            "statusCode": 500,
            "headers": headers,
            "body": json.dumps({"error": str(e)})
        }