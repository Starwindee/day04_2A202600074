from langchain_azure_ai.chat_models import AzureAIOpenAIApiChatModel
from dotenv import load_dotenv
load_dotenv()
import os

llm = AzureAIOpenAIApiChatModel(
    endpoint="https://models.inference.ai.azure.com",
    credential=os.getenv("OPENAI_API_KEY"),
    model="gpt-4o"   
)

print(llm.invoke("How are you?").content)