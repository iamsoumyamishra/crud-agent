from google import genai
from google.genai import types
from pathlib import Path
from dotenv import load_dotenv
import os
import subprocess as su

load_dotenv()

API_KEY=os.getenv("GEMINI_API_KEY")
model=os.getenv("GEMINI_MODEL")

if not model:
    model = "gemini-3.1-flash-lite"

client = genai.Client(api_key=API_KEY)

BASE_DIR = Path("sandbox").resolve()
BASE_DIR.mkdir(exist_ok=True, parents=True)

# Validatte file Path
def get_safe_path(filename: str) -> Path:

    path = (BASE_DIR / filename).resolve()

    if not path.is_relative_to(BASE_DIR): raise ValueError("Access outside workspace is not allowed")

    return path

# Create New File
def create_file(filename: str, content: str) -> str:

    """Create a new file with the given content."""

    path = get_safe_path(filename)
    if path.exists(): return "File already exists. Use update_file instead."

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding='utf-8')

    return f"Created {filename}"

# Read File
def read_file(filename: str) -> str:

    """Read the contents of an existing file."""

    path = get_safe_path(filename)
    if not path.is_file(): return "File not found"

    return path.read_text(encoding='utf-8')

# Update File
def update_file(filename: str, content: str) -> str:

    """Replace the complete contents of an existing file."""

    path = get_safe_path(filename)
    if not path.is_file(): return "File not found"

    path.write_text(content, encoding='utf-8')

    return f"Updated {filename}"

# Delete
def delete_file(filename: str) -> str:

    """Delete an existing file after asking the user for confirmation."""

    path = get_safe_path(filename)
    if not path.is_file(): return "File not found"

    print(f"About to delete {filename}")
    confirm = input("confirm deletion (y/n): ")

    if confirm.lower() != 'y':
        return "Deletion cancelled"

    path.unlink()

    return f"Deleted {filename}"

# List Files
def list_files() -> str:

    """List files inside the agent workspace."""

    files = [str(path.relative_to(BASE_DIR)) for path in BASE_DIR.rglob("*") if path.is_file()]

    return "\n".join(files) if files else "Files not found"

# Execute Command
def run_command(command: str) -> str:

    """Execute a shell command in the workspace after asking the user for confirmation"""

    print("About to run")
    print(f"$ {command}")

    confirm = input("confirm execute (y/n): ")
    if confirm != 'y': return "Execution cancelled"

    result = su.run(
        command,
        shell=True,
        cwd=BASE_DIR,
        capture_output=True,
        text=True,
        timeout=300
    )


    return f"""
Exit Code: {result.returncode}
        
STDOUT: {result.stdout}

STDERR: {result.stderr}
"""

# def ask_for_confirmation(prompt: str):

tools = [
    create_file,
    read_file,
    update_file,
    delete_file,
    list_files,
    run_command
]

chat = client.chats.create(
    model=model,
    config=types.GenerateContentConfig(
        system_instruction="""
        You are a local file management assistant.

        You can create, read, update, delete and list files.

        Only manage files inside the provided workspace.
        Never claim an operation succeeded unless its tool
        confirms success.

        Ask the user for missing information.
        Do not delete files without confirmation.
        """,
        tools=tools,
        thinking_config=types.ThinkingConfig(
            thinking_level=types.ThinkingLevel.MEDIUM,
            include_thoughts=True
        )
    )
)

def main() -> None:

    print("AI File Agent started")
    print("type exit to stop \n\n")

    while True:

        query: str = input("You: ")

        if query == "exit":
            break

        try:
            response = chat.send_message(query)
            print("\nAgent:", response.text)
            print()

        except Exception as err:
            print("Error:", err)