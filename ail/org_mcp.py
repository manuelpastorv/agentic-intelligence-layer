"""Read-only organizational MCP interface bound to one configured local principal."""
import argparse
import json
import sys
from . import org
from .core import LayerError
from .mcp_server import handle as basic_handle

TOOLS=[
    {"name":"org_query","description":"Search the whole authorized organizational snapshot and return bounded source passages. Repeat areas to compare departments.",
     "inputSchema":{"type":"object","properties":{"question":{"type":"string"},"areas":{"type":"array","items":{"type":"string"}},"observed_before":{"type":"string"},"entity":{"type":"string"},"limit":{"type":"integer","minimum":1,"maximum":24}},"required":["question"],"additionalProperties":False}},
    {"name":"org_verify","description":"Verify a source packet by re-extracting quotes and checking current permissions. This is not semantic verification.",
     "inputSchema":{"type":"object","properties":{"packet":{"type":"object"}},"required":["packet"],"additionalProperties":False}},
    {"name":"org_status","description":"Check authorized corpus counts and last synchronization.",
     "inputSchema":{"type":"object","properties":{},"additionalProperties":False}},
    {"name":"org_claims","description":"Look up reviewed, source-pinned claims by exact entity and metric, including conflicts and historical revisions.",
     "inputSchema":{"type":"object","properties":{"entity":{"type":"string"},"metric":{"type":"string"},"scope":{"type":"string"},"as_of":{"type":"string"}},"required":["entity","metric"],"additionalProperties":False}},
    {"name":"org_catalog","description":"Enumerate authorized current documents and exact entity metadata across departments, with pagination.",
     "inputSchema":{"type":"object","properties":{"areas":{"type":"array","items":{"type":"string"}},"entity":{"type":"string"},"kind":{"type":"string"},"observed_before":{"type":"string"},"offset":{"type":"integer"},"limit":{"type":"integer"}},"additionalProperties":False}},
    {"name":"org_document","description":"Read bounded passages from an accessible current or historical document revision.",
     "inputSchema":{"type":"object","properties":{"document_path":{"type":"string"},"version_id":{"type":"integer"},"offset":{"type":"integer"},"limit":{"type":"integer"}},"required":["document_path"],"additionalProperties":False}},
    {"name":"org_history","description":"List revisions of a currently accessible document.",
     "inputSchema":{"type":"object","properties":{"document":{"type":"string"}},"required":["document"],"additionalProperties":False}},
]


def handle(message,workspace,principal):
    if not isinstance(message,dict):
        return {"jsonrpc":"2.0","id":None,"error":{"code":-32600,"message":"Invalid request"}}
    if "id" not in message:
        return None
    method=message.get("method")
    response={"jsonrpc":"2.0","id":message["id"]}
    if method=="initialize":
        r=basic_handle(message,workspace)
        if "result" in r:
            r["result"]["serverInfo"]={"name":"agentic-organization-intelligence","version":"0.2.0"}
        return r
    if method=="ping":
        return {**response,"result":{}}
    if method=="tools/list":
        return {**response,"result":{"tools":TOOLS}}
    if method!="tools/call":
        return {**response,"error":{"code":-32601,"message":"Method not found"}}
    try:
        payload=message.get("params",{})
        name,args=payload.get("name"),payload.get("arguments",{})
        if not isinstance(args,dict):
            raise LayerError("Invalid arguments.")
        if name=="org_query" and set(args)<={"question","areas","observed_before","limit","entity"} and isinstance(args.get("question"),str):
            value=org.query(workspace,principal=principal,**args)
        elif name=="org_claims" and set(args)<={"entity","metric","scope","as_of"} and isinstance(args.get("entity"),str) and isinstance(args.get("metric"),str):
            value=org.claims(workspace,principal=principal,**args)
        elif name=="org_catalog" and set(args)<={"areas","entity","kind","observed_before","offset","limit"}:
            value=org.catalog(workspace,principal=principal,**args)
        elif name=="org_document" and set(args)<={"document_path","version_id","offset","limit"} and isinstance(args.get("document_path"),str):
            value=org.document(workspace,principal=principal,**args)
        elif name=="org_verify" and set(args)=={"packet"} and isinstance(args["packet"],dict):
            value=org.verify(workspace,principal,args["packet"])
        elif name=="org_status" and not args:
            value=org.status(workspace,principal)
        elif name=="org_history" and set(args)=={"document"} and isinstance(args["document"],str):
            value=org.history(workspace,principal,args["document"])
        else:
            raise LayerError("Unknown tool or invalid arguments; principal is server-bound.")
        return {**response,"result":{"content":[{"type":"text","text":json.dumps(value,ensure_ascii=False)}],"isError":False}}
    except (LayerError,ValueError,TypeError,AttributeError,OSError) as exc:
        return {**response,"result":{"content":[{"type":"text","text":str(exc)}],"isError":True}}


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--workspace",required=True)
    p.add_argument("--principal",required=True)
    a=p.parse_args()
    for line in sys.stdin:
        try:
            r=handle(json.loads(line),a.workspace,a.principal)
        except ValueError:
            r={"jsonrpc":"2.0","id":None,"error":{"code":-32700,"message":"Invalid JSON"}}
        if r is not None:
            print(json.dumps(r,ensure_ascii=False),flush=True)


if __name__=="__main__":
    main()
