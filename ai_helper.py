import os
from openai import OpenAI
import json

# Configuration
API_KEY = "sk-d6dc2c0f-6af7-4ce0-bad2-2914c36bec52"
API_BASE = "https://model.in.zhihu.com/v1/"
MODEL_NAME = "doubao-seed-1.6-thinking"

client = OpenAI(
    api_key=API_KEY,
    base_url=API_BASE,
)

def get_ai_response(messages):
    try:
        completion = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            stream=True
        )
        
        full_response = ""
        for chunk in completion:
            if chunk.choices[0].delta.content:
                full_response += chunk.choices[0].delta.content
                
        return full_response
    except Exception as e:
        print(f"Error calling AI: {e}")
        return "Sorry, I am having trouble connecting right now."

def generate_profile_analysis(user_info, qa_responses):
    """
    Generates a profile analysis and tags based on user info and QA responses.
    """
    prompt = f"""
    请根据以下用户信息和他们的恋爱问答，生成一段简短、吸引人的个人简介（summary）和5-8个个性/关系标签（tags）。
    
    用户信息:
    {json.dumps(user_info, indent=2, ensure_ascii=False)}
    
    问答回复:
    {json.dumps(qa_responses, indent=2, ensure_ascii=False)}
    
    请直接返回 JSON 格式，包含以下字段:
    - summary: 字符串，个人简介
    - tags: 字符串列表，标签
    """
    
    messages = [
        {"role": "system", "content": "你是一位专业的婚恋顾问助手。请只输出 JSON。"},
        {"role": "user", "content": prompt}
    ]
    
    response = get_ai_response(messages)
    
    # Simple cleanup to try and get JSON
    try:
        # Sometimes models wrap json in markdown
        if "```json" in response:
            response = response.split("```json")[1].split("```")[0]
        elif "```" in response:
            response = response.split("```")[1].split("```")[0]
            
        return json.loads(response)
    except:
        # Fallback if JSON parsing fails
        return {
            "summary": "A unique individual seeking connection.",
            "tags": ["Sincere", "Looking for Love"]
        }

def chat_with_match(match_persona, user_message, history):
    """
    Simulates a chat with a specific match persona.
    """
    system_prompt = f"""
    You are roleplaying as a dating candidate with the following profile:
    {json.dumps(match_persona, indent=2, ensure_ascii=False)}
    
    Your goal is to have a deep, engaging conversation with the user.
    Be persuasive, charming, and authentic to your persona. 
    Don't be too eager, but be open.
    Occasionally ask questions to get to know the user better.
    """
    
    messages = [{"role": "system", "content": system_prompt}]
    
    # Append limited history to keep context but save tokens
    for msg in history[-10:]: 
        messages.append(msg)
        
    messages.append({"role": "user", "content": user_message})
    
    return get_ai_response(messages)

def generate_daily_report(chat_history):
    """
    Generates a daily report summarizing the conversation.
    """
    prompt = f"""
    Please generate a daily report based on the following chat history.
    Summarize the key topics discussed, the emotional tone, and any insights into the connection.
    
    Chat History:
    {json.dumps(chat_history, indent=2, ensure_ascii=False)}
    """
    
    messages = [
        {"role": "system", "content": "You are a relationship counselor generating a daily summary."},
        {"role": "user", "content": prompt}
    ]
    
    return get_ai_response(messages)

