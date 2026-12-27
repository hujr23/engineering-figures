import base64
import json
from pathlib import Path
import sys
import tempfile
import unittest
from xml.etree import ElementTree as ET

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import schematic_symbols as library
from device_icons import get as icon
from diagram import Board
from demo_symbols import single_line
from figure_style import plt


class EngineeringSymbols(unittest.TestCase):
    def test_separate_libraries_and_unambiguous_lookup(self):
        self.assertEqual(icon("管网水泵").id, "grid-pump")
        self.assertEqual(library.get("管网水泵").id, "water-pump")
        self.assertEqual(library.get("G").id,"generator")
        self.assertEqual(library.get("M").id,"motor")
        self.assertEqual(library.get("CO2").id,"co2-point")
        self.assertEqual(library.get("three winding TRANSFORMER").id,"transformer-3w")
        self.assertTrue({"transformer-2w","transformer-3w"} <= {s.id for s in library.search("变压器")})
        with self.assertRaises(ValueError):
            library.get("PT")
        with self.assertRaises(ValueError):
            library.get("三相变压器")
        with self.assertRaises(ValueError):
            library.get("T2")

    def test_winding_count_shape_and_distinct_pins(self):
        for name,n in [("双绕组变压器",2),("三绕组变压器",3)]:
            sym = library.get(name)
            circles = [data for tag,data,*_ in sym.marks if tag=="circle"]
            self.assertEqual(len(circles),n)
            self.assertEqual(set(sym.ports),{"w"+str(k+1) for k in range(n)})
            for i,(x,y,r) in enumerate(circles):
                for u,v,t in circles[:i]:
                    self.assertTrue((r-t)**2 < (x-u)**2+(y-v)**2 < (r+t)**2)
            for k in (0,90,180,270):
                self.assertEqual(len(set(sym.anchors(k).values())),n)
        for code in ("G","M","GS","MS"):
            sym = library.get(code)
            xml = ET.fromstring(sym.svg(270,"#225588"))
            self.assertEqual(xml.find("{*}text").text,code)
            self.assertEqual(len(xml.findall("{*}circle")),1)
            self.assertEqual(sym.anchors(270)["p"],(0,.5))
            self.assertEqual(xml.find("{*}circle").get("stroke"),"#225588")

    def test_isolated_paths_and_annotations(self):
        self.assertEqual(library.get("相连节点").passages,(("n","e","s","w"),))
        self.assertEqual(library.get("交叉不连接").passages,(("n","s"),("w","e")))
        for name in ("换热器","空气热回收"):
            self.assertEqual(library.get(name).passages,(("a1","a2"),("b1","b2")))
        self.assertEqual(library.get("压差变送器").ports.keys(),{"hi","lo","sig"})
        self.assertEqual(library.get("三角形接法").ports,{})
        self.assertEqual(library.get("母线").level,"scheme")
        self.assertEqual(library.get("滚动支座").level,"legend")
        self.assertIn("S00844",library.get("三绕组变压器").reference)

    def test_ports_rotate_and_snap(self):
        b=Board(330,320,130)
        self.addCleanup(plt.close,b.fig)
        b.symbol("T",(25,30,200,100),"3WT",rotate=270)
        self.assertEqual(b.port(("T","w1"))[0],(75,80))
        self.assertEqual(b.port(("T","w2"))[0],(175,98))
        self.assertEqual(b.port(("T","w3"))[0],(175,62))
        b.symbol("L",(220,12,100,100),"负荷",rotate=270)
        b.wire(("T","w3"),("L","p"))
        edge=b.tree.find("mxCell[@edge='1']")
        for part in ("exitY=0.32;","entryY=0.5;","exitPerimeter=0;","endArrow=none;"):
            self.assertIn(part,edge.get("style"))
        for bad in ("S","W","w4",(.5,1)):
            with self.assertRaises(ValueError):
                b.port(("T",bad))
        with self.assertRaises(ValueError):
            b.symbol("T",(0,0,30,30),"接地")
        with self.assertRaises(ValueError):
            b.symbol("other",(0,0,30,30),"接地",rotate=45)
        with self.assertRaises(ValueError):
            b.symbol("other",(0,0,30,30),"接地",color="blue;html=1")
        b.node("x",(100,180,20,20))
        b.node("y",(190,180,20,20))
        b.wire(("x","E"),("y","W"))
        self.assertIn("endArrow=block;",b.tree.findall("mxCell[@edge='1']")[-1].get("style"))

    def test_self_contained_drawio_catalog(self):
        items=library.catalog()
        self.assertGreaterEqual(len(items),60)
        xml=library.library_xml(items)
        self.assertEqual(ET.fromstring(xml).tag,"mxlibrary")
        entries=json.loads(ET.fromstring(xml).text)
        self.assertEqual(len(entries),len(items))
        for item,entry in zip(items,entries):
            model=ET.fromstring(entry["xml"])
            node=model.find(".//mxCell[@vertex='1']")
            style=node.get("style")
            points=json.loads(style.split("points=")[1].split(";")[0])
            self.assertEqual(points,[[x/100,y/100,0] for x,y in item.ports.values()])
            self.assertEqual(node.get("connectable"),str(int(bool(points))))
            svg=base64.b64decode(style.split("data:image/svg+xml,")[1].split(";")[0],validate=True)
            self.assertEqual(svg,item.svg())
            self.assertEqual(ET.fromstring(svg).find("{*}title").text,item.zh)

    def test_example_topology_and_vector_exports(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp)/"example"
            single_line(base)
            doc=ET.parse(base.with_suffix(".drawio"))
            edges=doc.findall(".//mxCell[@edge='1']")
            self.assertEqual([(e.get("source"),e.get("target")) for e in edges],
                [("G1","T1"),("T1","B1"),("B1","T2"),("T2","M1"),("T2","L1")])
            self.assertTrue(all("endArrow=none;" in e.get("style") for e in edges))
            self.assertIn("exitY=0.32;",edges[-2].get("style"))
            self.assertIn("exitY=0.68;",edges[-1].get("style"))
            svg=ET.parse(base.with_suffix(".svg"))
            self.assertFalse(svg.findall(".//{*}image"))
            self.assertEqual(sum(t.text=="G" for t in svg.findall(".//{*}text")),1)
            self.assertTrue(base.with_suffix(".pdf").read_bytes().startswith(b"%PDF-"))
            self.assertGreater(base.with_suffix(".png").stat().st_size,5000)

    def test_registration_and_rejection(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)/"library"
            s=library.get("双绕组")
            dest=library.register(s.path,folder)
            self.assertEqual(library.get("双绕组",folder).path,dest)
            with self.assertRaises(ValueError):
                library.register(s.path,folder)
            raw=s.path.read_text(encoding="utf-8")
            bad=Path(tmp)/"bad.svg"
            for old,new in [('w2:50,100','w2:50,0'),('w2:50,100','w2:50,105'),
                            ('<path ','<path onclick="x" '),('<desc>','<desc><script/>'),
                            ('<title>','<title onload="x">'),('M50 0','M50 -1'),
                            ('<svg ','<!DOCTYPE svg><svg ')]:
                bad.write_text(raw.replace(old,new),encoding="utf-8")
                with self.assertRaises(ValueError):
                    library.read_symbol(bad)


if __name__=="__main__":
    unittest.main()
