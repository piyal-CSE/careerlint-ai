"""Bounded, single-instance public portfolio demo. No accounts or AI calls."""
import asyncio
import time
from collections import Counter
from urllib.parse import urlsplit
from starlette.responses import JSONResponse
from gateway import mode, env, hosted_ai_available

READ = {'/', '/api/templates', '/api/account', '/healthz', '/docs', '/openapi.json', '/redoc', '/docs/oauth2-redirect'}
WRITE = {'/api/analyse', '/api/parse', '/api/export/pdf', '/api/export/docx', '/api/export/txt', '/api/github'}

def hosted_origin():
    import os
    return (env('ORIGIN') or os.getenv('RENDER_EXTERNAL_URL', '')).rstrip('/')

class HostedGuard:
    def __init__(self, app):
        self.app = app
        self.minute = -1
        self.counts = Counter()
        self.active = 0

    async def __call__(self, scope, receive, send):
        if scope['type'] != 'http' or mode() != 'hosted':
            return await self.app(scope, receive, send)
        async def reject(code, message):
            return await JSONResponse({'detail': message}, status_code=code,
                headers={'Cache-Control':'no-store', 'X-Content-Type-Options':'nosniff', **({'Retry-After':'60'} if code==429 else {})})(scope, receive, send)
        path, method = scope['path'], scope['method']
        if path == '/healthz' and method == 'GET':
            return await self.app(scope, receive, send)
        headers = dict(scope['headers'])
        origin = hosted_origin()
        target = urlsplit(origin)
        if target.scheme != 'https' or not target.hostname or target.path or target.query or target.fragment or target.username or target.password:
            return await reject(503, 'Hosted demo requires a valid HTTPS origin.')
        if headers.get(b'host',b'').decode('latin1').lower() != target.netloc.lower():
            return await reject(403, 'Unrecognised host.')
        if method in ('GET','HEAD') and (path in READ or (not path.startswith('/api/') and not path.startswith('/api'))):
            return await self.app(scope, receive, send)
        if method != 'POST' or (path not in WRITE and not (path=='/api/ai' and hosted_ai_available())):
            return await reject(403, 'This operation is disabled in the public demo.')
        if (path=='/api/ai' and headers.get(b'origin',b'').decode('latin1')!=origin) or headers.get(b'origin',b'').decode('latin1') not in ('',origin) or headers.get(b'sec-fetch-site') == b'cross-site':
            return await reject(403, 'Cross-origin request denied.')
        limit = 8_100_000 if path == '/api/parse' else 256_000
        try:
            declared = int(headers.get(b'content-length',b'0'))
            if declared < 0: raise ValueError()
        except ValueError:
            return await reject(400, 'Invalid Content-Length.')
        if declared > limit:
            return await reject(413, 'Request too large.')
        # One event loop, no awaits between check and reservation. Global cap also
        # protects against spoofed or rotating IP addresses. No user-controlled headers.
        minute = int(time.monotonic()) // 60
        if minute != self.minute:
            self.minute = minute
            self.counts.clear()
        ip = (scope.get('client') or ('unknown',0))[0]
        if self.counts['global'] >= 60 or self.counts[('ip',ip)] >= 15 or self.active >= 2:
            return await reject(429, 'Demo busy or rate limit reached. Try again shortly.')
        self.counts['global'] += 1
        self.counts[('ip',ip)] += 1
        self.active += 1
        try:
            body = bytearray()
            async def collect():
                while True:
                    msg = await receive()
                    if msg['type'] == 'http.disconnect': return False
                    chunk = msg.get('body',b'')
                    if len(body)+len(chunk)>limit: raise OverflowError()
                    body.extend(chunk)
                    if not msg.get('more_body',False): return True
            try:
                if not await asyncio.wait_for(collect(),timeout=15): return
            except OverflowError:
                return await reject(413, 'Request too large.')
            except asyncio.TimeoutError:
                return await reject(408, 'Upload timed out.')
            delivered = False
            async def replay():
                nonlocal delivered
                if not delivered:
                    delivered = True
                    return {'type':'http.request','body':bytes(body),'more_body':False}
                return await receive()
            await self.app(scope,replay,send)
        finally:
            self.active -= 1
