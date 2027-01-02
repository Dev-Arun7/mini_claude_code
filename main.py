import time 
import uuid 
from pathlib import Path 
import random
import sys
import threading

from deepagents.backends import FilesystemBackend  # Provide filesystem access for storing and managing files
from deepagents.middleware.filesystem import FilesystemMiddleware  # Allow the agent to read, write, edit, and delete files
from langchain.agents import create_agent  # Create an AI agent
from langchain.agents.middleware import (
    HostExecutionPolicy,  # Define security rules for host command execution
    HumanInTheLoopMiddleware,  # Require human approval for sensitive actions
    ShellToolMiddleware,  # Allow the agent to execute shell commands
    TodoListMiddleware,  # Allow the agent to manage a task list
)

from langgraph.checkpoint.memory import InMemorySaver  # Save conversation state in memory
from langgraph.types import Command  # Control graph execution and resume interrupted workflows

# Load environment variables
from dotenv import load_dotenv 
import os

load_dotenv()

os.environ["GOOGLE_API_KEY"] = os.getenv("GEMINI_API")
os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API")

# Model configuration
MODEL = "google_genai:gemini-3.6-flash"

# Set working direcotry
WORKDIR = Path.cwd() / "workspcae"

# ANSI escape codes for terminal text formatting
DIM, GREEN, YELLOW, RED, BOLD, RESET = (
    "\033[2m",    # Dim text
    "\033[32m",   # Green text
    "\033[33m",   # Yellow text
    "\033[31m",   # Red text
    "\033[1m",    # Bold text
    "\033[0m"     # Reset formatting to default
)

SYSTEM = f""" You are a coding agent in a terminal. Working directory: {WORKDIR}
        - For any task with more than one step, call write_todos FIRST to plan.
        - Keep exactly one todo in_progress. Mark it completed immmediately when it is done,
        and send the fill updated list every time.
        - Read a file before editing it. Prefer edit_file over rewriting the whole files.
        - After changing the code, run it (or its test) with the shell tool and fix failures.
        - Keep replies short. When finished, summarize in one or two sentences.
        """

# Creating the agent
agent = create_agent(
    model=MODEL,
    tools=[], # Currently we're using only middlewares
    system_prompt=SYSTEM,
    middleware=[
        TodoListMiddleware(),
        FilesystemMiddleware(
            backend=FilesystemBackend(root_dir=str(WORKDIR), virtual_mode=True)),
            ShellToolMiddleware(workspace_root=str(WORKDIR),
            execution_policy=HostExecutionPolicy()),
            HumanInTheLoopMiddleware(interrupt_on={"shell":True, "write_file":True, "edit_file":True}),
    ],
    checkpointer=InMemorySaver(),
)


def text_of(content):
    """Extract and combine text from string or list-based content."""
    if isinstance(content, str):
        return content

    return "".join(
        b.get("text", "")  # Extract text from each content block
        for b in content
        if isinstance(b, dict)  # Use only dict (skip other types)
    )


              
def show_todos(todos):
    """Display the agent's todo list with status-based colors."""
    icons = {
        "pending": "[]",
        "in_progress": "[~]",
        "completed": "[x]"
    }

    print(f"\n{BOLD}Todos{RESET}")

    for item in todos:
        # Set color based on task status
        color = (
            GREEN if item["status"] == "completed"          # Green for completed tasks
            else YELLOW if item["status"] == "in_progress"  # Yellow for ongoing tasks
            else DIM                                        # Dim for pending tasks
        )

        # Display task icon, content, and status-based color
        print(f"{color}{icons[item['status']]} {item['content']}{RESET}")

    print()  # Add an empty line after the todo list


