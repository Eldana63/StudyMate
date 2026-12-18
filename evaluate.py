
import os
from dotenv import load_dotenv
from google import genai
from ragas.llms import llm_factory

# Load existing environment variables
load_dotenv()

# Connect to Gemini
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

# Initialize the evaluation model
evaluator_llm = llm_factory(
    "gemini-3.5-flash",
    provider="google",
    client=client
)

print("Ragas evaluator connected to Gemini!")
import asyncio
import json
import urllib.request
from ragas.metrics.collections import Faithfulness

# Ask StudyMate through its API
question = "What is the purpose of the Geography of Ethiopia course?"

data = json.dumps({
    "question": question
}).encode("utf-8")

request = urllib.request.Request(
    "http://127.0.0.1:8000/ask",
    data=data,
    headers={"Content-Type": "application/json"}
)

with urllib.request.urlopen(request) as response:
    result = json.loads(response.read().decode("utf-8"))

answer = result["answer"]
contexts = result["contexts"]

print("\nQUESTION:", question)
print("\nANSWER:", answer)
print("\nRETRIEVED CONTEXTS:", len(contexts))

# Evaluate faithfulness
metric = Faithfulness(llm=evaluator_llm)

async def run_evaluation():
    score = await metric.ascore(
        user_input=question,
        response=answer,
        retrieved_contexts=contexts
    )

    print("\nFAITHFULNESS SCORE:", score.value)
    print("REASON:", score.reason)

asyncio.run(run_evaluation())