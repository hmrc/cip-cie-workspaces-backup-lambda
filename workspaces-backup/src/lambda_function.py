import json
import boto3

secrets = boto3.client("secretsmanager")
s3 = boto3.client("s3")

BUCKET = "workspace-home-backup-test"
SECRET_NAME = "workspace-backup-token"

def lambda_handler(event, context):


    body = json.loads(event["body"])

    action = body.get("action", "backup")

    hostname = body["hostname"]

    print(f"Request received from: {hostname}")

    key = f"{hostname}/home.tar.gz"

    auth = event.get("headers", {}).get(
        "authorization",
        ""
    )

    if not auth.startswith("Bearer "):
        return {
            "statusCode": 401,
            "body": "Missing bearer token"
        }

    supplied_token = auth.replace(
        "Bearer ",
        ""
    )

    secret = secrets.get_secret_value(
        SecretId=SECRET_NAME
    )

    expected_token = json.loads(
        secret["SecretString"]
    )["token"]

    if supplied_token != expected_token:
        return {
            "statusCode": 403,
            "body": "Invalid token"
        }

    if action == "backup":
        operation = "put_object"
        response_key = "upload_url"
    elif action == "restore":
        operation = "get_object"
        response_key = "download_url"
    else:
        return {
            "statusCode": 400,
            "body": json.dumps({"error": "Invalid action"})
        }

    url = generate_presigned_url(key, operation)

    return {
        "statusCode": 200,
        "body": json.dumps({
            response_key: url
        })
    }

    # upload_url = s3.generate_presigned_url(
    #     ClientMethod="put_object",
    #     Params={
    #         "Bucket": BUCKET,
    #         "Key": key
    #     },
    #     ExpiresIn=900
    # )

    # return {
    #     "statusCode": 200,
    #     "body": json.dumps({
    #         "upload_url": upload_url
    #     })
    # }

    # download_url = s3.generate_presigned_url(
    #     ClientMethod="get_object",
    #     Params={
    #         "Bucket": BUCKET,
    #         "Key": key
    #     },
    #     ExpiresIn=900
    # )

    # return {
    #     "statusCode": 200,
    #     "body": json.dumps({
    #         "download_url": download_url
    #     })
    # }

def generate_presigned_url(key, operation):
    return s3.generate_presigned_url(
        ClientMethod=operation,
        Params={
            "Bucket": BUCKET,
            "Key": key
        },
        ExpiresIn=900
    )
