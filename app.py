import os
import asyncio

os.makedirs("outputs", exist_ok=True)

from autogen_ext.models.ollama import OllamaChatCompletionClient
from autogen_agentchat.conditions import (
    TextMentionTermination,
    MaxMessageTermination
)
from autogen_agentchat.teams import RoundRobinGroupChat

from agents import create_agents


async def generate_code(task):

    model_client = OllamaChatCompletionClient(
        model="qwen2.5-coder:3b"
    )

    coding_agent, review_agent = create_agents(model_client)

    termination = (
        TextMentionTermination("FINAL_APPROVE")
        | MaxMessageTermination(20)
    )

    team = RoundRobinGroupChat(
        participants=[coding_agent, review_agent],
        termination_condition=termination
    )

    result = await team.run(task=task)

    conversation = []

    for msg in result.messages:
        conversation.append({
            "source": msg.source,
            "content": msg.content
        })

    last_message = result.messages[-1] if result.messages else None

    was_approved = (
        last_message is not None
        and last_message.source == "review_agent"
        and "FINAL_APPROVE" in last_message.content
    )

    final_code = ""

    if was_approved:

        for msg in reversed(result.messages):

            if msg.source == "coding_agent":

                final_code = msg.content

                final_code = final_code.replace(
                    "```python",
                    ""
                )

                final_code = final_code.replace(
                    "```",
                    ""
                )

                final_code = final_code.strip()

                break

        if final_code:

            with open(
                    "outputs/generated_code.py",
                    "w",
                    encoding="utf-8"
            ) as f:

                f.write(final_code)

    await team.reset()
    await model_client.close()

    return conversation, final_code, was_approved


async def main():

    while True:

        task = input(
            "\nEnter coding problem (type 'exit' to quit):\n\n"
        ).strip()

        if task.lower() == "exit":

            print("\nExiting CodeReviewAI...")
            break

        if not task:

            print("\nPlease enter a valid coding problem.")
            continue


        conversation, code, approved = await generate_code(task)

        print("\nConversation\n")


        for msg in conversation:

            print("\n" + "=" * 60)

            print(msg["source"].upper())

            print("=" * 60)

            print(msg["content"])


        print("\n" + "=" * 60)
        print("FINAL CODE")
        print("=" * 60)

        if approved:

            print(code)

            print(
                "\n✅ Code approved and saved to outputs/generated_code.py"
            )

        else:

            print(
                "\n❌ Reviewer did not return FINAL_APPROVE"
            )

            print(
                "\nNothing was saved."
            )


if __name__ == "__main__":

    asyncio.run(main())