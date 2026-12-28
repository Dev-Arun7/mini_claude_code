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

m1 = AIMessage(content="Hello! I am processing your request.", id="m1")
m2 = AIMessage(content="I have completed the research.", id="m2")
m3 = AIMessage(content="Next, I will prepare the summary.", id="m3")

todos1 = [
    {"content": "Research Python", "status": "in_progress"},
    {"content": "Prepare summary", "status": "pending"},
]
todos2 = [
    {"content": "Research Python", "status": "completed"},
    {"content": "Prepare summary", "status": "in_progress"},
]

print("--- call 1")
renderer.render({"messages": [m1], "todos": todos1})

print("--- call 2 (m1 comes back again, plus 2 new messages)")
renderer.render({"messages": [m1, m2, m3], "todos": todos2})

print("--- call 3 (same state again)")
renderer.render({"messages": [m1, m2, m3], "todos": todos2})