import asyncio

from helpdesk.database import create_chat, create_database, get_chat

from helpdesk.runner import create_runner

from helpdesk.messages import create_message

from helpdesk.events import get_text, event_details


# Current employee identifier.
USER_ID = "Rohit"

# Current conversation identifier.
CHAT_ID = "chat-1"


async def ask_agent(runner, question):

    # Convert employee input into ADK Content.
    message = create_message(question)

    async for event in runner.run_async(
        user_id=USER_ID,
        session_id=CHAT_ID,
        new_message=message,
    ):

        # Inspect every execution event.
        print(event_details(event))

        # Display the completed response.
        if event.is_final_response():
            print("Assistant:", get_text(event))


async def main():

    # Sessions are saved in the database.
    db = create_database()
    runner = create_runner(db)

    try:
        # Create the chat with the employee details on the first run.
        if not await get_chat(db, USER_ID, CHAT_ID):
            await create_chat(db, USER_ID, CHAT_ID)

        await ask_agent(runner, "What is a VPN?")

    finally:
        # Release runner and database resources.
        await runner.close()
        await db.close()


if __name__ == "__main__":
    asyncio.run(main())
