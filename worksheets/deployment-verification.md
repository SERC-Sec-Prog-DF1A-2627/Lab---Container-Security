# Private deployment verification

Student reference ________  Date/time ________  Scope ________  Image ID ________

Enter **Pass**, **Fail**, **Partial** or **Not verified** with direct evidence. Record flags and status codes. Keep URLs that reveal private identifiers, secrets, cookie values, full container environment and tokens out of screenshots and shared logs.

| Check | Expected observation | Actual evidence and result |
|---|---|---|
| Forwarded ingress | Only app port forwarded for this exercise, visibility Private |  |
| Loopback publication | One host mapping, 127.0.0.1:8000 |  |
| Browser TLS | Private browser endpoint uses HTTPS |  |
| Runtime identity | UID and GID 10001 |  |
| Capability and privilege | Zero effective capabilities, no-new-privileges, no privileged workload or daemon socket |  |
| Filesystems | Source write denied, writable named SQLite volume and tmpfs scratch |  |
| Limits | Configured CPU, memory and PID bounds recorded |  |
| Service entry point | Gunicorn startup and expected health response, Flask debug off |  |
| Secret injection | External key file stays out of Git, context and image history |  |
| Session | Secure, HttpOnly and SameSite observed by the browser |  |
| Forms | Legitimate HTTPS POST works, missing/invalid token denied |  |
| Ownership | Owner can access, other fictional account denied |  |
| Persistence | New container ID, original volume and note still readable |  |
| Safe finish | Lab workload stopped, original data retained |  |

**Unexpected result, correction and repeat observation** ________
