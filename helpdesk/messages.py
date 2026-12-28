from google.genai import types


def create_message(question: str):

    # Reject empty application input.
    if not question.strip():
        raise ValueError("Question cannot be empty.")

    # Create an individual text part.
    part = types.Part.from_text(text=question)

    # Create the complete user message.
    return types.Content(

        # Identifies the sender.
        role="user",

        # Supports one or more content parts.
        parts=[part],
    )


def create_tool_response(call, result):

    # Match the original pending operation.
    response = types.FunctionResponse(id=call.id, name=call.name, response=result)

    return types.Content(role="user", parts=[types.Part(function_response=response)])
