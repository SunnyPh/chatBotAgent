import os
import json
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langchain_agent.core.agent import create_agent_executor

# Initialize agent
# We initialize it globally so state persists across function calls within the process
agent_executor = create_agent_executor()

def send2Agent(user_input: str) -> str:
    """
    Interact with the agent and handle memory management commands.
    """
    # Access the memory from the agent_executor
    # AgentExecutor -> ConversationBufferMemory -> ChatMessageHistory -> messages
    memory = agent_executor.memory
    
    if user_input == "/show_memories":
        messages = memory.chat_memory.messages
        # Filter for "messages_without_tools" behavior
        # We exclude ToolMessages to provide a cleaner view
        messages_without_tools = [msg for msg in messages if not isinstance(msg, ToolMessage)]
        
        result = "#"*10 + "messages_without_tools" + "#"*10 + "\n"
        for msg in messages_without_tools:
            if isinstance(msg, AIMessage):
                result += "夏星羽: "
            elif isinstance(msg, HumanMessage):
                result += "你: "
            else:
                result += "Tool: " 
            result += str(msg.content) + "\n"
        result += "#"*10 + "######################" + "#"*10
        return result

    elif user_input == "/clean_memories":
        memory.clear()
        return "什么都不记得了诶"

    elif user_input == "/save_memories":
        messages_with_tools = memory.chat_memory.messages
        messages_without_tools = [msg for msg in messages_with_tools if not isinstance(msg, ToolMessage)]
        
        def message_to_dict(msg):
            result = {
                "type": msg.__class__.__name__,
                "content": msg.content,
                "additional_kwargs": getattr(msg, "additional_kwargs", {}),
                "response_metadata": getattr(msg, "response_metadata", {}),
                "name": getattr(msg, "name", None),
                "id": getattr(msg, "id", None),
            }
            if hasattr(msg, "tool_calls") and msg.tool_calls:
                result["tool_calls"] = msg.tool_calls
            if hasattr(msg, "usage_metadata") and msg.usage_metadata:
                result["usage_metadata"] = msg.usage_metadata
            if hasattr(msg, "tool_call_id") and msg.tool_call_id:
                result["tool_call_id"] = msg.tool_call_id                
            return result

        memory_data = {
            "messages_with_tools": [message_to_dict(msg) for msg in messages_with_tools],
            "messages_without_tools": [message_to_dict(msg) for msg in messages_without_tools],
        }
        with open("agent_memory.json", "w", encoding="utf-8") as f:
            json.dump(memory_data, f, ensure_ascii=False, indent=2)
        return "记忆保存到agent_memory.json啦，下次可以继续找我聊天哦！"

    elif user_input == "/read_memories":
        if os.path.exists("agent_memory.json"):
            try:
                with open("agent_memory.json", "r", encoding="utf-8") as f:
                    memory_data = json.load(f)

                def dict_to_message(d):
                    cls_name = d.pop("type")
                    if cls_name == "HumanMessage":
                        return HumanMessage(**d)
                    elif cls_name == "AIMessage":
                        return AIMessage(**d)
                    elif cls_name == "ToolMessage":
                        return ToolMessage(**d)
                    else:
                        raise ValueError(f"未知消息类型: {cls_name}")

                # We restore the full history (with tools) to the agent
                messages_with_tools = [dict_to_message(msg) for msg in memory_data["messages_with_tools"]]
                
                # Update agent memory
                memory.chat_memory.messages = messages_with_tools
                
                return "记忆从agent_memory.json读取成功，我回来啦！"
            except Exception as e:
                return f"读取记忆失败: {str(e)}"
        else:
            return "未找到 agent_memory.json 文件"
    
    # Normal Agent Interaction
    try:
        # The agent_executor handles the memory update automatically upon invoke
        response = agent_executor.invoke({"input": user_input})
        return response["output"]
    except Exception as e:
        return f"Error: {str(e)}"
