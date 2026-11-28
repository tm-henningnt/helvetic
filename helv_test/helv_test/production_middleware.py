from django.conf import settings
from django.http import HttpResponseNotFound


class AriaHostMiddleware:
    device_paths = frozenset(('/scale/register', '/scale/upload', '/scale/validate'))

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # The browser and Aria never share an origin, even through the same proxy.
        device_host = request.get_host().split(':', 1)[0].lower().rstrip('.') in settings.ARIA_HOSTS
        if device_host != (request.path_info in self.device_paths):
            return HttpResponseNotFound()
        response = self.get_response(request)
        if device_host:
            response['Cache-Control'] = 'no-store'
        return response
