"""Run with python -m unittest discover -s tests. No Origin or user files needed."""
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
import json
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from plot import render, read_table, duration_matrix, x_values, series_data, write_csv
from origin_xy import prepare
from diagram import Board
from figure_style import plt
import numpy as np
import openpyxl

class FigureChecks(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(plt.close, "all")
        self.d = Path(tmp.name)
        self.src = self.d / "input.json"
        self.out = self.d / "file"
        self.config = dict(data="a.csv",x="x",xlabel="Position (mm)",ylabel="Force (kN)",
                           series=[dict(y="y")],dpi=100)
    def spec(self, **opts):
        self.src.write_text(json.dumps({**self.config,**opts}),encoding="utf-8")
        return self.src

    def test_keep_cycles(self):
        path=[0,1,0,-1,0]
        np.testing.assert_equal(x_values(self.config,{"x":path}),path)

    def test_quarter_hour_gap_and_duplicate(self):
        for values in ([0,.25,.75],[0,.25,.25]):
            with self.assertRaises(ValueError):
                x_values(dict(x="h",step=.25),{"h":values})

    def test_dates(self):
        ts=["2024-02-29T23:45","2024-03-01T00:00"]
        x=x_values(dict(x="h",xkind="time",step=.25),{"h":ts})
        self.assertAlmostEqual(float(np.diff(x)[0]*24),.25,6)

    def test_missing_observation_is_gap(self):
        y,_=series_data(dict(y="y"),{"y":[1,None,3]})
        self.assertTrue(np.isnan(y[1]))
        write_csv(self.d/"a.csv",["x","y"],[[0,1],[1,""],[2,3]])
        audit=render(self.spec(),self.out)
        self.assertEqual(audit["series"][0]["missing"],1)
        with self.assertRaisesRegex(ValueError,"gaps"):
            prepare(self.src)

    def test_duration_preserves_coincidence(self):
        total=np.array([4,8,4,5])
        parts=np.array([[1,1,2,3],[3,7,2,2]])
        idx,edges,rows=duration_matrix(total,parts,.25)
        np.testing.assert_equal(idx,[1,3,0,2])
        np.testing.assert_equal(rows[:,0],[1,7])
        self.assertEqual(edges[-1],1.)
        np.testing.assert_allclose(rows@np.diff(edges),[1.75,3.5])

    def test_reject_false_stack(self):
        with self.assertRaisesRegex(ValueError,"Unbalanced"):
            duration_matrix(np.array([5,3]), np.array([[2,3],[1,2]]),1.)

    def test_uncertainty_contract(self):
        for settings in (dict(yerr="e"),dict(yerr="e",meaning="SD"),
                         dict(lo="hi",hi="lo",meaning="range")):
            with self.assertRaises(ValueError):
                series_data({"y":"y",**settings},{"y":[2],"e":[-3],"lo":[1],"hi":[4]})

    def test_native_column_roles(self):
        write_csv(self.d/"a.csv",["x","y","err"],[[0,10,1],[1,20,2]])
        _, data, items=prepare(self.spec(series=[dict(y="y",yerr="err",meaning="SD")]))
        self.assertEqual([a[2] for a in data],["X","Y","E"])
        self.assertEqual(items[0][2],{"colyerr":2})

    def test_xlsx_and_grouped_bar(self):
        book=openpyxl.Workbook()
        sheet=book.active
        sheet.title="Selected"
        sheet.append(["x","y","z"])
        sheet.append(["A",1,3])
        sheet.append(["B",3,2])
        book.create_sheet("Unused")
        book.save(self.d/"in.xlsx")
        with self.assertRaisesRegex(ValueError,"Specify sheet"):
            read_table(self.d/"in.xlsx")
        info=render(self.spec(data="in.xlsx",sheet="Selected",mode="bar",xkind="category",
                              series=[{"y":"y"},{"y":"z"}]),self.out)
        self.assertEqual(info["rows"],2)
        self.assertLessEqual(info["limits"][1][0],0)
        self.assertTrue(ET.parse(self.out.with_suffix(".svg")).findall(".//{*}text"))
        self.assertTrue(self.out.with_suffix(".pdf").read_bytes().startswith(b"%PDF"))

    def test_bound_ports(self):
        b=Board(500,180,130)
        b.node("a",(15,50,160,65),"P & Q")
        b.node("b",(300,50,160,65),"AC")
        b.wire(("a","E"),("b","W"))
        b.save(self.out,100)
        root=ET.parse(self.out.with_suffix(".drawio"))
        edge=root.find(".//mxCell[@edge='1']")
        self.assertEqual((edge.get("source"),edge.get("target")),("a","b"))
        self.assertEqual(root.find(".//mxCell[@id='a']").get("value"),"P & Q")

    def test_bad_port_or_duplicate_node(self):
        b=Board()
        b.node("a",(10,20,100,80))
        with self.assertRaises(ValueError):
            b.node("a",(210,20,100,80))
        with self.assertRaises(ValueError):
            b.wire(("a","E"),("missing","W"))

if __name__ == "__main__":
    unittest.main()
