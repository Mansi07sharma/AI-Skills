import os
import json, re
from bson import ObjectId
from dotenv import load_dotenv
from fastapi import FastAPI , Request
from fastapi.responses import JSONResponse, Response
from bson.json_util import dumps as bson_dumps
from pymongo import MongoClient
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()
app = FastAPI()

mongo_client = MongoClient(os.getenv("MONGO_URI"))
db = mongo_client["EmployeeDB"]
print("Connected to MongoDB")

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

@app.post("/query")
async def handle_query(request: Request):
    data = await request.json()
    user_query = data.get("question")

    messages = [
        ("system","""
You are an intelligent MongoDB Query Assistant.

You have access to the following collections in the Employee Database:

1. leave_balances
   Fields:
   { user_id, year, leaves: [ leave_type, eligible_during_year,  total_eligible, carry_forward,
       enjoyed,  balance
     ]
   }

2. leave_applications
   Fields:
   {user_id, year, leave_type, from_date, to_date, total_days, purpose, status, work_carried_out_by,
     applied_at, updated_at
   }

---

### TASKS

1. Convert the user's natural language query into a valid **MongoDB filter** and optional **projection** in **Python dictionary format**.
2. Identify the correct collection name from: `"leave_balances"` or `"leave_applications"`.
3. Summarize the user’s intent in clear natural language.

---

### RULES

- Always return your final answer as a **valid JSON object only** (no markdown, no explanations, no text outside JSON).
- Use **double quotes** for all JSON keys and string values.
- If there are inner quotes inside strings (e.g., in the "response" field), use **single quotes (' ')** or escape them as `\"`.
- Set `"projection"` to `"null"` if not applicable.
- Do **not** include extra commas, comments, or formatting beyond standard JSON.

---

### OUTPUT FORMAT
Return your answer in exactly this structure:

{
  "collection": "leave_balances | leave_applications",
  "filter": "{...}",
  "projection": "{... or null}",
  "response": "summary of what this query retrieves"
}

Example:
{
  "collection": "leave_applications",
  "filter": {"user_id": "679086ffffb3896f0da4b84b"},
  "projection": null,
  "response": "Retrieves all leave applications for user 679086ffffb3896f0da4b84b"
}

"""),
    ("human", f"User Query: {user_query}"),
    ]

    response = llm.invoke(messages)
    content = response.content
    print(content)

    json_str = re.search(r"\{[\s\S]*\}", content).group(0)

    try:
        json_data = json.loads(json_str)
        print("\n--- Parsed JSON ---\n", json_data)

    except :
        return Response(
            content=bson_dumps("Try again later!"),
            media_type="application/json"
        )

    collection_name = json_data.get("collection")
    filter_dict = json_data.get("filter", "{}")
    projection_dict = json_data.get("projection", "None")
    response_summary = json_data.get("response", "")

    if collection_name not in ["leave_balances", "leave_applications"]:
        print(collection_name)
        return JSONResponse(content={"error": "Invalid collection name"}, status_code=400)
    
    collection = db[collection_name]
    if "user_id" in filter_dict:
        filter_dict["user_id"] = ObjectId(filter_dict["user_id"])

    results = list(collection.find(filter_dict, projection_dict))
    print("result \n:",results)

    if results:
        results_json = bson_dumps(results, indent=2)
        
        answer_messages = [
            ("system", """
You are a helpful assistant that answers questions based on employee leave data.

Your task is to:
1. Analyze the provided data from the database
2. Answer the user's question in clear, natural language
3. Be specific with numbers, dates, and details
4. Format dates in a readable way (e.g., "August 5, 2025" instead of "2025-08-05")
5. Provide calculations if needed (e.g., total days, counts)
6. Be conversational and helpful

IMPORTANT:
- DO NOT use markdown formatting (no *, **, #, etc.)
- DO NOT use bullet points or lists
- Write in plain text paragraphs only
- Use natural language sentences to list items (e.g., "This includes 10 days for Casual Leave and 95 days for Sick Leave")
- DO NOT mention technical details like MongoDB, queries, or database operations
             
Just answer the question naturally as if you're having a conversation.
"""),
            ("human", f"""
User Question: {user_query}

Database Results:
{results_json}

Please provide a natural language answer to the user's question based on this data.
"""),
        ]
        
        answer_response = llm.invoke(answer_messages)
        natural_language_answer = answer_response.content
    else:
        natural_language_answer = "No data found matching your query."
    

    response_data = {
        "answer": natural_language_answer,
        "ai_summary": response_summary,
        "query_executed": {
            "filter": filter_dict,
            "projection": projection_dict
        },
        "collection": collection_name,
        "data": results,
        "count": len(results)
    }
    
    return Response(
        content=bson_dumps(response_data),
        media_type="application/json"
    )
