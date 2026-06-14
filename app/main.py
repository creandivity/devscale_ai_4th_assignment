from agents import Agent, RunItemStreamEvent, Runner, function_tool, set_tracing_disabled, RunContextWrapper, RawResponsesStreamEvent
from dotenv import load_dotenv
from litellm import ResponseFunctionToolCall
from app.llm_models import model
from agents.extensions.memory.sqlalchemy_session import SQLAlchemySession
from app.models import engine
from openai.types.responses import ResponseTextDeltaEvent, ResponseReasoningTextDeltaEvent
import asyncio

load_dotenv()

set_tracing_disabled(True)

session = SQLAlchemySession(engine=engine, session_id="4", create_tables=True)

class UserContext:
    id: str

MAIN_CONTEXT = """
Devscale Indonesia is a platform where you can learning AI Engineering
"""

INSTRUCTION = """
You are a helpful agent, always answer with good energy
"""

@function_tool
def get_weather(city: str):
    return f"The weather in {city} is sunny"

agent = Agent("assistant", 
              instructions=INSTRUCTION, 
              model=model,
              tools=[get_weather],
        )

async def run_agent():
    while True:
        user_input = input("Enter your message:")   

        if user_input == "exit":
            break

        runner = Runner.run_streamed(
            agent, 
            input=user_input, 
            max_turns=20,
            session=session)
        
        async for event in runner.stream_events():
            if event.type == "raw_response_event":
                if isinstance(event.data, ResponseTextDeltaEvent):                
                    print(event.data.delta, flush=True, end="")
                elif isinstance(event.data, ResponseReasoningTextDeltaEvent):
                    print(event.data.delta, flush=True, end="")
            elif event.type == "run_item_stream_event":
                if event.name == "tool_called":
                    if isinstance(event.item.raw_item, ResponseFunctionToolCall):
                        print(event.item.raw_item.name)                
                        print(event.item.raw_item.arguments)    
                elif event.name == "tool_output":
                    print(event.item.raw_item)
            elif event.type == "agent_updated_stream_event":
                pass

        print("\n")

if __name__ == "__main__":
    asyncio.run(run_agent())
        