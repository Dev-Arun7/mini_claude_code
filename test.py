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