from typing import Annotated
from pathlib import Path
import re
import unicodedata
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_azure_ai.chat_models import AzureAIOpenAIApiChatModel
from langchain_core.messages import AIMessage, BaseMessage, SystemMessage
from langchain_core.tools import BaseTool
from tools import search_flights, search_hotels, calculate_budget
from dotenv import load_dotenv
import os

load_dotenv()

# 1. Đọc System Prompt
SYSTEM_PROMPT_PATH: Path = Path(__file__).with_name("system_prompt.txt")
with open(SYSTEM_PROMPT_PATH, "r", encoding="utf-8") as f:
    SYSTEM_PROMPT: str = f.read()

# 2. Khai báo State
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

# 3. Khởi tạo LLM và Tools
tools_list: list[BaseTool] = [search_flights, search_hotels, calculate_budget]
llm = AzureAIOpenAIApiChatModel(
    endpoint="https://models.inference.ai.azure.com",
    credential=os.getenv("OPENAI_API_KEY"),
    model="gpt-4o"   
)
llm_with_tools = llm.bind_tools(tools_list)

HOTEL_INTENT_KEYWORDS: tuple[str, ...] = (
    "khach san",
    "hotel",
    "resort",
    "homestay",
    "hostel",
    "dat phong",
    "cho o",
    "cho nghi",
    "noi o",
)
CITY_ALIASES: tuple[str, ...] = (
    "ha noi",
    "da nang",
    "phu quoc",
    "ho chi minh",
    "sai gon",
    "tp hcm",
    "tphcm",
)
NIGHT_PATTERN = re.compile(r"\b\d+\s*(dem|ngay)\b")
BUDGET_PATTERN = re.compile(r"\b\d[\d\.,_]*\s*(tr|trieu|k|nghin|ngan|vnd|d)\b")


def _short_text(content: object, limit: int = 120) -> str:
    text: str = " ".join(str(content).split())
    if len(text) <= limit:
        return text
    return text[: limit - 3] + "..."


def _log_tool_calls(tool_calls: list[dict[str, object]]) -> None:
    for tool_call in tool_calls:
        print(
            "[Agent] Planned tool call: "
            f"{tool_call['name']} args={tool_call['args']}"
        )


def _normalize_text(text: str) -> str:
    normalized: str = unicodedata.normalize("NFD", text)
    without_accents: str = "".join(
        ch for ch in normalized
        if unicodedata.category(ch) != "Mn"
    )
    lowercase_text: str = without_accents.lower()
    cleaned_text: str = re.sub(r"[^a-z0-9\s]", " ", lowercase_text)
    return " ".join(cleaned_text.split())


def _join_missing_parts(parts: list[str]) -> str:
    if len(parts) == 1:
        return parts[0]
    if len(parts) == 2:
        return f"{parts[0]} và {parts[1]}"
    return ", ".join(parts[:-1]) + f", và {parts[-1]}"


def _get_hotel_follow_up(messages: list[BaseMessage]) -> str | None:
    user_texts: list[str] = [
        str(message.content)
        for message in messages
        if getattr(message, "type", "") == "human"
    ]
    if not user_texts:
        return None

    combined_text: str = _normalize_text(" ".join(user_texts))
    if not any(keyword in combined_text for keyword in HOTEL_INTENT_KEYWORDS):
        return None

    missing_parts: list[str] = []
    if not any(alias in combined_text for alias in CITY_ALIASES):
        missing_parts.append("bạn muốn ở thành phố nào")
    if not NIGHT_PATTERN.search(combined_text):
        missing_parts.append("ở bao nhiêu đêm")
    if not BUDGET_PATTERN.search(combined_text):
        missing_parts.append("ngân sách khách sạn dự kiến là bao nhiêu")

    if not missing_parts:
        return None

    return (
        "Mình cần thêm thông tin trước khi tìm khách sạn: "
        f"{_join_missing_parts(missing_parts)}?"
    )

# 4. Agent Node
def agent_node(state: AgentState) -> AgentState:
    messages: list[BaseMessage] = state["messages"]
    print("\n[Agent] ===== New turn =====")
    print(f"[Agent] Received {len(messages)} message(s).")
    if messages:
        last_message: BaseMessage = messages[-1]
        print(f"[Agent] Last message type: {last_message.type}")
        print(f"[Agent] Last message preview: {_short_text(last_message.content)}")

    if not isinstance(messages[0], SystemMessage):
        print("[Agent] System prompt missing. Prepending it to the conversation.")
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages

    hotel_follow_up: str | None = _get_hotel_follow_up(messages)
    if hotel_follow_up is not None:
        print("[Agent] Missing hotel details. Asking follow-up before calling model/tools.")
        print(f"[Agent] Follow-up question: {hotel_follow_up}")
        return {"messages": [AIMessage(content=hotel_follow_up)]}

    print("[Agent] Calling model...")
    response = llm_with_tools.invoke(messages)
    tool_calls: list[dict[str, object]] = response.tool_calls
    if tool_calls:
        print(f"[Agent] Model requested {len(tool_calls)} tool call(s).")
        print("[Agent] Decision: gather more information from tools before answering.")
        _log_tool_calls(tool_calls)
    else:
        print("[Agent] Decision: answer directly without more tool calls.")
        print(f"[Agent] Final response ready: {_short_text(response.content)}")

    return {"messages": [response]}

# 5. Xây dựng Graph
builder = StateGraph(AgentState)
builder.add_node("agent", agent_node)

tool_node = ToolNode(tools_list)


def tool_node_with_logging(state: AgentState) -> AgentState:
    messages: list[BaseMessage] = state["messages"]
    tool_calls: list[dict[str, object]] = getattr(messages[-1], "tool_calls", [])

    print("[Tools] Executing tool node...")
    for tc in tool_calls:
        print(f"[Tools] -> {tc['name']} args={tc['args']}")

    result: AgentState = tool_node.invoke(state)

    for tool_message in result["messages"]:
        tool_name: str = getattr(tool_message, "name", "unknown_tool")
        print(f"[Tools] <- {tool_name}: {_short_text(tool_message.content)}")

    return result


builder.add_node("tools", tool_node_with_logging)
builder.add_edge(START, "agent")
builder.add_conditional_edges("agent", tools_condition)
builder.add_edge("tools", "agent")


graph = builder.compile()

# 6. Chat loop
if __name__ == "__main__":
    print("=" * 60)
    print("TravelBuddy – Trợ lý Du lịch Thông minh")
    print("      Gõ 'quit' để thoát")
    print("=" * 60)

    while True:
        user_input = input("\nBạn: ").strip()
        if user_input.lower() in ("quit", "exit", "q"):
            break

        print("\nTravelBuddy đang suy nghĩ...")
        result: AgentState = graph.invoke({"messages": [("human", user_input)]})
        final: BaseMessage = result["messages"][-1]
        print(f"\nTravelBuddy: {final.content}")
