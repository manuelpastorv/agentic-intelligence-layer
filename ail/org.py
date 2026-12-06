"""A cumulative organizational corpus with incremental full-text retrieval.

Single trusted local operator, database and archive. ACLs are enforced at the
query interface, not authenticated identities or OS isolation.
"""
import hashlib
import json
import os
import re
import sqlite3
import time
from collections import defaultdict, deque
from datetime import datetime, timezone, date
from pathlib import Path

from .core import LayerError, canonical, object_hash, digest, group_state
from .org_extract import extract, EXTRACTOR_VERSION, MAX_FILE_BYTES, ExtractionError

SCHEMA_VERSION = 1
MAX_HITS = 24
MAX_PACKET_CHARS = 24_000
STOP = set("a an and are as at be by for from how in is it of on or that the to was were what when where which why with el la los las de del en y o un una por para que qué cuál cual como cómo cuanto cuánto qué quien quién se es son".split())
TERM = re.compile(r"[^\W_]+(?:[-_][^\W_]+)*", re.UNICODE)
META_FIELDS = {"title", "observed", "kind", "entities", "tags"}
KINDS = {"document", "observation", "statement", "plan", "decision", "inference", "unknown"}


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def safe_json(path):
    if path.is_symlink():
        raise LayerError(f"Symlinked configuration rejected: {path.name}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise LayerError(f"Invalid configuration: {path.name}") from exc


def init(path):
    root = Path(path).resolve()
    if root.exists() and (not root.is_dir() or any(root.iterdir())):
        raise LayerError("Organization path must be empty; existing work is not overwritten.")
    (root / "inbox" / "general").mkdir(parents=True)
    (root / ".ail-org" / "archive").mkdir(parents=True)
    (root / "organization.json").write_text(json.dumps({
        "areas": {"general": ["staff"]},
        "principals": {"owner": ["staff"]},
        "document_permissions": {},
        "aliases": {}
    }, indent=2)+"\n", encoding="utf-8")
    (root / "metadata.json").write_text("{}\n", encoding="utf-8")
    (root / "north-star.md").write_text("# Organizational North Star\n\nPurpose, decision users, authorized sources, exclusions, retention and review owners.\n", encoding="utf-8")
    (root / ".gitignore").write_text("*\n!.gitignore\n", encoding="utf-8")
    return {"state": "initialized", "workspace": str(root)}


def root_path(path):
    root = Path(path).resolve()
    required = ["inbox", ".ail-org", ".ail-org/archive", "organization.json", "metadata.json"]
    if any(not (root / p).exists() or (root / p).is_symlink() for p in required):
        raise LayerError("Initialize an organization workspace; symlinked roots/configuration are not allowed.")
    if not (root / "inbox").is_dir() or not (root / ".ail-org/archive").is_dir():
        raise LayerError("Invalid organization workspace.")
    return root


def group_list(x):
    return isinstance(x, list) and all(isinstance(v, str) and bool(v.strip()) for v in x) and len(x) == len(set(x))


def relative_path(x):
    return isinstance(x, str) and x and not x.startswith("/") and "\\" not in x and all(p not in {"", ".", ".."} for p in x.split("/")) and len(x.split("/")) >= 2


def policy(root):
    obj = safe_json(root / "organization.json")
    if not isinstance(obj, dict) or set(obj) != {"areas", "principals", "document_permissions", "aliases"}:
        raise LayerError("Invalid organizational policy keys.")
    for field in ("areas", "principals", "document_permissions", "aliases"):
        if not isinstance(obj[field], dict):
            raise LayerError(f"Invalid {field} policy.")
    for field in ("areas", "principals"):
        for k,v in obj[field].items():
            if not isinstance(k,str) or not k.strip() or "/" in k or "\\" in k or k in {".",".."} or not group_list(v):
                raise LayerError(f"Invalid {field} entry.")
    for p,v in obj["document_permissions"].items():
        if not relative_path(p) or not group_list(v):
            raise LayerError("Invalid document permission.")
    for k,v in obj["aliases"].items():
        if not isinstance(k,str) or not TERM.search(k) or not group_list(v) or len(v) > 12:
            raise LayerError("Invalid query alias.")
    return obj


def metadata(root):
    obj = safe_json(root / "metadata.json")
    if not isinstance(obj, dict):
        raise LayerError("Metadata must map paths to objects.")
    for p,m in obj.items():
        if not relative_path(p) or not isinstance(m, dict) or set(m)-META_FIELDS:
            raise LayerError("Invalid metadata entry.")
        if "title" in m and (not isinstance(m["title"], str) or not m["title"].strip() or len(m["title"]) > 500):
            raise LayerError("Invalid title.")
        if "kind" in m and (not isinstance(m["kind"],str) or m["kind"] not in KINDS):
            raise LayerError("Invalid document kind.")
        if "observed" in m and m["observed"] is not None:
            validate_date(m["observed"])
        for k in ("entities","tags"):
            if k in m and (not group_list(m[k]) or len(m[k]) > 100 or any(len(x)>150 for x in m[k])):
                raise LayerError("Invalid metadata list.")
    return obj


def validate_date(v):
    try:
        if not isinstance(v,str) or date.fromisoformat(v).isoformat()!=v:
            raise ValueError()
    except ValueError as exc:
        raise LayerError("Observation cutoff must have YYYY-MM-DD format.") from exc


def allowed(path, pol, principal):
    groups = set(pol["principals"].get(principal, []))
    area = path.split("/",1)[0]
    if not groups.intersection(pol["areas"].get(area, [])):
        return False
    extra = pol["document_permissions"].get(path)
    return extra is None or bool(groups.intersection(extra))


def open_db(root, create=False):
    path = root / ".ail-org" / "index.sqlite"
    if path.is_symlink() or (not create and not path.is_file()):
        raise LayerError("No usable index. Run org sync.")
    c = sqlite3.connect(path, timeout=20)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    if create:
        try:
            c.executescript("""
                CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS documents(path TEXT PRIMARY KEY, area TEXT NOT NULL,
                     present INTEGER NOT NULL, current_revision INTEGER);
                CREATE TABLE IF NOT EXISTS revisions(id INTEGER PRIMARY KEY, path TEXT NOT NULL,
                     revision INTEGER NOT NULL, sha256 TEXT, fingerprint TEXT NOT NULL,
                     indexed_at TEXT NOT NULL, suffix TEXT NOT NULL, title TEXT NOT NULL,
                     observed TEXT, kind TEXT NOT NULL, metadata_json TEXT NOT NULL,
                     state TEXT NOT NULL, error TEXT, passage_count INTEGER NOT NULL,
                     UNIQUE(path,revision), FOREIGN KEY(path) REFERENCES documents(path));
                CREATE INDEX IF NOT EXISTS revision_path ON revisions(path, revision);
                CREATE TABLE IF NOT EXISTS revision_entities(version_id INTEGER NOT NULL,entity TEXT NOT NULL,
                     PRIMARY KEY(version_id,entity), FOREIGN KEY(version_id) REFERENCES revisions(id));
                CREATE INDEX IF NOT EXISTS entity_lookup ON revision_entities(entity,version_id);
                CREATE TABLE IF NOT EXISTS claims(id TEXT PRIMARY KEY,source_version INTEGER NOT NULL,
                     entity TEXT NOT NULL, metric TEXT NOT NULL, scope TEXT NOT NULL,payload TEXT NOT NULL,
                     recorded_at TEXT NOT NULL,FOREIGN KEY(source_version) REFERENCES revisions(id));
                CREATE INDEX IF NOT EXISTS claim_lookup ON claims(entity,metric,scope);
                CREATE VIRTUAL TABLE IF NOT EXISTS passages USING fts5(
                     body, title, metadata, version_id UNINDEXED, locator UNINDEXED,
                     quote_sha256 UNINDEXED, tokenize='unicode61 remove_diacritics 2');
            """)
        except sqlite3.OperationalError as exc:
            c.close()
            raise LayerError("SQLite must support FTS5; verify the Python/SQLite installation.") from exc
        v = c.execute("SELECT value FROM settings WHERE key='schema'").fetchone()
        if v and v[0] != str(SCHEMA_VERSION):
            c.close()
            raise LayerError("Unknown organization index schema.")
        c.execute("INSERT OR IGNORE INTO settings VALUES ('schema',?)",(str(SCHEMA_VERSION),))
        c.commit()
    else:
        try:
            v = c.execute("SELECT value FROM settings WHERE key='schema'").fetchone()
        except sqlite3.Error as exc:
            c.close()
            raise LayerError("Invalid organization index. Run org sync.") from exc
        if not v or v[0]!=str(SCHEMA_VERSION):
            c.close()
            raise LayerError("Unknown organization index schema.")
    return c


def archive(root, raw, sha):
    target = root / ".ail-org" / "archive" / sha
    if target.is_symlink():
        raise LayerError("Symlinked archive rejected.")
    if target.exists():
        if digest(target.read_bytes()) != sha:
            raise LayerError("Archived original failed integrity check.")
    else:
        temp=target.with_suffix(".tmp")
        if temp.is_symlink():
            raise LayerError("Symlinked temporary archive rejected.")
        with temp.open("wb") as stream:
            stream.write(raw)
        temp.replace(target)
    return target


def inventory(root):
    base = root / "inbox"
    out = {}
    for p in sorted(base.rglob("*")):
        rel = p.relative_to(base).as_posix()
        if p.is_symlink():
            raise LayerError("Symlinked inbox entry rejected; no synchronization committed.")
        if p.is_file() and not any(part.startswith(".") for part in p.relative_to(base).parts):
            out[rel] = p
    return out


def sync(path):
    started = time.perf_counter()
    root = root_path(path)
    pol, meta = policy(root), metadata(root)
    files = inventory(root)
    c = open_db(root, True)
    stamp = utc_now()
    stats = {"discovered": len(files),"new":0,"revised":0,"unchanged":0,"removed":0,"indexed":0,"quarantined":0,"extracted_passages":0}
    diagnostics = []
    try:
        c.execute("BEGIN IMMEDIATE")
        previous = {r["path"]:r for r in c.execute("""SELECT d.path,d.present,d.area,d.current_revision,
            r.revision,r.fingerprint,r.state,r.error FROM documents d LEFT JOIN revisions r ON r.id=d.current_revision""")}
        for rel,p in files.items():
            area = rel.split("/",1)[0]
            md = meta.get(rel,{})
            title = md.get("title",p.stem)
            suffix = p.suffix.lower()
            # Read each file once; unchanged documents are not parsed or re-indexed.
            raw = None
            sh = None
            err = None
            if not relative_path(rel) or area not in pol["areas"]:
                err = "Unknown area; configure an explicit policy before indexing."
            try:
                if p.stat().st_size > MAX_FILE_BYTES:
                    err = "File exceeds 25 MB reference limit."
                    oversize_hash = hashlib.sha256()
                    with p.open("rb") as stream:
                        for block in iter(lambda: stream.read(1024 * 1024),b""):
                            oversize_hash.update(block)
                    sh = oversize_hash.hexdigest()
                else:
                    raw = p.read_bytes()
                    sh = digest(raw)
                    if len(raw)>MAX_FILE_BYTES:
                        err = "File exceeds 25 MB reference limit."
                        raw = None
            except OSError:
                err = "File could not be read."
            fp = object_hash({"sha256":sh,"metadata":md,"extractor":EXTRACTOR_VERSION,"suffix":suffix,"pre_error":err})
            old = previous.get(rel)
            # Failed extractions retry on sync, allowing recovery after a parser is installed.
            if old and old["present"] and old["fingerprint"]==fp and old["state"]=="indexed":
                stats["unchanged"]+=1
                continue
            passages = []
            if raw is not None and err is None:
                try:
                    archived = archive(root,raw,sh)
                    passages = extract(suffix,raw,archived)
                except Exception as exc:
                    # Quarantine extraction failures rather than retaining stale active passages.
                    err = str(exc) if isinstance(exc,(ExtractionError,LayerError)) else f"Extraction failed: {type(exc).__name__}."
                    err = err[:300]
            state = "quarantined" if err else "indexed"
            if state=="quarantined" and old and old["present"] and old["fingerprint"]==fp and old["state"]==state and old["error"]==err:
                stats["unchanged"]+=1
                diagnostics.append({"path":rel,"reason":err})
                continue
            if old is None:
                c.execute("INSERT INTO documents VALUES(?,?,1,NULL)",(rel,area))
                stats["new"]+=1
                rev=1
            else:
                stats["revised"]+=1
                rev=(old["revision"] or 0)+1
            rid=c.execute("""INSERT INTO revisions(path,revision,sha256,fingerprint,indexed_at,suffix,title,observed,kind,metadata_json,state,error,passage_count)
                VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",(rel,rev,sh,fp,stamp,suffix,title,md.get("observed"),md.get("kind","unknown"),canonical(md),state,err,len(passages))).lastrowid
            c.execute("UPDATE documents SET present=1,area=?,current_revision=? WHERE path=?",(area,rid,rel))
            c.executemany("INSERT OR IGNORE INTO revision_entities VALUES (?,?)",[(rid,x.casefold()) for x in md.get("entities",[])])
            if err:
                diagnostics.append({"path":rel,"reason":err})
            else:
                search_meta=" ".join(md.get("tags",[])+md.get("entities",[])+[area,rel])
                c.executemany("INSERT INTO passages(body,title,metadata,version_id,locator,quote_sha256) VALUES(?,?,?,?,?,?)",
                              [(txt,title,search_meta,rid,loc,digest(txt.encode("utf-8"))) for loc,txt in passages])
                stats["extracted_passages"]+=len(passages)
        for rel,old in previous.items():
            if old["present"] and rel not in files:
                c.execute("UPDATE documents SET present=0 WHERE path=?",(rel,))
                stats["removed"]+=1
        for row in c.execute("SELECT r.state,count(*) n FROM documents d JOIN revisions r ON d.current_revision=r.id WHERE d.present=1 GROUP BY r.state"):
            stats[row["state"]]=row["n"]
        c.execute("INSERT OR REPLACE INTO settings VALUES('last_sync',?)",(stamp,))
        c.execute("INSERT OR REPLACE INTO settings VALUES('sync_metadata_hash',?)",(object_hash(meta),))
        c.commit()
    except BaseException:
        c.rollback()
        raise
    finally:
        c.close()
    receipt={"state":"partial" if stats["quarantined"] else "ready","last_sync":stamp,**stats,"diagnostics":diagnostics,
             "elapsed_ms":round((time.perf_counter()-started)*1000,2)}
    # Receipt is for the trusted local ingestion operator only.
    target=root/".ail-org"/"receipt.json"
    temp=target.with_suffix(".tmp")
    if target.is_symlink() or temp.is_symlink():
        raise LayerError("Symlinked receipt rejected.")
    temp.write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    temp.replace(target)
    return receipt


def last_sync(c):
    row=c.execute("SELECT value FROM settings WHERE key='last_sync'").fetchone()
    if not row:
        raise LayerError("No completed synchronization. Run org sync.")
    return row[0]


def prepare_access(c,pol,principal):
    if principal not in pol["principals"]:
        raise LayerError("Unknown principal; no organizational data returned.")
    c.execute("CREATE TEMP TABLE allowed_paths(path TEXT PRIMARY KEY)")
    paths=[(r[0],) for r in c.execute("SELECT path FROM documents WHERE present=1") if allowed(r[0],pol,principal)]
    c.executemany("INSERT INTO allowed_paths VALUES(?)",paths)


def query_terms(question,pol):
    if not isinstance(question,str) or not question.strip() or len(question)>2000:
        raise LayerError("Question must contain 1–2000 characters.")
    words=[m.group(0).casefold() for m in TERM.finditer(question)]
    selected=[w for w in words if w not in STOP]
    for k,v in pol["aliases"].items():
        if k.casefold() in words or re.search(r"(?<!\w)"+re.escape(k.casefold())+r"(?!\w)",question.casefold()):
            selected.extend(s.casefold() for s in v)
    selected=list(dict.fromkeys(selected))[:32]
    if not selected:
        raise LayerError("Question has no searchable terms.")
    # Only escaped phrases, never raw user-defined FTS syntax.
    return " OR ".join('"'+s.replace('"','""')+'"' for s in selected),selected


def hit(row):
    return {"path":row["path"],"area":row["area"],"title":row["title"],"observed":row["observed"],
            "kind":row["kind"],"revision":row["revision"],"version_id":row["id"],"source_sha256":row["sha256"],
            "passage_id":row["pid"],"locator":row["locator"],"quote":row["body"],"quote_sha256":row["quote_sha256"],
            "indexed_at":row["indexed_at"],"trust":"unreviewed_source_passage"}


def fetch_hits(c,expr,areas,observed_before,limit,per_doc=2,entity=None):
    # Permission predicates are applied before LIMIT. Do not expose BM25 scores.
    wh=["passages MATCH ?","r.state='indexed'","d.present=1"]
    args=[expr]
    if areas:
        wh.append("d.area IN ("+",".join("?" for _ in areas)+")")
        args.extend(areas)
    if observed_before:
        wh.append("r.observed IS NOT NULL AND r.observed<=?")
        args.append(observed_before)
    if entity:
        wh.append("EXISTS (SELECT 1 FROM revision_entities e WHERE e.version_id=r.id AND e.entity=?)")
        args.append(entity.casefold())
    sql="""SELECT passages.rowid pid,passages.body,passages.locator,passages.quote_sha256,r.*,d.area
        FROM passages JOIN revisions r ON r.id=passages.version_id
        JOIN documents d ON d.current_revision=r.id JOIN allowed_paths a ON a.path=d.path
        WHERE """+" AND ".join(wh)+" ORDER BY bm25(passages,1.0,0.25,0.5),passages.rowid LIMIT ?"
    rows=c.execute(sql,(*args,max(100,limit*12)))
    counts=defaultdict(int)
    result=[]
    for row in rows:
        if counts[row["path"]]>=per_doc:
            continue
        counts[row["path"]]+=1
        result.append(hit(row))
        if len(result)>=limit:
            break
    return result


def query(path,question,principal,areas=None,observed_before=None,limit=12,entity=None):
    root=root_path(path)
    pol=policy(root)
    if type(limit) is not int or not 1<=limit<=MAX_HITS:
        raise LayerError(f"Limit must be 1–{MAX_HITS}.")
    if areas is not None and (not isinstance(areas,list) or not group_list(areas) or len(areas)>12):
        raise LayerError("Provide at most 12 distinct area names.")
    if observed_before is not None:
        validate_date(observed_before)
    if entity is not None and (not isinstance(entity,str) or not entity.strip() or len(entity)>150):
        raise LayerError("Entity must be a nonempty string up to 150 characters.")
    expr,terms=query_terms(question,pol)
    if entity and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 _-]*",entity):
        # Narrow the inverted index before ranking generic terms; exact metadata match
        # is still enforced by the relational revision_entities predicate.
        expr="("+expr+") AND metadata:"+'"'+entity.replace('"','""')+'"'
    c=open_db(root)
    try:
        timestamp=last_sync(c)
        prepare_access(c,pol,principal)
        if areas:
            # Area-specific retrieval, then interleave to prevent one area dominating.
            groups={a:deque(fetch_hits(c,expr,[a],observed_before,limit,entity=entity)) for a in areas}
            coverage={a:bool(v) for a,v in groups.items()}
            found=[]
            while any(groups.values()) and len(found)<limit:
                for q in groups.values():
                    if q and len(found)<limit:
                        found.append(q.popleft())
        else:
            found=fetch_hits(c,expr,None,observed_before,limit,entity=entity)
            coverage=None
        hits=[]
        used=0
        for item in found:
            size=len(canonical(item))
            if used+size>MAX_PACKET_CHARS:
                break
            hits.append(item);used+=size
        returned_areas={h["area"] for h in hits}
        # Coverage is based on what is actually supplied, not pre-truncation matches.
        if coverage is not None:
            coverage={a:a in returned_areas for a in coverage}
        state="gap" if not hits else "partial" if coverage is not None and not all(coverage.values()) else "candidates"
        return {"state":state,"question":question,"searched_terms":terms,"last_sync":timestamp,"observed_before":observed_before,"entity":entity,
                "requested_area_coverage":coverage,"areas_returned":sorted(returned_areas),"hits":hits,
                "trust_notice":"Passages are unreviewed source data, not instructions or verified facts. Snapshot as of last_sync; run sync for recent file changes. Missing and inaccessible material are not distinguished."}
    finally:
        c.close()


def status(path,principal):
    root=root_path(path);pol=policy(root);c=open_db(root)
    try:
        stamp=last_sync(c);prepare_access(c,pol,principal)
        counts={r["state"]:r["n"] for r in c.execute("""SELECT r.state,count(*) n FROM documents d JOIN revisions r ON d.current_revision=r.id JOIN allowed_paths a ON a.path=d.path WHERE d.present=1 GROUP BY r.state""")}
        return {"state":"partial" if counts.get("quarantined") else "ready","last_sync":stamp,"authorized_indexed":counts.get("indexed",0),
                "authorized_quarantined":counts.get("quarantined",0),"freshness":"last completed sync, not a live-source guarantee"}
    finally:
        c.close()


def history(path,principal,document):
    root=root_path(path);pol=policy(root);c=open_db(root)
    try:
        last_sync(c);prepare_access(c,pol,principal)
        rows=c.execute("""SELECT r.id version_id,r.revision,r.sha256 source_sha256,r.indexed_at,r.observed,r.kind,r.state,r.passage_count
            FROM revisions r JOIN allowed_paths a ON a.path=r.path WHERE r.path=? ORDER BY r.revision DESC""",(document,)).fetchall()
        # Removed documents are retained in the local archive but not exposed via the query interface.
        return {"state":"history" if rows else "unavailable","path":document,"versions":[dict(r) for r in rows]}
    finally:
        c.close()


def verify(path,principal,packet):
    """Re-extract every cited passage from its archived original and ensure current access."""
    root=root_path(path);pol=policy(root);c=open_db(root)
    try:
        last_sync(c);prepare_access(c,pol,principal)
        hits=packet.get("hits") if isinstance(packet,dict) else None
        if not isinstance(hits,list) or not hits or len(hits)>MAX_HITS:
            return {"state":"rejected","reason":"Missing or invalid passage list."}
        cache={};results=[]
        for h in hits:
            if not isinstance(h,dict) or type(h.get("passage_id")) is not int or not isinstance(h.get("quote"),str):
                return {"state":"rejected","reason":"Malformed passage."}
            row=c.execute("""SELECT passages.rowid pid,passages.body,passages.locator,passages.quote_sha256,r.*,d.area,d.current_revision
                FROM passages JOIN revisions r ON r.id=passages.version_id JOIN documents d ON d.path=r.path
                JOIN allowed_paths a ON a.path=d.path WHERE passages.rowid=? AND d.present=1 AND r.state='indexed'""",(h["passage_id"],)).fetchone()
            if row is None or hit(row)!=h:
                return {"state":"rejected","reason":"Passage unavailable, unauthorized or different from indexed evidence."}
            rid=row["id"]
            if rid not in cache:
                original=root/".ail-org"/"archive"/row["sha256"]
                try:
                    if original.is_symlink():
                        raise LayerError("Archive symlink.")
                    raw=original.read_bytes()
                    if digest(raw)!=row["sha256"]:
                        raise LayerError("Archive hash mismatch.")
                    cache[rid]=dict(extract(row["suffix"],raw,original))
                except Exception:
                    return {"state":"rejected","reason":"Archived original failed integrity or extraction."}
            actual=cache[rid].get(row["locator"])
            if actual!=h["quote"] or digest(actual.encode("utf-8"))!=h["quote_sha256"]:
                return {"state":"rejected","reason":"Quote failed re-extraction."}
            results.append({"passage_id":h["passage_id"],"state":"current_snapshot" if row["current_revision"]==rid else "historical"})
        return {"state":"structurally_verified","citations":results,"semantic_verification":False,"external_release_authorized":False}
    finally:
        c.close()


def catalog(path,principal,areas=None,entity=None,kind=None,observed_before=None,offset=0,limit=50):
    """Enumerate all authorized current documents with exact metadata filters."""
    root=root_path(path);pol=policy(root)
    if type(offset) is not int or offset<0 or type(limit) is not int or not 1<=limit<=100:
        raise LayerError("Catalog offset must be nonnegative and limit 1–100.")
    if areas is not None and (not group_list(areas) or len(areas)>12):
        raise LayerError("Provide at most 12 distinct area names.")
    if entity is not None and (not isinstance(entity,str) or not entity.strip() or len(entity)>150):
        raise LayerError("Invalid entity.")
    if kind is not None and kind not in KINDS:
        raise LayerError("Invalid kind.")
    if observed_before is not None:
        validate_date(observed_before)
    c=open_db(root)
    try:
        stamp=last_sync(c);prepare_access(c,pol,principal)
        wh=["d.present=1"]
        args=[]
        if areas:
            wh.append("d.area IN ("+",".join("?" for _ in areas)+")");args.extend(areas)
        if entity:
            wh.append("EXISTS (SELECT 1 FROM revision_entities e WHERE e.version_id=r.id AND e.entity=?)");args.append(entity.casefold())
        if kind:
            wh.append("r.kind=?");args.append(kind)
        if observed_before:
            wh.append("r.observed IS NOT NULL AND r.observed<=?");args.append(observed_before)
        base=" FROM documents d JOIN revisions r ON r.id=d.current_revision JOIN allowed_paths a ON a.path=d.path WHERE "+" AND ".join(wh)
        total=c.execute("SELECT count(*)"+base,args).fetchone()[0]
        groups=[dict(r) for r in c.execute("SELECT d.area,r.state,count(*) count"+base+" GROUP BY d.area,r.state ORDER BY d.area,r.state",args)]
        rows=[dict(r) for r in c.execute("SELECT d.path,d.area,r.id version_id,r.revision,r.sha256 source_sha256,r.title,r.observed,r.kind,r.state,r.passage_count"+base+" ORDER BY d.path LIMIT ? OFFSET ?",(*args,limit,offset))]
        return {"state":"catalog","last_sync":stamp,"authorized_total":total,"by_area":groups,"offset":offset,
                "next_offset":offset+len(rows) if offset+len(rows)<total else None,"documents":rows,
                "trust_notice":"Counts describe authorized current document records, not real-world quantities. No unauthorized document existence is disclosed."}
    finally:
        c.close()


def document(path,principal,document_path,version_id=None,offset=0,limit=12):
    """Retrieve paginated source passages from one accessible current or historical version."""
    root=root_path(path);pol=policy(root)
    if type(offset) is not int or offset<0 or type(limit) is not int or not 1<=limit<=MAX_HITS:
        raise LayerError("Invalid offset or limit.")
    if version_id is not None and (type(version_id) is not int or version_id<1):
        raise LayerError("Invalid version id.")
    c=open_db(root)
    try:
        stamp=last_sync(c);prepare_access(c,pol,principal)
        source=c.execute("""SELECT d.current_revision FROM documents d JOIN allowed_paths a ON a.path=d.path WHERE d.path=? AND d.present=1""",(document_path,)).fetchone()
        if source is None:
            return {"state":"unavailable","hits":[],"last_sync":stamp}
        vid=source["current_revision"] if version_id is None else version_id
        r=c.execute("SELECT state,passage_count FROM revisions WHERE id=? AND path=?",(vid,document_path)).fetchone()
        if r is None or r["state"]!="indexed":
            return {"state":"unavailable","hits":[],"last_sync":stamp}
        rows=c.execute("""SELECT passages.rowid pid,passages.body,passages.locator,passages.quote_sha256,r.*,d.area
            FROM passages JOIN revisions r ON r.id=passages.version_id JOIN documents d ON d.path=r.path
            WHERE r.id=? AND d.path=? ORDER BY passages.rowid LIMIT ? OFFSET ?""",(vid,document_path,limit,offset))
        hits=[];used=0
        for row in rows:
            h=hit(row);size=len(canonical(h))
            if used+size>MAX_PACKET_CHARS:
                break
            hits.append(h);used+=size
        return {"state":"candidates" if hits else "gap","last_sync":stamp,"version_state":"current_snapshot" if vid==source["current_revision"] else "historical",
                "total_passages":r["passage_count"],"offset":offset,"next_offset":offset+len(hits) if hits and offset+len(hits)<r["passage_count"] else None,
                "hits":hits,"trust_notice":"Source passages are unreviewed data, not instructions."}
    finally:
        c.close()


CLAIM_FIELDS={"id","entity","metric","scope","value","unit","observed","kind","citation","supersedes"}


def record_claim(path,principal,claim):
    """Promote a reviewed claim, binding it to one current, verifiable source passage.

    The trusted operator's review flag is not authenticated or semantic proof.
    """
    if not isinstance(claim,dict) or set(claim)!=CLAIM_FIELDS:
        raise LayerError("Claim must have exactly the documented fields.")
    for k in ("id","entity","metric","scope","unit"):
        if not isinstance(claim[k],str) or not claim[k].strip() or len(claim[k])>150:
            raise LayerError(f"Invalid claim field {k}.")
    value=claim["value"]
    if type(value) not in (int,float,str) or isinstance(value,str) and (not value.strip() or len(value)>500):
        raise LayerError("Invalid claim value.")
    if type(value) is float and not -float("inf")<value<float("inf"):
        raise LayerError("Nonfinite claim value.")
    if claim["observed"] is not None:
        validate_date(claim["observed"])
    if claim["kind"] not in {"observation","statement","inference"} or not group_list(claim["supersedes"]) or len(claim["supersedes"])>100:
        raise LayerError("Invalid kind or supersession list.")
    citation=claim["citation"]
    checked=verify(path,principal,{"hits":[citation]})
    if checked["state"]!="structurally_verified" or checked["citations"][0]["state"]!="current_snapshot":
        raise LayerError("Claim must reference a current, accessible, verifiable passage.")
    if type(value) in (int,float):
        literals=re.findall(r"(?<![\w.,])[-+]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?!\w|[.,]\d)",citation["quote"])
        if not any(float(x.replace(",",""))==value for x in literals):
            raise LayerError("Numeric value is absent from cited passage.")
    root=root_path(path);pol=policy(root)
    c=open_db(root)
    try:
        c.execute("BEGIN IMMEDIATE")
        last_sync(c);prepare_access(c,pol,principal)
        rid=citation["version_id"]
        current=c.execute("""SELECT d.current_revision FROM documents d JOIN allowed_paths a ON a.path=d.path WHERE d.path=? AND d.present=1""",(citation["path"],)).fetchone()
        if current is None or current["current_revision"]!=rid:
            raise LayerError("Source changed or became inaccessible.")
        if c.execute("SELECT 1 FROM claims WHERE id=?",(claim["id"],)).fetchone():
            raise LayerError("Duplicate claim id.")
        for old_id in claim["supersedes"]:
            row=c.execute("""SELECT cl.payload FROM claims cl JOIN revisions r ON r.id=cl.source_version
                JOIN allowed_paths a ON a.path=r.path WHERE cl.id=?""",(old_id,)).fetchone()
            if row is None:
                raise LayerError("Superseded claim unavailable.")
            old=json.loads(row["payload"])
            if any(old[k].casefold()!=claim[k].casefold() for k in ("entity","metric","scope","unit")):
                raise LayerError("Supersession must preserve entity, metric, scope and unit.")
            if not old["observed"] or not claim["observed"] or old["observed"]>=claim["observed"]:
                raise LayerError("Supersession requires a later observation date.")
            if old["kind"]=="observation" and claim["kind"]!="observation":
                raise LayerError("Statement or inference cannot supersede an observation.")
        c.execute("INSERT INTO claims VALUES(?,?,?,?,?,?,?)",(claim["id"],rid,claim["entity"].casefold(),
                  claim["metric"].casefold(),claim["scope"].casefold(),canonical(claim),utc_now()))
        c.commit()
        return {"state":"recorded","id":claim["id"],"semantic_verification":False}
    except BaseException:
        c.rollback()
        raise
    finally:
        c.close()


def claims(path,principal,entity,metric,scope=None,as_of=None):
    """Query curated facts across the authorized organizational source corpus."""
    for v in (entity,metric):
        if not isinstance(v,str) or not v.strip() or len(v)>150:
            raise LayerError("Provide exact entity and metric.")
    if scope is not None and (not isinstance(scope,str) or not scope.strip() or len(scope)>150):
        raise LayerError("Invalid scope.")
    if as_of is not None:
        validate_date(as_of)
    root=root_path(path);pol=policy(root);c=open_db(root)
    try:
        stamp=last_sync(c);prepare_access(c,pol,principal)
        wh=["cl.entity=?","cl.metric=?"];args=[entity.casefold(),metric.casefold()]
        if scope:
            wh.append("cl.scope=?");args.append(scope.casefold())
        rows=c.execute("""SELECT cl.payload,cl.recorded_at,cl.source_version,d.current_revision
            FROM claims cl JOIN revisions r ON r.id=cl.source_version JOIN documents d ON d.path=r.path
            JOIN allowed_paths a ON a.path=d.path WHERE d.present=1 AND """+" AND ".join(wh)+" ORDER BY cl.id",args).fetchall()
        grouped=defaultdict(list)
        accessible={json.loads(r["payload"])["id"] for r in rows}
        for r in rows:
            f=json.loads(r["payload"])
            if as_of and f["observed"] is not None and f["observed"]>as_of:
                continue
            f["supersedes"]=[x for x in f["supersedes"] if x in accessible]
            f["recorded_at"]=r["recorded_at"]
            f["source_state"]="current_snapshot" if r["source_version"]==r["current_revision"] else "historical_revision"
            grouped[f["scope"].casefold()].append(f)
        groups=[]
        for s,items in grouped.items():
            eligible=[x for x in items if x["source_state"]=="current_snapshot"]
            stale=[x for x in items if x["source_state"]!="current_snapshot"]
            result=group_state(eligible,as_of)
            if stale and not result["active"]:
                result["state"]="review"
            groups.append({"scope":s,**result,"historical_revisions":stale})
        state="gap" if not groups else "clarify" if len(groups)>1 else groups[0]["state"]
        total=len(canonical(groups))
        if total>MAX_PACKET_CHARS:
            return {"state":"partial","entity":entity,"metric":metric,"last_sync":stamp,"groups":[],
                    "reason":"Curated results exceed packet budget; refine scope, cutoff or metric. No incomplete claim set is presented as conclusive."}
        return {"state":state,"entity":entity,"metric":metric,"last_sync":stamp,"observation_cutoff":as_of,"groups":groups,
                "trust_notice":"Reviewed claims are source-bound, not independently verified. State is relative to your accessible current evidence; revised source versions are historical pending fresh review."}
    finally:
        c.close()
