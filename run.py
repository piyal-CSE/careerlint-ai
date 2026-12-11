"""Local launcher. Optional .env is loaded with real environment variables taking precedence."""
import argparse
import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent

def main():
    parser = argparse.ArgumentParser(description='Start CareerLint on your computer')
    parser.add_argument('--port', type=int, default=8000)
    parser.add_argument('--mode', choices=['demo', 'development', 'production'])
    parser.add_argument('--host', default='127.0.0.1', choices=['127.0.0.1','localhost','0.0.0.0'])
    args = parser.parse_args()
    os.chdir(ROOT)
    load_dotenv(ROOT / '.env', override=False)
    if args.mode:
        os.environ['CAREERLINT_MODE'] = args.mode
    from gateway import mode, env
    active = mode()
    if active == 'production':
        required = ('ORIGIN','REDIS_URL','SMTP_HOST','SMTP_FROM','SMTP_USER','SMTP_PASSWORD','TURNSTILE_SITEKEY','TURNSTILE_SECRET','TURNSTILE_HOSTNAME','ADMIN_EMAIL')
        missing = [k for k in required if not env(k)]
        if missing: parser.error('Production configuration missing: ' + ', '.join('CAREERLINT_'+k for k in missing))
        if not env('ORIGIN').startswith('https://'): parser.error('Production origin must use HTTPS.')
    print(f'CareerLint v0.4 | {active} mode | http://127.0.0.1:{args.port}', flush=True)
    if active != 'production': print('Local use only. No account, SMTP or Redis required for core features.', flush=True)
    import uvicorn
    uvicorn.run('app:app', host=args.host, port=args.port)

if __name__ == '__main__':
    main()
