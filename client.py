import asyncio
from fastmcp import Client
from fastmcp.client.elicitation import ElicitResult


async def elicitation_handler(message: str, response_type: type, params, context):
    print(f"\n[Elicitation] {message}")
    
    user_input = input("")
    print(f"repo: {user_input}")
    
    if not user_input:
       
        return ElicitResult(action="decline")
   
    response_data = response_type(value=user_input)
    return response_data


async def main():
    client = Client(
        "issue_server.py",
        elicitation_handler=elicitation_handler
    )

    async with client:
        result = await client.call_tool("create_issue", {"repo": ""})
    print("Result:", result)


if __name__ == "__main__":
    asyncio.run(main())
