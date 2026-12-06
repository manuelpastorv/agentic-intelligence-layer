"""Fictional scalable organization, with frozen cross-area retrieval expectations."""
import copy
import json
import statistics
import time
from pathlib import Path
from . import org
from .core import LayerError

AREAS=("finance","delivery","procurement","sales","legal","people")
OPEN_AREAS=AREAS[:-1]
DATA={
    "finance":("budget","credits allocated","ledger"),
    "delivery":("capacity","units delivered","milestone"),
    "procurement":("supplier","supply orders","tender"),
    "sales":("pipeline","contract prospects","customer"),
    "legal":("compliance","control reviews","obligation"),
    "people":("staffing","positions assigned","workforce"),
}


def dump(path,obj):
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")


def fixture(path,count=2400):
    if type(count) is not int or count < 60 or count>12000 or count%6:
        raise LayerError("Document count must be a multiple of six between 60 and 12,000.")
    root=Path(path).resolve()
    org.init(root)
    areas={a:["staff"] for a in OPEN_AREAS}
    areas["people"]=["people"]
    policy={"areas":areas,"principals":{"analyst":["staff"],"hr":["people"],"director":["staff","people","restricted"]},
            "document_permissions":{"finance/project-000.md":["restricted"]},
            "aliases":{"presupuesto":["budget"],"proveedor":["supplier"],"capacidad":["capacity"],"cumplimiento":["compliance"]}}
    dump(root/"organization.json",policy)
    meta={}
    per=count//len(AREAS)
    for j,area in enumerate(AREAS):
        d=root/"inbox"/area
        d.mkdir(exist_ok=True)
        topic,unit,tag=DATA[area]
        for i in range(per):
            code=f"ORION-{i:03d}"
            path=f"{area}/project-{i:03d}.md"
            value=(i+1)*13+(j+1)*100
            lines=[
                f"# {area.title()} dossier {code}",
                f"Fictional Orion program, {area} department. Evidence record {code}.",
                f"{code} {topic}: {value} {unit}.",
                f"Reference {area.upper()}-R{i:03d}; accountable fictional team {j+1}.",
            ]
            if i==43 and area in {"finance","delivery"}:
                lines.append(f"{code} agreed delivery target: {25 if area=='finance' else 27} units.")
            if area=="people":
                lines.append(f"Confidential personnel marker HR-SECRET-{i:03d}.")
            if area=="finance" and i==0:
                lines.append("Confidential audit marker RESTRICTED-FINANCE-000.")
            # Several passages per document; varied content and repetitive noise.
            for k in range(30):
                lines.append(f"Section {k+1}. {tag.title()} background for {code}: administrative review, assumptions, process notes and recorded status for business cycle {i%12+1}; item {k*i+1}.")
            (root/"inbox"/path).write_text("\n".join(lines)+"\n",encoding="utf-8")
            meta[path]={"title":f"{area.title()} dossier {code}","observed":f"2026-{i%12+1:02d}-15","kind":"observation","entities":[code],"tags":[topic,tag]}
    dump(root/"metadata.json",meta)
    return {"state":"generated","documents":count,"areas":len(AREAS),"workspace":str(root),"synthetic":True}


def benchmark(path,count=2400):
    if count<1200:
        raise LayerError("Scale benchmark requires at least 1,200 documents.")
    root=Path(path).resolve()
    fixture(root,count)
    per=count//len(AREAS)
    cases=[]
    timings=[]
    def check(name,ok,detail=None):
        cases.append({"case":name,"passed":bool(ok),"detail":detail})
    corpus_bytes=sum(p.stat().st_size for p in (root/"inbox").rglob("*") if p.is_file())
    first=org.sync(root)
    check("full corpus indexed",first["indexed"]==count and first["quarantined"]==0,first["indexed"])
    same=org.sync(root)
    check("zero re-extraction on unchanged corpus",same["unchanged"]==count and same["extracted_passages"]==0,same["extracted_passages"])
    # Frozen known entities distributed across all document positions.
    indices=[1,7,19,43,71,99,127,163,per-2,per-1]
    for i in indices:
        code=f"ORION-{i:03d}"
        started=time.perf_counter()
        result=org.query(root,code+" budget capacity supplier pipeline compliance","analyst",list(OPEN_AREAS),limit=10,entity=code)
        timings.append((time.perf_counter()-started)*1000)
        expected={f"{a}/project-{i:03d}.md" for a in OPEN_AREAS}
        actual={h["path"] for h in result["hits"]}
        # Check the actual source passage and metric, not just the document ID.
        gold={a:f"{code} {DATA[a][0]}: {(i+1)*13+(j+1)*100} {DATA[a][1]}." for j,a in enumerate(OPEN_AREAS)}
        metrics=sum(any(h["area"]==a and phrase in h["quote"] for h in result["hits"]) for a,phrase in gold.items())
        check("cross-area "+code,expected<=actual and metrics==len(OPEN_AREAS) and all(h["area"]!="people" for h in result["hits"]),
              {"expected_documents":len(expected),"retrieved_documents":len(expected&actual),"expected_metric_passages":len(gold),"retrieved_metric_passages":metrics})
    global_packet=org.query(root,"ORION-043","director",limit=24,entity="ORION-043")
    check("unified corpus query without selecting departments",set(global_packet["areas_returned"])==set(AREAS))
    cat=org.catalog(root,"analyst",entity="ORION-043",limit=2)
    cat2=org.catalog(root,"analyst",entity="ORION-043",offset=cat["next_offset"],limit=10)
    check("exact entity catalog across areas",cat["authorized_total"]==5 and len(cat["documents"])+len(cat2["documents"])==5 and cat2["next_offset"] is None)
    doc=org.document(root,"analyst","finance/project-043.md",limit=2)
    check("bounded document pagination and provenance",doc["next_offset"]==2 and org.verify(root,"analyst",doc)["state"]=="structurally_verified")
    for idx,area in enumerate(("finance","delivery")):
        packet=org.query(root,"ORION-043 agreed delivery target","analyst",[area],limit=6,entity="ORION-043")
        citation=next(h for h in packet["hits"] if "agreed delivery target" in h["quote"])
        org.record_claim(root,"analyst",{"id":f"TARGET-{idx}","entity":"ORION-043","metric":"delivery_target","scope":"program",
          "value":25+idx*2,"unit":"units","observed":"2026-08-15","kind":"observation","citation":citation,"supersedes":[]})
    reviewed=org.claims(root,"analyst","ORION-043","delivery_target")
    check("cross-area curated conflict",reviewed["state"]=="conflict" and {x["value"] for x in reviewed["groups"][0]["active"]}=={25,27})
    check("curated claims respect ACL",org.claims(root,"hr","ORION-043","delivery_target")["state"]=="gap")
    secret=org.query(root,"HR-SECRET-007","analyst",["people"])
    check("unauthorized area excluded",secret["state"]=="gap" and not secret["hits"])
    check("unauthorized catalog and document excluded",org.catalog(root,"analyst",areas=["people"])["authorized_total"]==0 and org.document(root,"analyst","people/project-007.md")["state"]=="unavailable")
    hr=org.query(root,"HR-SECRET-007","hr",["people"],limit=2)
    check("authorized confidential source",any(h["path"]=="people/project-007.md" for h in hr["hits"]))
    restricted=org.query(root,"RESTRICTED-FINANCE-000","analyst",["finance"])
    check("document-level ACL",all(h["path"]!="finance/project-000.md" for h in restricted["hits"]))
    director=org.query(root,"RESTRICTED-FINANCE-000","director",["finance"],limit=4)
    check("authorized document-level ACL",any(h["path"]=="finance/project-000.md" for h in director["hits"]))
    q=org.query(root,"presupuesto ORION-043","analyst",["finance"],limit=4)
    check("configured bilingual retrieval",any(h["path"]=="finance/project-043.md" for h in q["hits"]))
    verify=org.verify(root,"analyst",q)
    check("source packet replay",verify["state"]=="structurally_verified",len(verify.get("citations",[])))
    altered=copy.deepcopy(q);altered["hits"][0]["quote"]+=" invented"
    check("tampered quote rejected",org.verify(root,"analyst",altered)["state"]=="rejected")
    check("replay respects current permissions",org.verify(root,"hr",q)["state"]=="rejected")
    old=org.query(root,"ORION-043","analyst",["finance"],limit=2)
    updated=root/"inbox"/"finance"/"project-043.md"
    updated.write_text("# Finance replacement ORION-043\nORION-043 budget revision marker NEW-BUDGET-043: 777 credits.\n",encoding="utf-8")
    new_path=root/"inbox"/"delivery"/"new-project.md"
    new_path.write_text("New delivery program NEBULA-2026 capacity: 14 units.\n",encoding="utf-8")
    (root/"inbox"/"sales"/"project-071.md").unlink()
    delta=org.sync(root)
    check("incremental add/revise/remove",delta["new"]==1 and delta["revised"]==1 and delta["removed"]==1
          and delta["unchanged"]==count-2,{"new":delta["new"],"revised":delta["revised"],"removed":delta["removed"],"unchanged":delta["unchanged"]})
    revised_claim=org.claims(root,"analyst","ORION-043","delivery_target")
    check("source revision retires old curated claim",revised_claim["state"]=="evidence" and len(revised_claim["groups"][0]["historical_revisions"])==1)
    recent=org.query(root,"NEW-BUDGET-043","analyst",["finance"],limit=2)
    check("updated source queryable",any("777 credits" in h["quote"] for h in recent["hits"]))
    nebula=org.query(root,"NEBULA-2026","analyst",["delivery"],limit=2)
    check("new source queryable",any(h["path"]=="delivery/new-project.md" for h in nebula["hits"]))
    check("removed source not returned",all(h["path"]!="sales/project-071.md" for h in org.query(root,"ORION-071","analyst",["sales"],limit=12)["hits"]))
    hist=org.history(root,"analyst","finance/project-043.md")
    check("revision history retained",len(hist["versions"])==2)
    oldstate=org.verify(root,"analyst",old)
    check("historical citation remains labeled",oldstate["state"]=="structurally_verified" and any(c["state"]=="historical" for c in oldstate["citations"]))
    pol=org.policy(root)
    pol["document_permissions"]["finance/project-043.md"]=["restricted"]
    dump(root/"organization.json",pol)
    check("policy revocation effective without reindex",org.verify(root,"analyst",old)["state"]=="rejected"
          and all(h["path"]!="finance/project-043.md" for h in org.query(root,"NEW-BUDGET-043","analyst",["finance"],limit=3)["hits"]))
    # Unknown and unauthorized are both gap/partial; no raw content disclosure.
    check("missing evidence abstention",org.query(root,"ZXQUNIQUE987654321","analyst")["state"]=="gap")
    failed=sum(not x["passed"] for x in cases)
    return {"state":"passed" if failed==0 else "failed","passed":len(cases)-failed,"failed":failed,"document_count":count,
            "areas":len(AREAS),"corpus_bytes":corpus_bytes,"initial_passages":first["extracted_passages"],"initial_sync_ms":first["elapsed_ms"],
            "no_change_sync_ms":same["elapsed_ms"],"incremental_sync_ms":delta["elapsed_ms"],
            "query_median_ms":round(statistics.median(timings),2),"query_max_ms":round(max(timings),2),
            "query_samples":len(timings),"cases":cases,
            "limits":"Synthetic generated text corpus; timing is local hardware-specific. This measures retrieval, revision, citation and ACL behavior, not LLM reasoning quality or authenticated multiuser isolation."}
