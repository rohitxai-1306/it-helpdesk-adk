from .messages import create_message, create_tool_response

from .events import get_text, event_details

from .run_config import execution


# =====================================================
# EXECUTE A SINGLE QUESTION
# =====================================================

async def ask(runner, user, chat, question, style="Concise", call=None):

    # A normal question, or the reply to a pending approval or review.
    message = create_message(question) if call is None else create_tool_response(call, question)

    # Store the final answer.
    answer = ""

    # Store all execution events.
    events = []

    async for event in runner.run_async(

        # Employee identifier.
        user_id=user,

        # Conversation identifier.
        session_id=chat,

        # New question.
        new_message=message,

        # Feature - Personal preference: the "user:" prefix keeps the style across that employee's chats.
        state_delta={"user:style": style},

        # Configure this individual execution.
        run_config=execution(stream=False),
    ):

        # Store event information for debugging.
        events.append(event_details(event))

        # Handle execution errors.
        if event.error_code:
            raise RuntimeError(event.error_message or event.error_code)

        # Read the completed response.
        if event.is_final_response():
            text = get_text(event)

            if text:
                answer = text

    return answer, events


# =====================================================
# EXECUTE MULTIPLE QUESTIONS
# =====================================================

async def ask_many(runner, user, chat, questions):

    # Process questions sequentially.
    # Each question uses the updated conversation.
    for question in questions:

        answer, events = await ask(
            runner=runner,
            user=user,
            chat=chat,
            question=question,
        )

        print("User:", question)
        print("Assistant:", answer)
        print("Events:", len(events))
