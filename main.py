#Step 1: Extract Schema

from sqlalchemy import create_engine, inspect
import json
from langchain_ollama import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate

db_url = "sqlite:///amazon.db"

engine = create_engine(db_url)
inspector = inspect(engine)

# print(inspector.get_table_names())
# print(inspector.get_columns('customers'))
from langchain_ollama import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate



def extract_schema(db_url):
    engine = create_engine(db_url)
    inspector = inspect(engine)
    schema = {}

    for table_name in inspector.get_table_names():
        columns = inspector.get_columns(table_name)
        schema[table_name] = [col['name'] for col in columns]
    return json.dumps(schema)



#Step 2: Text-to-SQL (Deepseek with Ollama)

def text_to_sql(schema, prompt):
    SYSTEM_PROMPT = """"
    You are an expert SQL generator. Given a databse schema and a user prompt, generate a valid SQL query that answers the prompt. 
    Only use the tables and columns provided in the schema. Ensure the SQL syntax is correct and avoid using any unsupported features. 
    Output only rhe SQL as your response will be directly used to query data from the database. No preamble please.
    """

    prompt_template = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("user", "Schema:\n{schema}\n\n Question: {user_prompt}\n\n SQL Query:")
    ])

    model = OllamaLLM(model="deepseek-r1:8b")

    chain = prompt_template | model

    raw = chain.invoke({"schema": schema, "user_prompt": prompt})
    return raw

schema = extract_schema(db_url)
prompt = "Tell me the names of all the customers"
print(text_to_sql(schema, prompt))