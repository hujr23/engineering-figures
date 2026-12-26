"""Synthetic contract tests. Set FULL_RENDER=1 to export every recipe to a temp folder."""
from pathlib import Path
import os
import sys
import tempfile
import unittest
import json
from copy import deepcopy
from xml.etree import ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from charts import draw,render,demo,read,CATALOG,style,plt
from chart_data import grid,errors,share,wind_bins,columns
from distributions import normal_scores
from origin_gallery import prepare,samples
from structure import audit,mermaid,dot,prompt
import numpy as np

class Gallery(unittest.TestCase):
    def test_all_templates(self):
        self.assertGreaterEqual(len(CATALOG),100)
        with tempfile.TemporaryDirectory() as td:
            for k in CATALOG:
                with self.subTest(template=k):
                    data=demo(k)
                    self.assertTrue(data["synthetic"])
                    path=Path(td)/(k+".json")
                    path.write_text(json.dumps(data),encoding="utf8")
                    cfg=read(path)
                    try:
                        if os.environ.get("FULL_RENDER")=="1":
                            render(cfg,Path(td)/k)
                            ET.parse(path.with_suffix(".svg"))
                            for ext in (".png",".pdf",".audit.json"):
                                self.assertGreater(path.with_suffix(ext).stat().st_size,100)
                        else:
                            with style():
                                fig=draw(cfg)
                                self.assertTrue(fig.axes)
                                self.assertTrue(any(ax.has_data() for ax in fig.axes))
                    finally:
                        plt.close("all")

    def test_wind_north_and_calm(self):
        t,calm=wind_bins(np.array([359,0,360,90,180,270]),4,np.array([1,1,2,4,0,4]),[.5,2,4])
        self.assertAlmostEqual(t[0,0],200/6)
        self.assertAlmostEqual(t[2,1],100/6)
        self.assertAlmostEqual(calm,100/6)
        self.assertAlmostEqual(t.sum()+calm,100)
        with self.assertRaises(ValueError):
            wind_bins(np.array([999]),4)
    def test_percent_and_error(self):
        s=share(np.array([[1,2],[3,2]]))
        np.testing.assert_allclose(s,[[25,50],[75,50]])
        with self.assertRaises(ValueError):
            share(np.zeros((2,2)))
        for k,key in [("x_error","xerr"),("xy_error","yerr"),("error3d","zerr")]:
            c=demo(k)
            c["data"][key][0]=-1
            _,ys,_,col=columns(c)
            with self.assertRaises(ValueError):
                errors(k,col,ys[0])
        c=demo("band")
        c["data"]["low"][0]=100
        _,ys,_,col=columns(c)
        with self.assertRaises(ValueError):
            errors("band",col,ys[0])
    def test_quantiles(self):
        p,z=normal_scores(11)
        self.assertEqual(z[5],0)
        np.testing.assert_allclose(z,-z[::-1])
        self.assertTrue(np.all(np.diff(p)>0))
    def test_matrix_sources(self):
        c={"kind":"surface","grid":"xyz","data":{"x":[1,2,2,1],"y":[1,2,1,2],"z":[11,22,12,21]}}
        np.testing.assert_equal(grid(c)[-1],[[11,12],[21,22]])
        c["data"]["x"][0]=2
        with self.assertRaises(ValueError):
            grid(c)
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)
            (p/"grid.csv").write_text("y,1,2\n1,11,12\n2,21,22\n")
            (p/"grid.json").write_text('{"kind":"surface","grid":"wide","data":"grid.csv"}')
            np.testing.assert_equal(grid(read(p/"grid.json"))[-1],[[11,12],[21,22]])
    def test_native_mappings(self):
        for c in samples():
            with self.subTest(kind=c["kind"]):
                self.assertTrue(prepare(c)[0])
        c=demo("surface")
        c["data"]["x"][1]+=.03
        with self.assertRaises(ValueError):
            prepare(c)
    def test_psd_integral(self):
        c=demo("periodogram")
        f=draw(c)
        try:
            freq,p=f.axes[0].lines[0].get_data()
            self.assertAlmostEqual(p.sum()*freq[1],np.var(c["data"]["a"]))
        finally:
            plt.close(f)
    def test_missing_and_log(self):
        c=demo("line")
        c["data"]["A"][2]=None
        self.assertTrue(np.isnan(columns(c)[1][0,2]))
        c=demo("loglog")
        c["data"]["hour"][0]=0
        try:
            with self.assertRaises(ValueError):
                draw(c)
        finally:
            plt.close("all")
    def test_diagram_manifest(self):
        s=json.loads((ROOT/"examples"/"model.json").read_text(encoding="utf8"))
        self.assertEqual(audit(s,deepcopy(s)),[])
        self.assertIn("subgraph",mermaid(s))
        self.assertIn("classDef",mermaid(s))
        self.assertEqual(len(prompt(s).splitlines()),7)
        for key in ("extra","missing","direction","name","legend","dim"):
            t=deepcopy(s)
            edge=t["edges"][0]
            if key=="extra":
                t["edges"].append(edge)
            elif key=="missing":
                t["edges"].pop()
            elif key=="direction":
                edge["from"],edge["to"]=edge["to"],edge["from"]
            elif key=="name":
                t["nodes"][0]["label"]="错误"
            elif key=="legend":
                t["legend"]["solid"]="错误"
            else:
                t["nodes"][1]["dimension"]="256"
            self.assertTrue(audit(s,t))
        s["edges"][0]["kind"]="inhibit"
        s["legend"]["inhibit"]="抑制"
        self.assertIn("arrowhead=tee",dot(s))
        with self.assertRaises(ValueError):
            mermaid(s)
        s["edges"][0]["to"]="unknown"
        with self.assertRaises(ValueError):
            dot(s)

if __name__=="__main__":
    unittest.main()
