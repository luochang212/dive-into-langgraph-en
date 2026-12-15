Sync the project environment:

```bash
uv sync
```

Write the configuration and start `supervisord` to keep background tasks running. Note: `directory=..` in the configuration is resolved relative to the launch directory of `supervisord`, so you must enter `mcp_server/` first; otherwise the MCP services fail to start because the modules cannot be found:

```bash
cd mcp_server
uv run supervisord -c ./mcp_supervisor.conf
```

Check whether the ports are serving normally:

```bash
lsof -i :8000
lsof -i :8001
```

Terminate background tasks:

```bash
uv run supervisorctl -c ./mcp_supervisor.conf shutdown
```
