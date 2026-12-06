import copy
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from ail import org
from ail.core import LayerError
from ail.org_mcp import handle


def write_json(path,obj):
    path.write_text(json.dumps(obj),encoding="utf-8")


def make_zip(files):
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,"w",compression=zipfile.ZIP_DEFLATED) as z:
        for name,body in files.items():
            z.writestr(name,body)
    return stream.getvalue()


def make_pdf():
    content=b"BT /F1 12 Tf 50 700 Td (PDFWARD-001 capacity 42) Tj ET"
    objs=[b"<< /Type /Catalog /Pages 2 0 R >>",b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
          b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
          b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
          b"<< /Length "+str(len(content)).encode()+b" >>\nstream\n"+content+b"\nendstream"]
    out=b"%PDF-1.4\n"; offsets=[0]
    for i,body in enumerate(objs,1):
        offsets.append(len(out));out+=f"{i} 0 obj\n".encode()+body+b"\nendobj\n"
    xref=len(out);out+=b"xref\n0 6\n0000000000 65535 f \n"
    for off in offsets[1:]:
        out+=f"{off:010d} 00000 n \n".encode()
    out+=b"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n"+str(xref).encode()+b"\n%%EOF\n"
    return out


class OrganizationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)/"org"
        org.init(self.root)
        self.pol={"areas":{"general":["staff"],"finance":["staff"],"hr":["hr"]},
                  "principals":{"alice":["staff"],"bob":["hr"],"director":["staff","hr","sensitive"]},
                  "document_permissions":{"general/private.txt":["sensitive"]},
                  "aliases":{"presupuesto":["budget"]}}
        write_json(self.root/"organization.json",self.pol)
        self.add("general/one.txt","ALPHA-01 budget: 75 credits.\nDecisions are pending.")
        self.add("finance/two.md","ALPHA-01 forecast budget: 80 credits.")
        self.add("hr/secret.txt","HIDDEN-HR-928 salary case ALPHA-01.")
        self.add("general/private.txt","HIDDEN-FIN-673 confidential item.")
        write_json(self.root/"metadata.json",{
            "general/one.txt":{"entities":["ALPHA-01"],"observed":"2026-04-01","kind":"observation"},
            "finance/two.md":{"entities":["ALPHA-01"],"observed":"2026-06-01","kind":"plan"},
            "hr/secret.txt":{"entities":["ALPHA-01"],"observed":"2026-06-01"},
        })
        org.sync(self.root)

    def tearDown(self):
        self.tmp.cleanup()

    def add(self,path,text):
        p=self.root/"inbox"/path
        p.parent.mkdir(parents=True,exist_ok=True)
        if isinstance(text,bytes):
            p.write_bytes(text)
        else:
            p.write_text(text,encoding="utf-8")
        return p

    def q(self,question,**kwargs):
        return org.query(self.root,question,"alice",**kwargs)

    def test_init_does_not_overwrite(self):
        with self.assertRaises(LayerError):
            org.init(self.root)

    def test_cross_area_and_restricted_exclusion(self):
        p=self.q("ALPHA-01",areas=["general","finance","hr"])
        self.assertEqual(p["state"],"partial")
        self.assertEqual({h["area"] for h in p["hits"]},{"finance","general"})
        self.assertFalse(p["requested_area_coverage"]["hr"])
        self.assertNotIn("HIDDEN-HR-928",json.dumps(p))
        self.assertEqual(org.status(self.root,"alice")["authorized_indexed"],2)

    def test_deny_unknown_principal(self):
        with self.assertRaises(LayerError):
            org.query(self.root,"ALPHA-01","unknown")

    def test_doc_acl_and_policy_revocation(self):
        self.assertEqual(self.q("HIDDEN-FIN-673")["state"],"gap")
        self.assertTrue(org.query(self.root,"HIDDEN-FIN-673","director")["hits"])
        packet=self.q("ALPHA-01",areas=["finance"])
        self.pol["areas"]["finance"]=["sensitive"]
        write_json(self.root/"organization.json",self.pol)
        self.assertEqual(self.q("ALPHA-01",areas=["finance"])["state"],"gap")
        self.assertEqual(org.verify(self.root,"alice",packet)["state"],"rejected")
        self.assertEqual(org.history(self.root,"alice","finance/two.md")["state"],"unavailable")

    def test_entity_catalog_pagination_and_date(self):
        c=org.catalog(self.root,"alice",entity="ALPHA-01",limit=1)
        self.assertEqual(c["authorized_total"],2)
        self.assertEqual(c["next_offset"],1)
        c2=org.catalog(self.root,"alice",entity="ALPHA-01",offset=1,limit=1)
        self.assertIsNone(c2["next_offset"])
        scoped=org.catalog(self.root,"alice",entity="ALPHA-01",observed_before="2026-04-30")
        self.assertEqual([d["path"] for d in scoped["documents"]],["general/one.txt"])
        self.assertEqual(org.catalog(self.root,"alice",areas=["hr"])["authorized_total"],0)
        self.assertEqual(self.q("budget",entity="nonexistent")["state"],"gap")

    def test_snapshot_update_and_history(self):
        p=self.q("ALPHA-01",areas=["general"])
        self.add("general/one.txt","ALPHA-01 revised budget: 99 credits.")
        self.assertTrue(any("75 credits" in h["quote"] for h in self.q("ALPHA-01",areas=["general"])["hits"]))
        r=org.sync(self.root)
        self.assertEqual((r["revised"],r["unchanged"]),(1,3))
        self.assertTrue(any("99 credits" in h["quote"] for h in self.q("ALPHA-01",areas=["general"])["hits"]))
        self.assertEqual(org.verify(self.root,"alice",p)["citations"][0]["state"],"historical")
        hist=org.history(self.root,"alice","general/one.txt")
        self.assertEqual(len(hist["versions"]),2)
        old=org.document(self.root,"alice","general/one.txt",hist["versions"][-1]["version_id"])
        self.assertEqual(old["version_state"],"historical")
        self.assertIn("75 credits",old["hits"][0]["quote"])

    def test_withdrawn_document_hidden(self):
        p=self.q("ALPHA-01",areas=["general"])
        (self.root/"inbox/general/one.txt").unlink()
        r=org.sync(self.root)
        self.assertEqual(r["removed"],1)
        self.assertEqual(org.history(self.root,"alice","general/one.txt")["state"],"unavailable")
        self.assertEqual(org.verify(self.root,"alice",p)["state"],"rejected")

    def test_no_change_no_extraction(self):
        r=org.sync(self.root)
        self.assertEqual((r["unchanged"],r["extracted_passages"]),(4,0))

    def test_bad_format_and_unknown_area_quarantined(self):
        self.add("general/unreadable.bin",b"binary content")
        self.add("unknown/no-policy.txt","SECRET-ZERO")
        r=org.sync(self.root)
        self.assertEqual(r["state"],"partial")
        self.assertEqual(r["quarantined"],2)
        self.assertEqual(self.q("SECRET-ZERO")["state"],"gap")
        self.assertEqual(org.status(self.root,"alice")["authorized_quarantined"],1)

    def test_invalid_replacement_not_stale_answer(self):
        self.add("general/one.txt",b"\xff\xfe")
        r=org.sync(self.root)
        self.assertEqual(r["quarantined"],1)
        self.assertEqual(self.q("ALPHA-01",areas=["general"])["state"],"gap")

    def test_quote_and_archive_tampering(self):
        p=self.q("ALPHA-01",areas=["finance"])
        self.assertEqual(org.verify(self.root,"alice",p)["state"],"structurally_verified")
        altered=copy.deepcopy(p);altered["hits"][0]["quote"]+=" fabricated"
        self.assertEqual(org.verify(self.root,"alice",altered)["state"],"rejected")
        sha=p["hits"][0]["source_sha256"]
        (self.root/".ail-org/archive"/sha).write_text("tampered")
        self.assertEqual(org.verify(self.root,"alice",p)["state"],"rejected")

    def test_conservative_policy_failure(self):
        write_json(self.root/"organization.json",{"areas":{"general":["staff"]}})
        with self.assertRaises(LayerError):
            self.q("ALPHA-01")

    def test_no_symlink_ingestion(self):
        outside=Path(self.tmp.name)/"outside.txt";outside.write_text("out of scope")
        (self.root/"inbox/general/link.txt").symlink_to(outside)
        with self.assertRaisesRegex(LayerError,"Symlink"):
            org.sync(self.root)

    def test_docx_pptx_csv_json(self):
        self.add("general/office.docx",make_zip({"word/document.xml":'<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>OFFICECODE-77 delivered 14</w:t></w:r></w:p></w:body></w:document>'}))
        self.add("finance/deck.pptx",make_zip({"ppt/slides/slide1.xml":'<p:sp xmlns:p="urn:p" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:t>SLIDECODE-99 plan</a:t></p:sp>'}))
        self.add("general/data.csv","id,value\nCSVCODE77,125\n")
        self.add("general/data.json",'{"name":"JSONCODE77"}')
        r=org.sync(self.root)
        self.assertEqual(r["new"],4)
        self.assertEqual(r["quarantined"],0)
        for key,marker in (("OFFICECODE-77","paragraph:"),("SLIDECODE-99","slide:"),("CSVCODE77","line:"),("JSONCODE77","line:")):
            packet=self.q(key,limit=1)
            self.assertTrue(packet["hits"][0]["locator"].startswith(marker))
            self.assertEqual(org.verify(self.root,"alice",packet)["state"],"structurally_verified")

    @unittest.skipUnless(shutil.which("pdftotext"),"pdftotext optional")
    def test_pdf_page_locator(self):
        self.add("general/scan.pdf",make_pdf())
        self.assertEqual(org.sync(self.root)["quarantined"],0)
        p=self.q("PDFWARD-001",limit=1)
        self.assertTrue(p["hits"][0]["locator"].startswith("page:1:"))
        self.assertEqual(org.verify(self.root,"alice",p)["state"],"structurally_verified")

    def test_xlsx_optional(self):
        try:
            import openpyxl
        except ImportError:
            self.skipTest("openpyxl optional")
        w=openpyxl.Workbook();w.active.title="Ops";w.active.append(["XLSXCODE-7",42])
        out=io.BytesIO();w.save(out);w.close()
        self.add("general/metric.xlsx",out.getvalue())
        self.assertEqual(org.sync(self.root)["quarantined"],0)
        p=self.q("XLSXCODE-7",limit=1)
        self.assertTrue(p["hits"][0]["locator"].startswith("sheet:Ops:row:"))
        self.assertEqual(org.verify(self.root,"alice",p)["state"],"structurally_verified")

    def test_claim_conflict_and_numeric_validation(self):
        p=self.q("ALPHA-01",areas=["general"])["hits"][0]
        q=self.q("ALPHA-01",areas=["finance"])["hits"][0]
        base={"id":"C1","entity":"ALPHA-01","metric":"budget","scope":"company","value":75,
              "unit":"credits","observed":"2026-04-01","kind":"observation","citation":p,"supersedes":[]}
        self.assertEqual(org.record_claim(self.root,"alice",base)["state"],"recorded")
        with self.assertRaisesRegex(LayerError,"Numeric value"):
            org.record_claim(self.root,"alice",{**base,"id":"C-X","value":750})
        org.record_claim(self.root,"alice",{**base,"id":"C2","value":80,"citation":q,"observed":"2026-06-01","kind":"statement"})
        self.assertEqual(org.claims(self.root,"alice","ALPHA-01","budget")["state"],"conflict")
        self.assertEqual(org.claims(self.root,"alice","ALPHA-01","budget",as_of="2026-05-01")["state"],"evidence")
        self.assertEqual(org.claims(self.root,"bob","ALPHA-01","budget")["state"],"gap")
        self.add("general/one.txt","ALPHA-01 updated budget: 90 credits.")
        org.sync(self.root)
        result=org.claims(self.root,"alice","ALPHA-01","budget")
        self.assertEqual(result["state"],"qualified")
        self.assertEqual([c["id"] for c in result["groups"][0]["historical_revisions"]],["C1"])

    def test_mcp_fixed_principal(self):
        result=handle({"jsonrpc":"2.0","id":1,"method":"tools/list"},self.root,"alice")
        self.assertIn("org_catalog",{t["name"] for t in result["result"]["tools"]})
        result=handle({"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"org_query","arguments":{"question":"HIDDEN-HR-928","principal":"director"}}},self.root,"alice")
        self.assertTrue(result["result"]["isError"])
        result=handle({"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"org_query","arguments":{"question":"HIDDEN-HR-928"}}},self.root,"alice")
        self.assertEqual(json.loads(result["result"]["content"][0]["text"])["state"],"gap")

    def test_cli_integration(self):
        out=subprocess.run([sys.executable,"-m","ail","org","query","ALPHA-01","--workspace",str(self.root),"--principal","alice","--area","finance"],capture_output=True,text=True,check=True)
        self.assertEqual(json.loads(out.stdout)["hits"][0]["path"],"finance/two.md")


if __name__=="__main__":
    unittest.main()
