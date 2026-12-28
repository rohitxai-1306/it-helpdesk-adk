from google.adk.apps.app import EventsCompactionConfig


def create_compaction():

    # Feature - Compaction: after every 3 questions, older conversation is summarized.
    # overlap_size keeps 1 earlier question in the next summary.
    return EventsCompactionConfig(compaction_interval=3, overlap_size=1)
