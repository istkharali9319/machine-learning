def flash(request, message: str, category: str = "success"):
    flashes = request.session.get("flashes", [])
    flashes.append({
        "message": message,
        "category": category
    })
    request.session["flashes"] = flashes


def get_flashes(request):
    return request.session.pop("flashes", [])

def set_errors(request, errors: list):
    request.session["errors"] = errors


def get_errors(request):
    return request.session.pop("errors", [])