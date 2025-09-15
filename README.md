# GitHub Issue Creator

This project demonstrates a system for creating GitHub issues using a combination of a `FastMCP` server, a client, and a `google-adk` LLM agent.

## Components

### 1. Issue Server (`issue_server.py`)

This is a `FastMCP` server that provides a single tool:

*   `create_issue`: Creates a new GitHub issue in a specified repository.

If the repository is not provided when the tool is called, the server will elicit this information from the client.

### 2. Client (`client.py`)

A sample `FastMCP` client that demonstrates how to:

*   Connect to the `issue_server.py`.
*   Call the `create_issue` tool.
*   Handle elicitation requests from the server.

### 3. Repository Agent (`repo_agent/agent.py`)

This is a `google-adk` LLM agent (`issue_agent`) that is configured to use the `issue_server.py` as a tool. The agent's instruction is to be a helpful assistant for creating GitHub issues.

## How to Run

### 1. Run the Issue Server

```bash
python issue_server.py
```

### 2. Run the Client

In a separate terminal, run the client:

```bash
python client.py
```

The client will call the `create_issue` tool on the server. Since the repository is not specified in the client code, the server will elicit it. The client will then prompt you to enter the repository name.

### 3. Use the Repository Agent

The `repo_agent` is designed to be used within the `google-adk` framework. It will start the `issue_server.py` as a subprocess and interact with it to create GitHub issues based on user prompts given to the agent.
