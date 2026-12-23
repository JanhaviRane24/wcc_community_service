from rest_framework.response import Response
from rest_framework.views import exception_handler


def success_response(data=None, message=None, status=200):
    body = {"status": "success"}

    if message:
        body["message"] = message

    if data is not None:
        body["data"] = data

    return Response(body, status=status)


def error_response(message=None, errors=None, status=400):
    body = {
        "status": "error",
    }

    #  If message not provided → extract from errors
    if not message and errors:
        try:
            # Get first field error
            first_key = next(iter(errors))
            first_error = errors[first_key]

            if isinstance(first_error, list):
                message = first_error[0]
            elif isinstance(first_error, dict):
                inner_key = next(iter(first_error))
                message = first_error[inner_key][0]
            else:
                message = str(first_error)

        except Exception:
            message = "Something went wrong"

    if message:
        body["message"] = str(message).rstrip(".")

    if errors:
        body["errors"] = errors

    return Response(body, status=status)


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is None:
        return response

    data = response.data

    if isinstance(data, dict):
        if "detail" in data:
            message = str(data["detail"]).rstrip(".")
        else:
            # Handle validation errors
            message = None

            for field_errors in data.values():
                if isinstance(field_errors, list) and field_errors:
                    message = str(field_errors[0]).rstrip(".")
                    break

            if not message:
                message = "Something went wrong"

        response.data = {
            "status": "error",
            "message": message,
        }

    return response
