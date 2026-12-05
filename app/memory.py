import uuid
from app.db import connection
from app.config import settings

# we are loading the previous conversation history from the database. We will load the last N turns of the conversation, where N is specified in the settings. Each turn consists of a user message and an assistant message. We will return a list of messages, each message is a dict with 'role' and 'content' keys, e.g., {'role':'user','content':'What is the capital of France?'}
def history(tenant: str, conversation_id: uuid.UUID):
    with connection() as conn:
        rows = conn.execute("""SELECT role,content FROM (
            SELECT id,role,content,created_at FROM chat_messages
            WHERE tenant_id=%s AND conversation_id=%s ORDER BY id DESC LIMIT %s
        ) recent ORDER BY id ASC""", (tenant,conversation_id,settings().memory_turns*2)).fetchall()
    return rows

# save chat messages to the database. We will save the user message and the assistant message as two separate rows in the chat_messages table. The role column will be 'user' for the user message and 'assistant' for the assistant message. The content column will contain the text of the message.
def save_turn(tenant: str, conversation_id: uuid.UUID, question: str, response: str):
    with connection() as conn:
        conn.execute("""INSERT INTO chat_messages(tenant_id,conversation_id,role,content)
                        VALUES (%s,%s,'user',%s),(%s,%s,'assistant',%s)""",
                     (tenant,conversation_id,question,tenant,conversation_id,response))

# here we will list the chat messages for a given tenant and conversation_id. We will return a list of messages, each message is a dict with 'role' and 'content' keys, e.g., {'role':'user','content':'What is the capital of France?'}
def list_messages(tenant: str, conversation_id: uuid.UUID):
    with connection() as conn:
        return conn.execute("""SELECT role,content,created_at FROM chat_messages
          WHERE tenant_id=%s AND conversation_id=%s ORDER BY id ASC LIMIT 100""",
          (tenant,conversation_id)).fetchall()