from typing import Annotated, TypedDict, List
from langchain_core.messages import BaseMessage, SystemMessage, HumanMessage, AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver

from config import GEMINI_API_KEY
from llm.prompts import SYSTEM_PROMPT_TEMPLATE

# Define the state shape
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    level: str
    mode: str

# Class to build and run the LangGraph
class KoreanLearningGraph:
    def __init__(self):
        # Initialize Gemini Chat Model
        # Using gemini-1.5-flash as default for quick response
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-3.5-flash",
            google_api_key=GEMINI_API_KEY,
            temperature=0.7
        )
        self.graph = self._build_graph()

    def _extract_text(self, content) -> str:
        if not content:
            return ""
            
        # If it is a string, check if it's a serialized JSON list
        if isinstance(content, str):
            content_stripped = content.strip()
            if content_stripped.startswith("[") and content_stripped.endswith("]"):
                try:
                    import json
                    parsed = json.loads(content_stripped)
                    if isinstance(parsed, list):
                        return self._extract_text(parsed)
                except Exception:
                    pass
            return content
            
        # If it is a list, concatenate the text segments
        if isinstance(content, list):
            text_parts = []
            for part in content:
                if isinstance(part, str):
                    text_parts.append(part)
                elif isinstance(part, dict):
                    if "text" in part:
                        text_parts.append(part["text"])
                    elif "type" in part and part["type"] == "text" and "text" in part:
                        text_parts.append(part["text"])
            return "".join(text_parts)
            
        # Fallback to string representation
        return str(content)

    def _call_model(self, state: AgentState):
        """Node function to invoke the Gemini LLM."""
        messages = state.get("messages", [])
        level = state.get("level", "beginner")
        mode = state.get("mode", "chat")

        # Create system instruction based on level and mode
        sys_instruction = SYSTEM_PROMPT_TEMPLATE.format(level=level, mode=mode)
        
        # Inject target system prompt context
        formatted_messages = [SystemMessage(content=sys_instruction)] + messages
        
        response = self.llm.invoke(formatted_messages)
        clean_content = self._extract_text(response.content)
        clean_response = AIMessage(
            content=clean_content,
            id=getattr(response, "id", None),
            response_metadata=getattr(response, "response_metadata", {})
        )
        return {"messages": [clean_response]}

    def _build_graph(self):
        """Defines the LangGraph pipeline structure."""
        workflow = StateGraph(AgentState)
        
        # Add the LLM call node
        workflow.add_node("llm_agent", self._call_model)
        
        # Define edges
        workflow.add_edge(START, "llm_agent")
        workflow.add_edge("llm_agent", END)
        
        # Save memory checkpointer for conversation memory
        memory = MemorySaver()
        return workflow.compile(checkpointer=memory)

    async def get_response(self, user_id: str, message_content: str, level: str, mode: str, image_bytes: bytes = None) -> str:
        """Helper to invoke the graph asynchronous with thread context."""
        config = {"configurable": {"thread_id": str(user_id)}}
        
        if image_bytes:
            import base64
            base64_str = base64.b64encode(image_bytes).decode("utf-8")
            prompt_text = message_content.strip() if message_content else "Đọc nội dung tiếng Hàn trong ảnh, phiên âm, dịch dịch nghĩa và giải thích chi tiết."
            
            human_msg = HumanMessage(
                content=[
                    {"type": "text", "text": prompt_text},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/jpeg;base64,{base64_str}"}
                    }
                ]
            )
        else:
            human_msg = HumanMessage(content=message_content)
            
        state_input = {
            "messages": [human_msg],
            "level": level,
            "mode": mode
        }
        
        response_state = await self.graph.ainvoke(state_input, config=config)
        # The last message in the state is the AI's response
        return self._extract_text(response_state["messages"][-1].content)
