# Week 4 Assignment — RAG & Model Context Protocol (MCP)

Repository: `week4-assignment-clv`

This project covers two exercises:
- **Exercise 1 (Kaggle):** Retrieval-Augmented Generation (RAG) pipeline using the Bitext customer support dataset, `all-MiniLM-L6-v2`, FAISS, and `google/flan-t5-base`.
- **Exercise 2 (Local + Claude Desktop):** Custom MCP server (`server.py`) exposing `organize_folder`, which categorizes files by filename and extension only (without reading file contents) and supports a `dry_run` preview mode.

---

## Repository Structure

```text
week4-assignment-clv/
├── .venv/              # Local Python virtual environment (gitignored)
├── README.md
├── server.py           # Local MCP server (folder-organizer)
└── client.py           # Optional local MCP client test script (if used)
```

---

## Exercise 1: Retrieval-Augmented Generation (RAG) in Kaggle

1. Open a new **Kaggle Notebook** (CPU or GPU).
2. Install the required packages in the first cell:

   ```python
   !pip install -q datasets sentence-transformers faiss-cpu transformers torch accelerate
   ```

3. Run the pipeline cells in order:
   - **Load & Clean:** Load `bitext/Bitext-customer-support-llm-chatbot-training-dataset` (`split="train"`), strip HTML/URLs/markdown, normalize whitespace, and filter to domain categories (e.g., `ORDER`, `REFUND`), deduplicating and capping to a manageable subset (e.g., `500` rows).
   - **Chunk:** Split structured Q&A documents into overlapping chunks (`chunk_size=120`, `overlap=20`).
   - **Embed:** Encode chunks with `sentence-transformers/all-MiniLM-L6-v2` (`normalize_embeddings=True`, `float32`).
   - **Index:** Build a FAISS `IndexFlatIP` (cosine similarity on normalized vectors) and save artifacts to `/kaggle/working/`:
     - `/kaggle/working/support_kb.faiss`
     - `/kaggle/working/support_chunks.json`
   - **Compare Baseline vs. RAG:** Retrieve top-`k` (`k=3`) chunks for a test query, build a grounded context prompt, generate answers with `google/flan-t5-base` (with and without retrieved context), and print `QUESTION`, `BASELINE (NO RAG)`, `RAG (MODEL + Knowledge Base)`, and `RETRIEVED CONTEXT`.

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