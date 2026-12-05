from app.observability import trace
from typing import TypedDict,Any # for defining the State type for the state machine, any for the principal type
from langgraph.graph import StateGraph,START,END
from app.aws import embed,answer # embed will convert text into vector embeddings, answer will generate an answer based on the quesn and evidence
from app.vector import search
from app.config import settings
from app.guardrails import check_input,check_output


class State(TypedDict,total=False):
    question:str
    principal:Any # info about user, like user id rolle, groups, etc.
    passages:list # relevant passages retrieved from the vector database pinecone
    answer:str
    sources:list # whatever sources we want to return to the user, like document title, page number, excerpt, etc.
    status:str # 'answered' or 'no_evidence'
    history:list # prior messages in the conversation, each message is a dict with 'role' and 'content' keys, e.g., {'role':'user','content':'What is the capital of France?'}


@trace("guard")
def guard(s): return {'question':check_input(s['question'])} # guardrails node [i/p guardrails]


@trace("retrieve")
def retrieve(s): # here we will retrieve the relevant passages from the vector database (e.g., Pinecone) based on the user's question 
    p=s['principal']
    # Include the most recent user question for short follow-ups such as 'summarize that'.
    prior_questions=[m['content'] for m in s.get('history',[]) if m['role']=='user']
    query=(prior_questions[-1]+'\nFollow-up: '+s['question']) if prior_questions else s['question']
    hits=search(p.tenant,embed(query),p.groups,p.subject)
    hits=[h for h in hits if h['score']>=settings().min_relevance]
    sources=[{'index':i+1,'document_id':h['metadata'].get('document_id',''),'title':h['metadata'].get('title',''), 'page':h['metadata'].get('page',1),'excerpt':h['metadata'].get('text','')[:320]} for i,h in enumerate(hits)]
    return {'passages':hits,'sources':sources}


# here we will route the flow based on whether we have any relevant passages or not. If we have passages, we will go to the generate node, otherwise we will go to the no_evidence node.
def route(s): return 'generate' if s['passages'] else 'no_evidence'

# Decide whether to generate an answer or return no evidence based on the presence of relevant passages. If there are relevant passages, we will generate an answer using the answer function, otherwise we will return a message indicating that no evidence was found.
@trace("no_evidence")
def no_evidence(s): return {'answer':'I could not find supporting evidence in documents you are authorized to access.','status':'no_evidence'}

# Generate an answer based on the user's question and the retrieved evidence. The answer function will use the question, the evidence, and any prior conversation history to generate a response. The generated answer will be returned along with a status indicating that the question was answered.
@trace("generate")
def generate(s):
    evidence='\n\n'.join(f'[{i+1}] {h["metadata"].get("title", "Document")}, page {h["metadata"].get("page",1)}: {h["metadata"].get("text", "")}' for i,h in enumerate(s['passages']))
    return {'answer':answer(s['question'],evidence,s.get('history',[])),'status':'answered'}


# Validate the generated answer to ensure it does not contain any sensitive information. If the answer contains sensitive information, we will return a message indicating that the response was blocked by the sensitive-data output guardrail. Otherwise, we will return the answer as is.
@trace("validate")
def validate(s): return {'answer':check_output(s['answer'])}


# final graph
def make_graph():
    g=StateGraph(State)
    for name,fn in [('guard',guard),('retrieve',retrieve),('no_evidence',no_evidence),('generate',generate),('validate',validate)]:g.add_node(name,fn)
    g.add_edge(START,'guard');g.add_edge('guard','retrieve')
    g.add_conditional_edges('retrieve',route,{'generate':'generate','no_evidence':'no_evidence'})
    g.add_edge('generate','validate');g.add_edge('validate',END);g.add_edge('no_evidence',END)
    return g.compile()



graph=make_graph()


# invoke our entiree graph with a single call. This will take the principal, question, and history as input and return the answer, sources, and status as output.
@trace("chat")
def chat(p,question,history=None):
    r=graph.invoke({'principal':p,'question':question,'history':history or []})
    return {'answer':r['answer'],'sources':r.get('sources',[]),'status':r.get('status','answered')}