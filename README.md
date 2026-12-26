# Week 4 Assignment — RAG & Model Context Protocol (MCP)

Repository: `week4-assignment-clv`

This project covers two exercises:
- **Exercise 2 (Local + Claude Desktop):** Custom MCP server (`server.py`) exposing `organize_folder`, which categorizes files by filename and extension only (without reading file contents) and supports a `dry_run` preview mode.

---

## Repository Structure

```text
week4-assignment-clv/
├── .venv/              # Local Python virtual environment (gitignored)
├── README.md
├── server.py           # Local MCP server (folder-organizer)
```

---

## Exercise 2: MCP Server (`folder-organizer`) & Claude Desktop

### 1. Environment Setup (PowerShell)

Open a terminal in `C:\Users\Carlos\Documents\GitHub\week4-assignment-clv`:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

> **Command Prompt alternative:** `.venv\Scripts\activate.bat`

### 2. Install MCP Dependency (Match Your Server API)

- **Option A — `FastMCP` (v1 API, `mcp<2`):** Use if `server.py` imports `from mcp.server.fastmcp import FastMCP`.

  ```powershell
  pip install "mcp<2"
  ```

- **Option B — `MCPServer` (v2 API, `mcp` 2.x):** Use if `server.py` imports `from mcp.server.mcpserver import MCPServer`.

  ```powershell
  pip install "mcp[cli]"
  ```

Verify the virtual environment Python path (needed for Claude Desktop):

```powershell
python -c "import sys; print(sys.executable)"
```

### 3. Register in Claude Desktop

1. Open `%APPDATA%\Claude\claude_desktop_config.json` (or in Claude Desktop: **Settings -> Developer -> Edit Config**).
2. Add the `folder-organizer` server entry using escaped backslashes:

   ```json
   {
     "mcpServers": {
       "folder-organizer": {
         "command": "C:\\Users\\Carlos\\Documents\\GitHub\\week4-assignment-clv\\.venv\\Scripts\\python.exe",
         "args": [
           "C:\\Users\\Carlos\\Documents\\GitHub\\week4-assignment-clv\\server.py"
         ]
       }
     }
   }
   ```

3. **Completely quit and restart Claude Desktop** (quit from the Windows system tray, then reopen) so the MCP server reconnects.

### 4. Run the Experiment in Claude Desktop

Create a scratch test folder with sample files of mixed extensions (for example, `.pdf`, `.txt`, `.xlsx`, `.png`, `.py`).

1. **Dry-run preview (no files moved):**
   > Use `organize_folder` with `dry_run=True` to preview how you would organize `<path-to-test-folder>`.
2. **Execute organization:**
   > Now run `organize_folder` on `<path-to-test-folder>` with `dry_run=False`.

Verify the returned JSON summary (`folder`, `dry_run`, `total_files`, `categories`) and confirm files were moved into category subfolders without reading their contents.

---

## Troubleshooting

- **`ModuleNotFoundError: No module named 'mcp.server.fastmcp'` (mcp 2.x error):** Your `.venv` has `mcp` 2.x while `server.py` uses the v1 `FastMCP` import. Either run `pip install "mcp<2"` or update `server.py` to use `MCPServer` from `mcp.server.mcpserver`, then restart Claude Desktop.
- **Server disconnects immediately after `initialize`:** Check the Claude Desktop MCP log for `folder-organizer` for Python tracebacks, verify `command` and `args` point to valid files, and ensure nothing writes non-JSON-RPC output to `stdout`.