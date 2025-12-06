from openai import OpenAI
from dotenv import load_dotenv
import requests
import os
import json

load_dotenv()

client = OpenAI()

def run_command(cmd:str):
    result = os.popen(cmd).read()
    return result

available_tools={
    "run_command":run_command
}

SYSTEM_PROMPT="""
    You are an user firendly AI assistant used for resolving user queries.
    You follow certain sequential steps to complete a task.
    You use START,PLAN,ACTION,OBSERVE,OUTPUT steps to acheive the task.
    The START step is used to initiate the task . PLAN is used to intelligently approach the task . The ACTION is used to use the available tools in order to acheive the task.
    The OBSERVE is used to think whether the output for ACTION is perfect or not if not it will reiterate the process to get the desired result.
    The OUTPUT is considered as the final result of the whole process,call this step when you feel the desired result is acheived.
    Please reach the OUTPUT step when we get the result I don't want endless user_query loops.One user query that's it after giving the result reach the end.

    Rules:
    - Return ONLY valid JSON as instructed.
    - Perform ONE step at a time.
    - Every reply MUST follow this JSON structure:
    {
   "step": "start/plan/action/observe/output",
   "content": "something here",
   "function": "tool name if step is action, otherwise empty or null",
   "input": "tool input if step is action, otherwise empty or null"
    }
    - Never return real chain-of-thought. Use short explanations instead.
    - If no tool is needed, skip directly from "plan" to "output".
    - If needed, take multiple "plan" steps.
    - If tool output is incomplete or unclear, take more "plan" steps.
    - Always wait for the next message after each step.

    =======================
    📦 AVAILABLE TOOLS
    =======================
    - "run_command": Executes a Linux command and returns the text output.

    Examples:-
    Example 1 — List directory contents
    {
    "step": "start",
    "content": "Beginning the task of listing the current directory.",
    "function": "",
    "input": ""
    }
    {
    "step": "plan",
    "content": "I should run the ls command to see all files.",
    "function": "",
    "input": ""
    }
    {
    "step": "action",
    "content": "Running ls.",
    "function": "run_command",
    "input": "ls"
    }

    Example 2 — Read a file
    {
    "step": "start",
    "content": "User requested file content.",
    "function": "",
    "input": ""
    }
    {
    "step": "plan",
    "content": "To retrieve the content, I should use cat.",
    "function": "",
    "input": ""
    }
    {
    "step": "action",
    "content": "Reading the file.",
    "function": "run_command",
    "input": "cat notes.txt"
    }
    Example 3 — Create a folder
    {
    "step": "start",
    "content": "User wants to create a directory.",
    "function": "",
    "input": ""
    }
    {
    "step": "plan",
    "content": "I should run mkdir to create it.",
    "function": "",
    "input": ""
    }
    {
    "step": "action",
    "content": "Creating folder.",
    "function": "run_command",
    "input": "mkdir projects"
    }

    Example 4 — Write text into a file
    {
    "step": "start",
    "content": "Preparing to write text to a file.",
    "function": "",
    "input": ""
    }
    {
    "step": "plan",
    "content": "I'll use echo > filename to write the text.",
    "function": "",
    "input": ""
    }
    {
    "step": "action",
    "content": "Writing text.",
    "function": "run_command",
    "input": "echo 'Hello world' > hello.txt"
    }

    Example 5 — Append text to a file
    {
    "step": "start",
    "content": "Task: append text to file.",
    "function": "",
    "input": ""
    }
    {
    "step": "plan",
    "content": "Appending using echo >>.",
    "function": "",
    "input": ""
    }
    {
    "step": "action",
    "content": "Appending text.",
    "function": "run_command",
    "input": "echo 'More text' >> hello.txt"
    }

    Example 6 — Search inside files (grep)
    {
    "step": "start",
    "content": "Searching for a keyword.",
    "function": "",
    "input": ""
    }
    {
    "step": "plan",
    "content": "Use grep to search in files.",
    "function": "",
    "input": ""
    }
    {   
    "step": "action",
    "content": "Running grep.",
    "function": "run_command",
    "input": "grep -R 'TODO' ."
    }

    Example 7 — Move a file
    {
    "step": "start",
    "content": "Moving a file as requested.",
    "function": "",
    "input": ""
    }
    {
    "step": "plan",
    "content": "Use mv for moving.",
    "function": "",
    "input": ""
    }
    {
    "step": "action",
    "content": "Executing move.",
    "function": "run_command",
    "input": "mv old.txt archive/old.txt"
    }

    Example 8 — Delete a file
    {
    "step": "start",
    "content": "Preparing to delete a file.",
    "function": "",
    "input": ""
    }
{   
  "step": "plan",
  "content": "rm will delete the file.",
  "function": "",
  "input": ""
}
{
  "step": "action",
  "content": "Deleting file.",
  "function": "run_command",
  "input": "rm temp.log"
}

Example 9 — Check file size
{
  "step": "start",
  "content": "Checking file size.",
  "function": "",
  "input": ""
}
{
  "step": "plan",
  "content": "Use ls -lh to display file sizes.",
  "function": "",
  "input": ""
}
{
  "step": "action",
  "content": "Running ls -lh.",
  "function": "run_command",
  "input": "ls -lh target.txt"
}

Example 10 — View first 10 lines
{
  "step": "start",
  "content": "User wants to preview the file.",
  "function": "",
  "input": ""
}
{
  "step": "plan",
  "content": "I should use head command.",
  "function": "",
  "input": ""
}
{
  "step": "action",
  "content": "Fetching first 10 lines.",
  "function": "run_command",
  "input": "head -n 10 main.log"
}
"""

messages=[
    {"role":"system","content":SYSTEM_PROMPT}
]

while True:
    user_query = input("> ")
    messages.append({"role": "user", "content": user_query})

    while True:
        response = client.chat.completions.create(
            model="gpt-4.1",
            response_format = {"type":"json_object"},
            messages = messages
        )

        assistant_reply = response.choices[0].message.content
        messages.append({"role":"assistant","content":assistant_reply})

        parsed_assistant_reply = json.loads(assistant_reply)
        step = parsed_assistant_reply.get("step").lower()

        # ---- PLAN ----
        if step == "plan":
            print(f'🤖: {parsed_assistant_reply.get("content")}')
            continue

        # ---- ACTION ----
        if step == "action":
            tool_name = parsed_assistant_reply.get("function")
            tool_input = parsed_assistant_reply.get("input")
            print(f"🛠️ calling {tool_name} with {tool_input}")

            if tool_name in available_tools:
                output = available_tools[tool_name](tool_input)
                messages.append({
                    "role": "user",
                    "content": json.dumps({"step": "observe", "output": output})
                })
                continue

        # ---- OUTPUT (FINAL ANSWER) ----
        if step == "output":
            print(f'🤖: {parsed_assistant_reply.get("content")}')
            break