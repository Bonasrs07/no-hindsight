"""The Cloudflare side. All it does is pass the question on to api.py."""

import json
from urllib.parse import parse_qsl, urlsplit

from workers import Response, WorkerEntrypoint

import api


class Default(WorkerEntrypoint):
    async def fetch(self, request):
        url = urlsplit(request.url)
        if url.path != "/api/simulate":
            return answer({"error": "There is nothing here"}, 404)
        try:
            # The same question always has the same answer, so browsers may keep it.
            return answer(api.simulate(dict(parse_qsl(url.query))), 200, "public, max-age=86400")
        except ValueError as error:
            return answer({"error": str(error)}, 400)


def answer(data, status, keep="no-store"):
    headers = {"Content-Type": "application/json", "Cache-Control": keep}
    return Response(json.dumps(data), status=status, headers=headers)
