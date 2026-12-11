# Individual evidence and cleanup

The scan commands store live work under `evidence/live`. Git ignores that directory to reduce accidental sharing. Keep your own redacted copy of the three worksheets where you can submit it as instructed by your lecturer. If you commit selected evidence, copy only reviewed files to a new tracked folder and check the diff.

| Observation | What to keep |
|---|---|
| Image and scanner | ID or digest, architecture, size, scanner and database version, settings, time, file names |
| Runtime | UID/GID, restricted mounts and resources, one port binding and status |
| Browser | Private visibility, HTTPS and cookie attribute names, permitted/denied outcomes |
| Persistence | New container ID and visible fictional note after recreation |
| Evaluation | ASVS version and evidence pointers, residual risks, scoped decision |

Avoid recording secrets, cookie/header values, tokens, full inspect output or private note contents. Do not stage the key file, database, downloaded scanner cache or unredacted evidence. A fallback report belongs in your evidence with its date and provenance.

Check `docker ps -a`, stop your application container and remove the stopped container if you wish. Keep the named volume and `.lab/keys.env` to reproduce your lab results. Volume deletion irreversibly deletes the lab data in that volume. Stop the Codespace when finished to manage quota.
