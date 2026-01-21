# Overall Mind Map:
1. Define MCP server having tools and resources
2. Start the server locally or attach the MCP server config to the client like Claude desktop  

## Prerequities or Deve Steps to be followed:
1. Create uv virtual environment
uv init leave_manager_server

2. Add MCP CLI 
uv add "mcp[cli]"

3 Verify everything is installed correctly 
uv run mcp --help

4. in order to run the Leave management MCP server 
uv run mcp dev server.py

5. Configure Claude desktop client for this server 
uv run mcp install server.py --name "leave_manager_2"
Note: Above commnad wil modify the claude_desktop_config" to have MCP server config for Leave Manager server. 
This can be validated with the following steps 
    a. Open Claude Desktop 
    b. Got to settings >>> Developer >>> Edit config 
    c. This will open "claude_desktop_config"


## Core Differences: MCP Dev Mode vs Claude Desktop

| Aspect                | `uv run mcp dev server.py` | Claude Desktop MCP |
|----------------------|---------------------------|--------------------|
| Who starts the server | You (explicit)            | Claude (implicit)  |
| How the file is loaded| Executed                  | Imported           |
| `__main__` block runs| ✅ Yes                    | ❌ Often No        |
| Database initialized | ✅ Yes                    | ❌ No              |
| Good for debugging   | ✅ Best                   | ❌ Harder          |
| Auto-restart support | ❌ No                     | ✅ Yes             |


# MCP Concept 

## MCP
MCP (Model Context Protocol) is a standard way for an AI client to talk to external capabilities (tools, data, actions) through a server.

MCP server is a Python library that exposes capabilities to an AI

It:

1. Registers tools (Actions AI can perform)
2. Exposes resources( Data AI can access )
3. Handles requests from an AI client
4. Does NOT control when it is started (client does)

## Question : What your server.py actually is:
Ans: A Python module that describes capabilities. Server is not an app. It is the capbility provider

It defines:
1. Tools
    Characteristics:
    a. Takes input
    b. Does work
    c. Returns output
    d. May change state
2. Resources
    Characteristics:
    a. Read-only
    b. No side effects
    c. Used for grounding the model
3. Initialization logic


### The actual server process is created by:
1. mcp dev
2. OR Claude Desktop
3. OR another MCP-compatible client


## What FastMCP("Leave Manager") actually does

It:
1. Creates an MCP server object
2. Stores:
    a. Tools registry
    b. Resources registry
    c. Metadata (name, description)
    d. Exposes MCP protocol handlers

It does NOT:
1. Open ports
2. Start processes
3. Listen for clients