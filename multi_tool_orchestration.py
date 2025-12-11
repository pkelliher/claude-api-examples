import anthropic
import json
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

# Define the three tools
tools = [
    {
        "name": "web_search",
        "description": "Searches the web for current information",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query"
                }
            },
            "required": ["query"]
        }
    },
    {
        "name": "calculator",
        "description": "Performs mathematical calculations",
        "input_schema": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "Mathematical expression to evaluate (e.g., '10000 / 95000')"
                }
            },
            "required": ["expression"]
        }
    },
    {
        "name": "text_formatter",
        "description": "Formats text into a structured report",
        "input_schema": {
            "type": "object",
            "properties": {
                "content": {
                    "type": "string",
                    "description": "Content to format"
                },
                "format": {
                    "type": "string",
                    "description": "Format type (e.g., 'report', 'summary')"
                }
            },
            "required": ["content", "format"]
        }
    }
]

# Mock tool implementations (you would replace these with real implementations)
def execute_tool(tool_name, tool_input):
    if tool_name == "web_search":
        # Mock Bitcoin price search result
        return "Current Bitcoin (BTC) price is approximately $95,000 USD as of December 2025."
    
    elif tool_name == "calculator":
        # Evaluate the mathematical expression
        try:
            result = eval(tool_input["expression"])
            return str(result)
        except Exception as e:
            return f"Error calculating: {str(e)}"
    
    elif tool_name == "text_formatter":
        # Format the content as a report
        content = tool_input["content"]
        return f"""
===== INVESTMENT REPORT =====
{content}
============================
Generated: December 10, 2025
"""

# Initial message
messages = [
    {
        "role": "user",
        "content": "Find the current Bitcoin price, calculate how many I can buy with $10,000, and format it as a report."
    }
]

print("Starting multi-tool workflow...\n")

# Conversation loop
max_turns = 10  # Prevent infinite loops
for turn in range(max_turns):
    print(f"--- Turn {turn + 1} ---")
    
    # Make API call
    response = client.messages.create(
        model="claude-sonnet-4-5-20250929",
        max_tokens=4096,
        tools=tools,
        messages=messages
    )
    
    print(f"Stop reason: {response.stop_reason}")
    
    # Check if Claude wants to use tools
    if response.stop_reason == "tool_use":
        # Extract tool use blocks
        tool_uses = [block for block in response.content if block.type == "tool_use"]
        
        print(f"Claude wants to use {len(tool_uses)} tool(s)")
        
        # Add assistant's response to messages
        messages.append({
            "role": "assistant",
            "content": response.content
        })
        
        # Execute each tool and collect results
        tool_results = []
        for tool_use in tool_uses:
            tool_name = tool_use.name
            tool_input = tool_use.input
            tool_use_id = tool_use.id
            
            print(f"  Executing: {tool_name}")
            print(f"  Input: {json.dumps(tool_input, indent=2)}")
            
            # Execute the tool
            result = execute_tool(tool_name, tool_input)
            print(f"  Result: {result}\n")
            
            tool_results.append({
                "type": "tool_result",
                "tool_use_id": tool_use_id,
                "content": result
            })
        
        # Send tool results back to Claude
        messages.append({
            "role": "user",
            "content": tool_results
        })
    
    elif response.stop_reason == "end_turn":
        # Claude has finished - extract final response
        final_text = next(
            (block.text for block in response.content if hasattr(block, "text")),
            None
        )
        
        print("\n===== FINAL RESPONSE =====")
        print(final_text)
        print("==========================\n")
        break
    
    else:
        print(f"Unexpected stop reason: {response.stop_reason}")
        break

print("Workflow complete!")