from fastapi import FastAPI, Query
from client.rq_client import get_rq_queue
from queues.worker import process_query

app = FastAPI()

@app.get("/")
def read_root():
    return {"status": "Server is running"}

@app.post("/chat")
def chat(query: str = Query(..., description="The chat query of user"),):
    queue = get_rq_queue()
    queue.enqueue(process_query, query)
    return {"status": "Query is enqueued"}

@app.get("/job-status")
def get_result_from_queue(
    job_id: str = Query(..., description="The job id of the query"),
):
    queue = get_rq_queue()
    job = queue.fetch_job(job_id)
    result = job.return_value()
    return { 'result': result }