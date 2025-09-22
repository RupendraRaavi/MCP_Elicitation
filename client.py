import asyncio
from fastmcp import Client
from fastmcp.client.elicitation import ElicitResult


async def elicitation_handler(message: str, response_type: type, params, context):
    
    print(f"\n[Elicitation] {message}")

   
    user_input = ""
    for i in range(2): 
        user_input = input("> ")
        if user_input:
            break
        if i < 1:
            print("No input received. Please make a selection.")

    if not user_input:
        print("No selection made after 2 attempts. Declining elicitation.")
        return ElicitResult(action="decline")

  
    selected_value = user_input

    confirm_prompt = f"You entered '{selected_value}'. Is this correct? (y/n) "
    confirmation = input(confirm_prompt).lower()

    if confirmation != "y":
        print("Operation cancelled by user.")
        return ElicitResult(action="decline")

    return response_type(value=selected_value)


async def main():
   
    client = Client("issue_server.py", elicitation_handler=elicitation_handler)

    async with client:
        print("Calling `create_issue` without a repository to trigger elicitation...")
        result = await client.call_tool(
            "create_issue",
            {
                "title": "My Hardened Elicited Issue",
                "body": "This issue was created using a hardened elicitation flow.",
            },
        )
    print(f"\nResult: {result}")


if __name__ == "__main__":
    asyncio.run(main())
