"""NRML 0.4 written as text; ported unchanged from psha_chile8 model/interface/if_nrml.py (from psha_chile7/lib/nrml.py). OpenQuake validates it when the job reads it."""
import xml.etree.ElementTree as ET

NS = "http://openquake.org/xmlns/nrml/0.4"
ET.register_namespace("", NS)
ET.register_namespace("gml", "http://www.opengis.net/gml")
HEAD = '<?xml version="1.0" encoding="utf-8"?>\n<nrml xmlns:gml="http://www.opengis.net/gml" xmlns="http://openquake.org/xmlns/nrml/0.4">\n'


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    root = ET.fromstring(text.encode())
    ET.indent(root, space="    ")
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def mfd(c, r):
    """Incremental MFD from bin centres c and rates r; minMag is the first centre."""
    return (f'<incrementalMFD minMag="{c[0]:.2f}" binWidth="{c[1] - c[0]:.2f}"><occurRates>'
            + " ".join(f"{x:.8e}" for x in r) + "</occurRates></incrementalMFD>")


def complex_fault(sid, name, e, trt, mfd_xml, msr, aspect, rake):
    """e: edges (n, nnode, 3), top edge first."""
    kinds = ["faultTopEdge"] + ["intermediateEdge"] * (len(e) - 2) + ["faultBottomEdge"]
    geo = "".join(f"<{k}><gml:LineString><gml:posList>" + " ".join(f"{x:.5f} {y:.5f} {z:.3f}" for x, y, z in ed)
                  + f"</gml:posList></gml:LineString></{k}>\n" for ed, k in zip(e, kinds))
    return (f'<complexFaultSource id="{sid}" name="{name}" tectonicRegion="{trt}">\n<complexFaultGeometry>\n{geo}'
            f"</complexFaultGeometry>\n<magScaleRel>{msr}</magScaleRel><ruptAspectRatio>{aspect}</ruptAspectRatio>\n"
            f"{mfd_xml}\n<rake>{rake}</rake>\n</complexFaultSource>\n")


def model(path, name, srcs):
    write(path, HEAD + f'<sourceModel name="{name}">\n' + "".join(srcs) + "</sourceModel>\n</nrml>\n")


def logic_tree(path, levels):
    """
    Source-model logic tree, one branching level per entry of levels.

    levels: list of (uncertainty type, [(branch id, value, weight), ...]); the first level is the sourceModel level
    (value: list of files), later levels apply to every source of the model (e.g. setMSRAbsolute). The last branch
    of a set takes the rounding of the weights.
    """
    xml = []
    for k, (ut, brs) in enumerate(levels):
        if abs(sum(w for *_, w in brs) - 1) > 1e-9:
            raise ValueError(f"weights of level {k + 1} do not sum to 1")
        acc, s = 0.0, []
        for i, (bid, v, w) in enumerate(brs):
            ws = f"{1 - acc:.12f}" if i == len(brs) - 1 else f"{w:.12f}"
            acc += float(ws)
            v = " ".join(v) if isinstance(v, (list, tuple)) else v
            s.append(f'<logicTreeBranch branchID="{bid}"><uncertaintyModel>{v}</uncertaintyModel>'
                     f"<uncertaintyWeight>{ws}</uncertaintyWeight></logicTreeBranch>\n")
        xml.append(f'<logicTreeBranchingLevel branchingLevelID="bl{k + 1}">\n<logicTreeBranchSet uncertaintyType="{ut}" '
                   f'branchSetID="bs{k + 1}">\n' + "".join(s) + "</logicTreeBranchSet>\n</logicTreeBranchingLevel>\n")
    write(path, HEAD + '<logicTree logicTreeID="lt_interface">\n' + "".join(xml) + "</logicTree>\n</nrml>\n")


def gmm_tree(path, trt, gsim, args):
    a = "".join(f'\n{k} = "{v}"' for k, v in args.items())
    write(path, HEAD + '<logicTree logicTreeID="lt_gmm">\n<logicTreeBranchingLevel branchingLevelID="gl1">\n'
          f'<logicTreeBranchSet uncertaintyType="gmpeModel" branchSetID="gs1" applyToTectonicRegionType="{trt}">\n'
          f'<logicTreeBranch branchID="g1"><uncertaintyModel>[{gsim}]{a}</uncertaintyModel>'
          "<uncertaintyWeight>1.0</uncertaintyWeight></logicTreeBranch>\n"
          "</logicTreeBranchSet>\n</logicTreeBranchingLevel>\n</logicTree>\n</nrml>\n")
