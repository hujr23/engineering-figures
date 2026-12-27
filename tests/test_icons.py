import base64
import json
from pathlib import Path
import sys
import tempfile
import unittest
from xml.etree import ElementTree as ET

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import device_icons as icons
from diagram import Board

class DeviceAssets(unittest.TestCase):
    def test_energy_and_occupant_queries(self):
        cases = {
            "electrolyzer": ["氢的电解槽", "电解槽", "water electrolyser"],
            "hydrogen-fuel-cell": ["氢燃料电池", "H₂ fuel cell", "fuel cell stack"],
            "hydropower": ["水电", "水电站", "hydroelectric power plant"],
            "solar-farm": ["集中光伏站", "集中式光伏电站", "utility-scale PV"],
            "distributed-pv": ["分布式光伏", "solar panel"],
            "nuclear-power": ["核电", "核电站", "核电厂", "nuclear plant"],
            "nuclear-heat": ["核能供热", "核供热", "nuclear heating"],
            "person": ["小人", "住户", "occupant"],
            "people": ["人群", "用户群", "occupants"],
        }
        for key, queries in cases.items():
            for query in queries:
                with self.subTest(query=query):
                    self.assertEqual(icons.get(query).id, key)
        self.assertTrue({"electrolyzer", "hydrogen-fuel-cell"} <=
                        {item.id for item in icons.search("氢基建筑")})

    def test_gallery_includes_unassigned_assets_once(self):
        from demo_icons import rows
        keys = {icon.id for icon in icons.catalog()} | {f"extra-{i}" for i in range(9)}
        groups = list(rows(keys))
        self.assertCountEqual([i for _, _, group in groups for i in group], keys)
        self.assertTrue(all(0 < len(group) <= 6 for _, _, group in groups))

    def test_names_and_geometry(self):
        self.assertEqual(icons.get("充电桩").id,"v2g")
        self.assertEqual(icons.get("Building").id,"buildings")
        self.assertEqual(icons.get("heat pump").id,"heat-pump")
        self.assertEqual(icons.get("V2G").id,icons.get("vehicle-to-grid").id)
        self.assertGreaterEqual(len(icons.search("储能")),3)
        with self.assertRaises(ValueError):
            icons.get("unlisted-device")
        for item in icons.catalog():
            rect=(2,3,104,79)
            x,y,w,h=item.fitted(rect)
            self.assertAlmostEqual(w/h,item.view[2]/item.view[3])
            self.assertAlmostEqual(x+w/2,54)
            self.assertAlmostEqual(y+h/2,42.5)
            self.assertEqual(len(list(item.drawing(rect))),len(item.paths))

    def test_add_and_lookup_without_reindex(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            lib=p/"icons"
            f=p/"demo.svg"
            f.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10" stroke-linecap="round" stroke-linejoin="round" data-zh="测试" data-aliases="test-1|样例" data-source="original"><title>Demo</title><path d="M1 1 L9 9" stroke="#000000" fill="none" stroke-width="1"/></svg>',encoding="utf8")
            saved=icons.register(f,lib)
            self.assertEqual(icons.get("样例",lib).path,saved)
            other=p/"duplicate.svg"
            other.write_text(f.read_text(encoding="utf8").replace("测试","测试二").replace("Demo","Copy").replace("test-1|样例","copy"),encoding="utf8")
            with self.assertRaisesRegex(ValueError,"Duplicate artwork"):
                icons.register(other,lib)
            with self.assertRaises(ValueError):
                icons.register(f,lib)
            self.assertEqual(len(icons.catalog(lib)),1)
            self.assertEqual(saved.read_bytes(),f.read_bytes())
            with self.assertRaises(ValueError):
                icons.read_svg(f,f.read_bytes().replace(b'<path ',b'<path onload="alert()" '))
            with self.assertRaises(ValueError):
                icons.read_svg(f,f.read_bytes().replace(b'L9 9',b'l9 9'))

    def test_drawio_library_is_self_contained(self):
        items=icons.catalog()
        entries=json.loads(ET.fromstring(icons.library_xml(items)).text)
        self.assertEqual(len(items),len(entries))
        for row,item in zip(entries,items):
            self.assertEqual(base64.b64decode(row["data"].split(",",1)[1]),item.svg)

    def test_device_ports_and_exports(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"example"
            b=Board(width=550,height=190,mm=140)
            b.icon("left",(12,19,193,138),"电网")
            b.icon("right",(344,19,193,138),"储能电池")
            b.wire(("left","E"),("right","W"))
            b.save(out,dpi=120)
            doc=ET.parse(out.with_suffix(".drawio"))
            edge=doc.find(".//mxCell[@edge='1']")
            self.assertEqual((edge.get("source"),edge.get("target")),("left","right"))
            cell=doc.find(".//mxCell[@id='left']")
            self.assertEqual(cell.get("value"),"")
            png=out.with_suffix(".png")
            self.assertGreater(png.stat().st_size,1000)
            self.assertTrue(out.with_suffix(".pdf").read_bytes().startswith(b"%PDF-"))
            svg=ET.parse(out.with_suffix(".svg"))
            self.assertFalse(svg.findall(".//{*}image"))
            self.assertGreater(len(svg.findall(".//{*}path")),25)

if __name__=="__main__":
    unittest.main()
