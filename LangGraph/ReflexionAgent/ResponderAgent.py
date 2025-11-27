from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from Schema import AnswerQuestion, ReviseAnswer
import datetime
from langchain_core.output_parsers import PydanticToolsParser
from langchain.schema import HumanMessage
load_dotenv()

Actor = ChatPromptTemplate.from_messages([
    ("system",
     """You are an expert AI researcher.
     Current Time :{time}
     1.{first_message}
     2. Reflect and critique your previous message.
     3. After the reflection, **list 1-3 search queries seperately** for reseearching imporvements. Do not
     include them inside the reflection.
     """),MessagesPlaceholder(variable_name="messages"),
     ("system","Answer the user question above using the required format.")
]).partial(time = lambda: datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))


revise_response = """Revise your answer using the new Information.
- You should use the previous critique to add important information to your answer.
- You must include numerical citation in your revised answer to ensure it can be verified.
- Add a **references** section to bottom of your answer (which does not count towards the word limit). In form of:
-[1] https://example.com
-[2] https://example.com
-You should use  the previous critique to remove superflous information from your answer and make sure it is not more than 250 words."""

# chatprompttemplate->function calling->pydantic model
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

first_responder_prompt_template = Actor.partial(first_message="Provide a detailed ~250 words answer")

responder_chain = first_responder_prompt_template | llm.bind_tools(tools=[AnswerQuestion],
                        tool_choice="AnswerQuestion",) 

validator = PydanticToolsParser(tools=[AnswerQuestion])

revisor_chain = Actor.partial(first_message=revise_response) | llm.bind_tools(tools=[ReviseAnswer],
                tool_choice="ReviseAnswer",) 


