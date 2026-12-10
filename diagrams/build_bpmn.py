"""Build the BPMN 2.0 XML files (with BPMNDI layout) for the Order-to-Delivery process.

Output: diagrams/bpmn_as_is.bpmn and diagrams/bpmn_to_be.bpmn
They open in https://demo.bpmn.io and in Camunda Modeler.
PNG: run  npx bpmn-to-image diagrams/bpmn_as_is.bpmn:diagrams/bpmn_as_is.png  (see README).

Each element is placed on a grid: (lane, column). The script computes coordinates and
simple orthogonal routes for sequence flows.
"""
from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent
LANE_H = 150
COL_W = 150
POOL_X, POOL_Y = 160, 80
LANE_LABEL_W = 30
X0 = POOL_X + LANE_LABEL_W + 40
SIZES = {"start": (36, 36), "end": (36, 36), "task": (110, 70), "xor": (50, 50), "and": (50, 50)}
TAGS = {"start": "startEvent", "end": "endEvent", "task": "task", "xor": "exclusiveGateway", "and": "parallelGateway"}


def build(name: str, title: str, lanes: list[str], nodes: list[tuple], flows: list[tuple],
          notes: list[tuple] = ()) -> str:
    """nodes: (id, kind, label, lane_index, column, [y_offset]); flows: (source, target, [label]);
    notes: (id, text, lane_index, column, attached_node_id)."""
    ncols = max(n[4] for n in nodes) + 1
    pool_w = LANE_LABEL_W + 80 + ncols * COL_W
    pool_h = LANE_H * len(lanes)
    pos = {}
    for n in nodes:
        nid, kind, _label, lane, col = n[:5]
        dy = n[5] if len(n) > 5 else 0
        w, h = SIZES[kind]
        cx = X0 + col * COL_W + 55
        cy = POOL_Y + lane * LANE_H + LANE_H / 2 + dy
        pos[nid] = (cx - w / 2, cy - h / 2, w, h)

    def route(s: str, t: str) -> list[tuple[float, float]]:
        sx, sy, sw, sh = pos[s]
        tx, ty, tw, th = pos[t]
        scx, scy, tcx, tcy = sx + sw / 2, sy + sh / 2, tx + tw / 2, ty + th / 2
        if tcx > scx + 1:                                    # forward
            if abs(scy - tcy) < 1:
                return [(sx + sw, scy), (tx, tcy)]
            if abs(tcx - scx) < COL_W * 0.6:                  # same column: vertical
                return [(scx, sy + sh if tcy > scy else sy), (tcx, ty if tcy > scy else ty + th)]
            mx = sx + sw + 20
            return [(sx + sw, scy), (mx, scy), (mx, tcy), (tx, tcy)]
        if abs(tcx - scx) < 1:                                # straight down/up
            return [(scx, sy + sh if tcy > scy else sy), (tcx, ty if tcy > scy else ty + th)]
        # backward loop: go below the source, then left, then up into the target
        low = max(sy + sh, ty + th) + 22
        return [(scx, sy + sh), (scx, low), (tcx, low), (tcx, ty + th)]

    proc, shapes, edges = [], [], []
    incoming = {n[0]: [] for n in nodes}
    outgoing = {n[0]: [] for n in nodes}
    for i, f in enumerate(flows):
        fid = f"Flow_{i + 1}"
        outgoing[f[0]].append(fid)
        incoming[f[1]].append(fid)

    lane_members = {i: [] for i in range(len(lanes))}
    for n in nodes:
        lane_members[n[3]].append(n[0])
    proc.append('    <bpmn:laneSet id="LaneSet_1">')
    for i, lname in enumerate(lanes):
        proc.append(f'      <bpmn:lane id="Lane_{i + 1}" name="{escape(lname)}">')
        proc += [f"        <bpmn:flowNodeRef>{m}</bpmn:flowNodeRef>" for m in lane_members[i]]
        proc.append("      </bpmn:lane>")
    proc.append("    </bpmn:laneSet>")
    for n in nodes:
        nid, kind, label = n[:3]
        tag = TAGS[kind]
        inner = [f"      <bpmn:incoming>{x}</bpmn:incoming>" for x in incoming[nid]]
        inner += [f"      <bpmn:outgoing>{x}</bpmn:outgoing>" for x in outgoing[nid]]
        proc.append(f'    <bpmn:{tag} id="{nid}" name="{escape(label)}">')
        proc += inner
        proc.append(f"    </bpmn:{tag}>")
    for i, f in enumerate(flows):
        label = f' name="{escape(f[2])}"' if len(f) > 2 else ""
        proc.append(f'    <bpmn:sequenceFlow id="Flow_{i + 1}"{label} sourceRef="{f[0]}" targetRef="{f[1]}" />')
    for j, (aid, text, lane, col, target) in enumerate(notes):
        proc.append(f'    <bpmn:textAnnotation id="{aid}"><bpmn:text>{escape(text)}</bpmn:text></bpmn:textAnnotation>')
        proc.append(f'    <bpmn:association id="Assoc_{j + 1}" sourceRef="{target}" targetRef="{aid}" />')

    # ---- diagram interchange ----
    shapes.append(f'      <bpmndi:BPMNShape id="Participant_1_di" bpmnElement="Participant_1" isHorizontal="true">'
                  f'<dc:Bounds x="{POOL_X}" y="{POOL_Y}" width="{pool_w}" height="{pool_h}" /></bpmndi:BPMNShape>')
    for i in range(len(lanes)):
        shapes.append(f'      <bpmndi:BPMNShape id="Lane_{i + 1}_di" bpmnElement="Lane_{i + 1}" isHorizontal="true">'
                      f'<dc:Bounds x="{POOL_X + LANE_LABEL_W}" y="{POOL_Y + i * LANE_H}" width="{pool_w - LANE_LABEL_W}" '
                      f'height="{LANE_H}" /></bpmndi:BPMNShape>')
    for n in nodes:
        x, y, w, h = pos[n[0]]
        marker = ' isMarkerVisible="true"' if n[1] == "xor" else ""
        label = ""
        if n[1] in ("start", "end", "xor", "and"):
            label = (f'<bpmndi:BPMNLabel><dc:Bounds x="{x - 30:.0f}" y="{y + h + 4:.0f}" width="{w + 60:.0f}" '
                     f'height="27" /></bpmndi:BPMNLabel>')
        shapes.append(f'      <bpmndi:BPMNShape id="{n[0]}_di" bpmnElement="{n[0]}"{marker}>'
                      f'<dc:Bounds x="{x:.0f}" y="{y:.0f}" width="{w}" height="{h}" />{label}</bpmndi:BPMNShape>')
    for i, f in enumerate(flows):
        pts = "".join(f'<di:waypoint x="{px:.0f}" y="{py:.0f}" />' for px, py in route(f[0], f[1]))
        lbl = ""
        if len(f) > 2:
            pts_ = route(f[0], f[1])
            (ax, ay) = pts_[1] if len(pts_) > 2 else pts_[0]
            lbl = f'<bpmndi:BPMNLabel><dc:Bounds x="{ax + 6:.0f}" y="{ay - 18:.0f}" width="40" height="14" /></bpmndi:BPMNLabel>'
        edges.append(f'      <bpmndi:BPMNEdge id="Flow_{i + 1}_di" bpmnElement="Flow_{i + 1}">{pts}{lbl}</bpmndi:BPMNEdge>')
    for j, (aid, text, lane, col, target) in enumerate(notes):
        ax = X0 + col * COL_W
        ay = POOL_Y + pool_h + 30 + (j % 2) * 70
        shapes.append(f'      <bpmndi:BPMNShape id="{aid}_di" bpmnElement="{aid}"><dc:Bounds x="{ax}" y="{ay}" '
                      f'width="210" height="55" /></bpmndi:BPMNShape>')
        tx, ty, tw, th = pos[target]
        edges.append(f'      <bpmndi:BPMNEdge id="Assoc_{j + 1}_di" bpmnElement="Assoc_{j + 1}">'
                     f'<di:waypoint x="{tx + tw / 2:.0f}" y="{ty + th:.0f}" /><di:waypoint x="{ax + 40}" y="{ay}" />'
                     f'</bpmndi:BPMNEdge>')

    return f'''<?xml version="1.0" encoding="UTF-8"?>
<bpmn:definitions xmlns:bpmn="http://www.omg.org/spec/BPMN/20100524/MODEL"
                  xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI"
                  xmlns:dc="http://www.omg.org/spec/DD/20100524/DC"
                  xmlns:di="http://www.omg.org/spec/DD/20100524/DI"
                  id="Definitions_{name}" targetNamespace="http://jetkiz.example/bpmn"
                  exporter="Jetkiz build_bpmn.py" exporterVersion="1.0">
  <bpmn:collaboration id="Collaboration_1">
    <bpmn:participant id="Participant_1" name="{escape(title)}" processRef="Process_{name}" />
  </bpmn:collaboration>
  <bpmn:process id="Process_{name}" name="{escape(title)}" isExecutable="false">
{chr(10).join(proc)}
  </bpmn:process>
  <bpmndi:BPMNDiagram id="Diagram_1">
    <bpmndi:BPMNPlane id="Plane_1" bpmnElement="Collaboration_1">
{chr(10).join(shapes)}
{chr(10).join(edges)}
    </bpmndi:BPMNPlane>
  </bpmndi:BPMNDiagram>
</bpmn:definitions>
'''


# ------------------------------------------------------------------ AS-IS (manual)
AS_IS_LANES = ["Customer", "Dispatcher", "Partner (restaurant / shop)", "Courier"]
AS_IS_NODES = [
    ("S_start", "start", "Customer is hungry", 0, 0),
    ("A_call", "task", "Call or WhatsApp the order + address", 0, 1),
    ("A_excel", "task", "Write order in Excel (by hand)", 1, 2),
    ("G_split", "and", "", 1, 3),
    ("A_partner_call", "task", "Call partner and dictate the order", 1, 4, -38),
    ("A_prepare", "task", "Prepare order", 2, 5),
    ("A_find", "task", "Look for a free courier in WhatsApp group", 1, 4, 42),
    ("G_found", "xor", "Courier found?", 1, 5, 42),
    ("A_wait", "task", "Wait, call couriers again", 1, 6, 42),
    ("A_go", "task", "Go to partner and wait for the order", 3, 6),
    ("G_join", "and", "", 3, 7),
    ("A_pick", "task", "Pick up the order", 3, 8),
    ("A_search", "task", "Search for the address (no entrance / house No.)", 3, 9),
    ("G_addr", "xor", "Address found?", 3, 10, 35),
    ("A_clarify", "task", "Call customer / dispatcher to clarify", 3, 10, -38),
    ("A_hand", "task", "Hand over the order, take payment", 3, 11),
    ("A_where", "task", "Call dispatcher: 'Where is my order?'", 0, 9),
    ("A_receive", "task", "Receive the order (often late or cold)", 0, 12),
    ("E_end", "end", "Order delivered, no feedback saved", 0, 13),
]
AS_IS_FLOWS = [
    ("S_start", "A_call"), ("A_call", "A_excel"), ("A_excel", "G_split"),
    ("G_split", "A_partner_call"), ("G_split", "A_find"),
    ("A_partner_call", "A_prepare"), ("A_find", "G_found"),
    ("G_found", "A_go", "yes"), ("G_found", "A_wait", "no"), ("A_wait", "A_find"),
    ("A_prepare", "G_join"), ("A_go", "G_join"), ("G_join", "A_pick"), ("A_pick", "A_search"),
    ("A_pick", "A_where"),
    ("A_search", "G_addr"), ("G_addr", "A_hand", "yes"), ("G_addr", "A_clarify", "no"), ("A_clarify", "A_search"),
    ("A_hand", "A_receive"), ("A_receive", "E_end"),
]
AS_IS_NOTES = [
    ("Note_1", "Bottleneck: manual entry, address errors, 3-15 min to dispatch (estimate)", 1, 1, "A_excel"),
    ("Note_2", "Bottleneck: courier chosen by phone, uneven workload, no data", 1, 4, "A_find"),
    ("Note_3", "Bottleneck: address search +10-25 min and extra calls (courier experience)", 3, 8, "A_search"),
    ("Note_4", "No tracking: customers call the dispatcher", 0, 10, "A_where"),
]

# ------------------------------------------------------------------ TO-BE (with Jetkiz system)
TO_BE_LANES = ["Customer", "Jetkiz system", "Dispatcher", "Partner (restaurant / shop)", "Courier"]
TO_BE_NODES = [
    ("S_start", "start", "Customer is hungry", 0, 0),
    ("T_order", "task", "Order in app / web: items, map pin, address details", 0, 1),
    ("T_validate", "task", "Check required address fields and map point", 1, 2),
    ("G_valid", "xor", "Address complete?", 1, 3),
    ("T_fix", "task", "Add entrance, floor or landmark", 0, 3),
    ("G_split", "and", "", 1, 4),
    ("T_send", "task", "Send order to partner automatically", 1, 5, -40),
    ("T_recommend", "task", "Recommend courier (same zone, lowest load)", 1, 5, 40),
    ("T_prepare", "task", "Confirm and prepare the order", 3, 6),
    ("T_approve", "task", "Check and assign recommended courier (1 click)", 2, 6),
    ("T_accept", "task", "Accept order in courier app", 4, 7),
    ("G_join", "and", "", 4, 8),
    ("T_pick", "task", "Pick up, status 'picked up'", 4, 9),
    ("T_track", "task", "Update status, notify customer (tracking)", 1, 10),
    ("T_deliver", "task", "Deliver with verified address; call customer from app if needed", 4, 10),
    ("T_rate", "task", "Rate delivery and write a review", 0, 11),
    ("T_kpi", "task", "Save timestamps, update KPIs and forecast data", 1, 12),
    ("E_end", "end", "Order delivered and measured", 1, 13),
]
TO_BE_FLOWS = [
    ("S_start", "T_order"), ("T_order", "T_validate"), ("T_validate", "G_valid"),
    ("G_valid", "T_fix", "no"), ("T_fix", "T_validate"), ("G_valid", "G_split", "yes"),
    ("G_split", "T_send"), ("G_split", "T_recommend"),
    ("T_send", "T_prepare"), ("T_recommend", "T_approve"), ("T_approve", "T_accept"),
    ("T_prepare", "G_join"), ("T_accept", "G_join"), ("G_join", "T_pick"),
    ("T_pick", "T_track"), ("T_pick", "T_deliver"), ("T_deliver", "T_rate"), ("T_rate", "T_kpi"), ("T_kpi", "E_end"),
]
TO_BE_NOTES = [
    ("Note_1", "Address problem is solved at checkout, not on the street", 1, 2, "T_validate"),
    ("Note_2", "DSS: system recommends, dispatcher decides (human-in-the-loop)", 2, 5, "T_approve"),
    ("Note_3", "Every status has a timestamp -> BI dashboard and AI forecast", 1, 10, "T_kpi"),
]

if __name__ == "__main__":
    (OUT / "bpmn_as_is.bpmn").write_text(build("AsIs", "Jetkiz Order-to-Delivery (AS-IS, manual)", AS_IS_LANES,
                                               AS_IS_NODES, AS_IS_FLOWS, AS_IS_NOTES), encoding="utf-8")
    (OUT / "bpmn_to_be.bpmn").write_text(build("ToBe", "Jetkiz Order-to-Delivery (TO-BE, with the system)", TO_BE_LANES,
                                               TO_BE_NODES, TO_BE_FLOWS, TO_BE_NOTES), encoding="utf-8")
    print("Saved bpmn_as_is.bpmn and bpmn_to_be.bpmn")
