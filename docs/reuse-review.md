# Review record

## Typical voltage response

The task is to compare two short windows of synthetic microvolt readings.
A single spike should have limited influence. The reported quantity is the
difference of window medians, not a paired median or a significance test.

- [CPython 3.12.8 statistics.median](https://github.com/python/cpython/blob/v3.12.8/Lib/statistics.py)
  (PSF license) handles odd and even samples and ships with the interpreter.
  The [statistics documentation](https://docs.python.org/3.12/library/statistics.html)
  warns about NaNs. Reject empty or nonfinite windows before estimating.
- [NumPy 2.4.6 median](https://numpy.org/doc/2.4/reference/generated/numpy.median.html)
  (BSD-3-Clause) adds array and axis handling. It is appropriate for existing
  array workflows. This small sequence example needs neither arrays nor another
  runtime dependency. Both choices have maintained upstream documentation.

[Pipeline](../examples/response.py) calls the [typed module](../examples/voltage.py).
Baseline [2, 4, 6] has median 4. Stimulus [7, 8, 500] has median 8. The command
returned +4 microvolts. [Tests](../tests/test_response.py) passed for the spike,
a negative even-window response, empty input, infinity and NaN. Inputs must
already use the same units. Reviewers should decide if a median represents the
scientific question and whether the windows are comparable.

## Desktop authentication and membership refresh

The existing browser cookie is HTTP-only. Engram's manual token client cannot
refresh a desktop session. The [Supabase PKCE flow](https://supabase.com/docs/guides/auth/sessions/pkce-flow)
and [supabase-auth 2.34.3](https://pypi.org/project/supabase-auth/2.34.3/)
provide a verifier, exchange, refresh and user validation. Context7 and local
SDK inspection confirmed the exchange API. We chose the Auth package over
the full SDK because only one filtered REST read is needed.

[HTTPX 0.28.1](https://pypi.org/project/httpx/0.28.1/) already backs the SDK.
[Keyring 25.7.0](https://pypi.org/project/keyring/25.7.0/) uses Windows Vault
with machine-local persistence. [Filelock 4.7.0](https://pypi.org/project/filelock/4.7.0/)
serializes refresh across CLI and tray. These packages use MIT licenses except
HTTPX (BSD-3-Clause). The adapter handles the loopback callback, checks GitHub
identity, and replaces a complete membership snapshot transactionally. A
replication service would exceed the existing read-only grants.

[Local tests](../tests/test_cloud.py) exercise the SDK with synthetic HTTP
responses and a substitute vault. The tests check PKCE, refresh, membership
filtering, missing sessions, rejected identities and local logout. They do not
prove hosted account isolation or access revocation. Cached IDs never grant
access. No write queue or shared knowledge publication is enabled.
