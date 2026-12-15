from redis import Redis
from rq import Queue

def get_rq_client():
    return Redis(
        host="localhost",
        port=6379,
    )

def get_rq_queue():
    return Queue(connection=get_rq_client())


# queue = get_rq_queue().enqueue(process_query, "What is the main topic of the PDF?")
