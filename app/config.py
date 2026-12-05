from functools import lru_cache # needed for caching the settings object, so instantly available on subsequent calls
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config=SettingsConfigDict(env_file='.env',extra='ignore')
    aws_region:str=''
    aws_access_key_id:str=''
    aws_secret_access_key:str=''
    s3_bucket:str=''
    database_url:str=''  # Render PostgreSQL External Database URL
    bedrock_embed_model:str='amazon.titan-embed-text-v2:0'
    bedrock_chat_model:str='amazon.nova-lite-v1:0'
    embed_dim:int=1024
    max_upload_bytes:int=10485760 # max upload size in bytes (10MB)
    pinecone_api_key:str=''
    pinecone_index_name:str='atlas-enterprise-ai-index'
    pinecone_cloud:str='aws'
    pinecone_region:str='us-east-1'
    pinecone_ready_timeout:int=180
    min_relevance:float=0.25 # minimum relevance score for a document to be considered relevant
    hitl_enabled:bool=True # whether to enable human-in-the-loop (HITL) feedback for the AI assistant
    memory_turns:int=6 # number of previous conversation turns to remember for context in the AI assistant


@lru_cache # cache the settings object so that it is instantly available on subsequent calls, if not changing the function signature, the settings object will be reloaded from the .env file on every call, which is not desired
def settings() -> Settings:
    return Settings()