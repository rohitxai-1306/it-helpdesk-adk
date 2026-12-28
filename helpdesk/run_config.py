from google.adk.agents.run_config import RunConfig, StreamingMode


# Feature - Execution limits: settings for one question and its answer.
def execution(stream=False):

    return RunConfig(

        # Maximum model calls in one invocation.
        max_llm_calls=10,

        # Enable incremental or complete responses.
        streaming_mode=StreamingMode.SSE if stream else StreamingMode.NONE,

        # Disable automatic input-file storage.
        save_input_blobs_as_artifacts=False,
    )
