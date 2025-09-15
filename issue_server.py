from fastmcp import FastMCP
from fastmcp.client.elicitation import ElicitResult
from fastmcp import Context
from pydantic import BaseModel, Field
from typing import Optional
import re

mcp = FastMCP("issue_mcp_server")

NUMERIC_RE = re.compile(r'^[+-]?(?:\d+(?:\.\d*)?|\.\d+)$')

# Define structured response type
class RepoInput(BaseModel):
    value: str

class IssueOutput(BaseModel):
    status: str
    message: str

NUMERIC_RE = re.compile(r'^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$')    

@mcp.tool(output_schema=IssueOutput.model_json_schema())
async def create_issue(
    ctx: Context,
    repo: Optional[str] = Field(
        default=None, description="The repository to create the issue in."
    ),
) -> IssueOutput:
    """Create a new GitHub issue in a repository."""
    repo_value = repo
    
    if not repo_value:
        result: ElicitResult = await ctx.elicit(
            message="Which repository should I create the issue in?",
            response_type=RepoInput,
        )
        if result.action != "accept":
            return IssueOutput(
                status="error",
                message=f"Operation cancelled or declined (action={result.action})",
            )
        repo_value = result.data.value
        
    if isinstance(repo_value, str) and NUMERIC_RE.fullmatch(repo_value.strip()):
            return IssueOutput(
                status="Fail",
                message="Invalid repository name: numeric values are not allowed.",
            )    

    return IssueOutput(
        status="success", message=f"Issue created in repo {repo_value}"
    )

if __name__ == "__main__":
    mcp.run()