import asyncio

from helpdesk.database import create_database

from helpdesk.runner import create_runner

from helpdesk.conversation import ask_many

from helpdesk.memory import create_memory

from helpdesk.artifacts import create_files


async def main():

    # Open persistent SQLite storage.
    async with create_database() as db:

        # Create the execution engine.
        runner = create_runner(db, memory=create_memory(), files=create_files())

        try:
            questions = [
                "My name is Rohit.",
                "My laptop has 16 GB RAM.",
                "What is my name?",
                "How much RAM does my laptop have?",
                "Suggest ways to improve its performance.",
            ]

            await ask_many(
                runner=runner,
                user="Rohit",
                chat="conversation_001",
                questions=questions,
            )

        finally:
            await runner.close()


if __name__ == "__main__":
    asyncio.run(main())
