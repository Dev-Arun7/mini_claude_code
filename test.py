import time 
import uuid 
from pathlib import Path 
import random
import sys
import threading
import os

# ANSI escape codes for terminal text formatting
DIM, GREEN, YELLOW, RED, BOLD, RESET = (
    "\033[2m",    # Dim text
    "\033[32m",   # Green text
    "\033[33m",   # Yellow text
    "\033[31m",   # Red text
    "\033[1m",    # Bold text
    "\033[0m"     # Reset formatting to default
)

def show_todos(todos):
    icons = {"pending": "[]", "in_progress":"[~]", "completed":"[x]"}
    print(f"\n {BOLD} Todos {RESET}")
    for item in todos:
        # Set color based on status
        color = (
            GREEN if item["status"] == "completed"       # Green for completed tasks
            else YELLOW if item["status"] == "in_progress"  # Yellow for ongoing tasks
            else DIM                                    # Dim for other statuses
        )

        print(f" {color} {icons[item['status']]} {item['content']} {RESET}")
    print() # just for a new line
              
test_todos = [
    {"content": "Create hello.py", "status": "completed"},
    {"content": "Write a test file", "status": "in_progress"},
    {"content": "Run the tests", "status": "pending"},
]

show_todos(test_todos)


def text_of(content):
    """Extract and combine text from string or list-based content."""
    if isinstance(content, str):
        return content

    return "".join(
        b.get("text", "")  # Extract text from each content block
        for b in content
        if isinstance(b, dict)  # Use only dict (skip other types)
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


class Renderer:
    """Display only new messages and updated todos from the agent state."""

    def __init__(self):
        self.seen_ids: set = set()  # Store IDs of messages already displayed
        self.last_todos = None      # Store the previous todo list for comparison

    def render(self, state: dict):
        # Iterate through messages returned in the current agent state
        for msg in state.get("messages", []):

            # Skip messages that have already been displayed
            if msg.id in self.seen_ids:
                continue

            self.seen_ids.add(msg.id)  # Remember this message ID

            if msg.type == "ai":
                # Extract and display AI text if the message contains text
                if text_of(msg.content).strip():
                    print(f"\n{text_of(msg.content)}")

                # Display AI tool calls, excluding todo updates
                for call in msg.tool_calls:
                    if call["name"] != "write_todos":
                        print(f"{DIM}> {call['name']} {call['args']}{RESET}")

            # Display tool execution results, excluding todo updates
            elif msg.type == "tool" and msg.name != "write_todos":
                print(f"{DIM}{text_of(msg.content)[:600]}{RESET}")

        # Get the current todo list from the agent state
        todos = state.get("todos")

        # Display todos only when the list exists and has changed
        if todos and todos != self.last_todos:
            self.last_todos = [dict(t) for t in todos]  # Save a copy of the current todos
            show_todos(todos)  # Display the updated todo list


# Creating object
renderer = Renderer()

from langchain.messages import AIMessage

# m1 = AIMessage(content="Hello! I am processing your request.", id="m1")
# m2 = AIMessage(content="I have completed the research.", id="m2")
# m3 = AIMessage(content="Next, I will prepare the summary.", id="m3")

# todos1 = [
#     {"content": "Research Python", "status": "in_progress"},
#     {"content": "Prepare summary", "status": "pending"},
# ]
# todos2 = [
#     {"content": "Research Python", "status": "completed"},
#     {"content": "Prepare summary", "status": "in_progress"},
# ]

# print("--- call 1")
# renderer.render({"messages": [m1], "todos": todos1})

# print("--- call 2 (m1 comes back again, plus 2 new messages)")
# renderer.render({"messages": [m1, m2, m3], "todos": todos2})

# print("--- call 3 (same state again)")
# renderer.render({"messages": [m1, m2, m3], "todos": todos2})


THINKING_WORDS = [
    "Pondering", "Cogitating", "Brewing", "Conjuring", "Tinkering", "Noodling",
    "Percolating", "Untangling", "Manifesting", "Reticulating splines",
    "Consulting the rubber duck", "Compiling thoughts", "Summoning semicolons",
    "Herding bytes", "Debugging reality", "Asking the oracle", "Warming up neurons",
    "Connecting the dots", "Sharpening pencils", "Feeding the hamsters",
]

class Spinner:
    """Animated 'agent is thinking' line with a random word that changes every ~2s."""

    FRAMES = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"

    def __init__(self):
        self._stop = threading.Event()
        self._thread = None
        # A real terminal can redraw one line with \r. IDE consoles (PyCharm "Run",
        # some notebooks) can't, so there we print a fresh line every few seconds.
        self._live = sys.stdout.isatty() and os.getenv("SPINNER") != "lines"

    def start(self):
        if self._thread and self._thread.is_alive():
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._spin, daemon=True)
        self._thread.start()

    def _spin(self):
        word = random.choice(THINKING_WORDS)
        began = time.time()
        i = 0
        while not self._stop.is_set():
            if i and i % 20 == 0:
                word = random.choice(THINKING_WORDS)
            frame = self.FRAMES[i % len(self.FRAMES)]
            secs = int(time.time() - began)
            if self._live:
                sys.stdout.write(
                    f"\r\033[2K\033[38;5;173m{frame}{RESET} {DIM}{word}… ({secs}s){RESET}")
                sys.stdout.flush()
            elif i % 30 == 0:
                print(f"{DIM}{frame} {word}… ({secs}s){RESET}", flush=True)
            time.sleep(0.1)
            i += 1

    def stop(self):
        if self._thread:
            self._stop.set()
            self._thread.join()
            self._thread = None
        if self._live:
            sys.stdout.write("\r\033[2K")   # wipe the spinner line
            sys.stdout.flush()