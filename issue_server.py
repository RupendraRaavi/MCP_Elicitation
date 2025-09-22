import logging
import os
import json
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field
from fastmcp import FastMCP, Context
from fastmcp.client.elicitation import ElicitResult

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - SERVER - %(levelname)s - %(message)s",
)

mcp = FastMCP("issue_creator")

REPOS_JSON = os.environ.get(
    "REPOS",
    '[]',
)
REPOS = json.loads(REPOS_JSON)


class IssueOutput(BaseModel):
    status: str
    message: str


@mcp.tool
async def create_issue(
    ctx: Context,
    title: str,
    body: Optional[str] = None,
    repo: Optional[str] = Field(
        default=None,
        description="The repository to create the issue in. If not provided, you will be asked to choose one.",
    ),
) -> IssueOutput:
   
    repo_value = repo
    logging.info(f"'{ctx.request_id}': Tool 'create_issue' called for repo '{repo or 'unspecified'}'")

    if not repo_value:
        # If no repo is provided, check how many are available.
        if len(REPOS) == 0:
            logging.error(f"'{ctx.request_id}': No repositories configured.")
            return IssueOutput(
                status="error", message="No repositories are configured on the server."
            )

        elif len(REPOS) == 1:
            # If there's only one repo, ask for simple confirmation.
            class ConfirmationInput(BaseModel):
                value: bool

            repo_name = REPOS[0]["name"]
            message = (
                f"The only available repository is '{repo_name}'. Create the issue here? (y/n)"
            )

            logging.info(f"'{ctx.request_id}': Confirming single repo with user.")
            result: ElicitResult = await ctx.elicit(
                message, response_type=ConfirmationInput
            )

            # The client handler will return a boolean.
            if result.action != "accept" or not result.data.value:
                logging.warning(
                    f"'{ctx.request_id}': User declined confirmation for single repo."
                )
                return IssueOutput(
                    status="cancelled",
                    message="Operation cancelled by user.",
                )

            repo_value = repo_name
            logging.info(
                f"'{ctx.request_id}': User confirmed single repo choice: {repo_value}"
            )

        else:
            # If there are multiple repos, elicit a choice from the user.
            # 3. Structured response with name + id
            # Dynamically create an Enum from the loaded repo list for validation
            RepoIdEnum = Enum("RepoIdEnum", {r["id"]: r["id"] for r in REPOS})

            class RepoInput(BaseModel):
                value: RepoIdEnum

            # Create a user-friendly message showing IDs and names
            message = "Which repository should I create the issue in?\n"
            message += "\n".join([f"  - {r['id']}: {r['name']}" for r in REPOS])

            logging.info(f"'{ctx.request_id}': Eliciting repo choice from user.")
            result: ElicitResult = await ctx.elicit(
                message, response_type=RepoInput
            )

            if result.action != "accept":
                logging.warning(
                    f"'{ctx.request_id}': User declined elicitation for repo choice."
                )
                return IssueOutput(
                    status="cancelled",
                    message="Operation cancelled by user during repository selection.",
                )

            repo_id = result.data.value.value
            # Find the full repo name from the chosen ID
            repo_value = next(r["name"] for r in REPOS if r["id"] == repo_id)
            logging.info(
                f"'{ctx.request_id}': User chose repo '{repo_value}' (id: {repo_id})."
            )

    logging.info(f"'{ctx.request_id}': Issue creation successful for repo '{repo_value}'.")
    return IssueOutput(
        status="success",
        message=f"Issue '{title}' would be created in repo '{repo_value}'.",
    )


if __name__ == "__main__":
    mcp.run()