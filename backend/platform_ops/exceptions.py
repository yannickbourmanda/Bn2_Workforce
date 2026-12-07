from rest_framework.views import exception_handler


def _format_detail(value):
    if isinstance(value, dict):
        return " ".join(f"{key}: {_format_detail(item)}" for key, item in value.items())
    if isinstance(value, (list, tuple)):
        return " ".join(_format_detail(item) for item in value)
    return str(value)


def api_exception_handler(exc, context):
    """Return a consistent error envelope for API clients."""
    response = exception_handler(exc, context)
    if response is None:
        return response
    detail = response.data
    if isinstance(detail, dict) and "detail" in detail:
        message = _format_detail(detail["detail"])
        errors = None
    else:
        message = "The request could not be processed."
        errors = detail
    response.data = {"message": message, "errors": errors}
    return response
