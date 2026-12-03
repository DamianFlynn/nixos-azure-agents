"""Non-secret IMDS preflight; never prints response bodies, URLs or access tokens.
No ARM Reader role is required: DCR discovery remains native AMCS's job.
"""
import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request


def check(client_id, opener=None):
    opener = opener or urllib.request.build_opener(urllib.request.ProxyHandler({}))
    params = {'api-version': '2018-02-01', 'resource': 'https://monitor.azure.com/'}
    if client_id:
        params['client_id'] = client_id
    request = urllib.request.Request('http://169.254.169.254/metadata/identity/oauth2/token?' + urllib.parse.urlencode(params), headers={'Metadata': 'true'})
    try:
        with opener.open(request, timeout=5) as response:
            data = json.load(response)
        if not isinstance(data, dict) or not isinstance(data.get('access_token'), str) or not data['access_token']:
            return 'AMA prerequisite: IMDS did not return an identity token; check the selected assigned identity'
    except urllib.error.HTTPError as error:
        return f'AMA prerequisite: selected identity unavailable from IMDS (HTTP {error.code}); check VM identity assignment and selector'
    except (OSError, ValueError, TimeoutError):
        return 'AMA prerequisite: IMDS unavailable; Azure VM metadata/network access is required'
    return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--client-id', default='')
    args = parser.parse_args()
    error = check(args.client_id)
    if error:
        print(error, file=sys.stderr)
        return 78
    print('AMA prerequisite: assigned identity token available (token not logged)')
    return 0

if __name__ == '__main__':
    sys.exit(main())
