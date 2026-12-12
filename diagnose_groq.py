"""Test the same provider request as CareerLint, with synthetic data only."""
from getpass import getpass
from gateway import provider_call, ProviderFailure

if __name__ == '__main__':
    key = getpass('Enter your Groq API key (hidden): ').strip()
    if not key.startswith('gsk_') or len(key)<20:
        print('Invalid key format. Paste the complete key from Groq Console.')
        raise SystemExit(1)
    try:
        text, tokens = provider_call('https://api.groq.com/openai/v1', key,
            'openai/gpt-oss-20b', 'Write one short factual career summary. Plain text only.',
            {'resume':'Example candidate with Python programming experience.'})
        print('PASS: Groq returned visible generated text.')
        print(text)
        print('Provider-reported tokens:', tokens)
    except ProviderFailure as e:
        print('FAIL:', e.message)
        raise SystemExit(1)
    except Exception:
        print('FAIL: Unexpected provider response or network error. No sensitive details printed.')
        raise SystemExit(1)
