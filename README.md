# CRUD Agent

CRUD Agent is a command-line file management assistant powered by Google Gemini. It uses function calling to create, read, update, delete, and list files in a local sandbox.

## Requirements

Python 3.14 or newer, a Gemini API key, network access, and uv. Dependencies are specified in pyproject.toml.

## Setup

From the project root, run `uv sync` to install the project and dependencies.

Create a `.env` file in the project root containing `GEMINI_API_KEY=your_api_key`. Keep your API key private.

Optionally set `GEMINI_MODEL` to a model available to your key. The default is `gemini-3.1-flash-lite`.

## Run

From the project root, run `uv run crud-agent`. At `You:`, enter a natural-language request.

For example, ask: `Create a file named notes.txt containing Hello`. Type `exit` to stop.

Before deleting a file, the CLI asks for confirmation. Enter `y` to proceed or anything else to cancel.

## Workspace and file operations

The workspace is `sandbox/` relative to the current working directory and is created if missing. Run from the project root to use the repository's sandbox.

Resolved paths must stay inside the workspace. Files are read and written as UTF-8, and listing is recursive.

Create will not overwrite an existing path. Update replaces the entire file without confirmation or backup.

## Data and limitations

File operations happen locally, but prompts and file contents returned by the read tool are sent to Gemini.

Avoid placing secrets or sensitive files in the sandbox. Model calls and file operations can fail; the CLI prints errors.

## Project structure

`src/crud_agent/__init__.py` contains the CLI and tools. `sandbox/` is the workspace.

`pyproject.toml` defines dependencies and the `crud-agent` entry point; `uv.lock` records locked dependencies.