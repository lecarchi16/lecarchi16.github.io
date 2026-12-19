"""저장소의 개념 노트 md를 공개용 정적 HTML(docs/)로 뽑는다. 저장소 밖 파일은 읽지 않는다."""

import hashlib
import html
import json
import os
import posixpath
import re
import shutil
from pathlib import Path
from urllib.parse import quote, unquote

import yaml
from flask import Flask, render_template_string

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "docs"

SITE_BRAND = "컴퓨터 시스템"
SITE_SUB = "컴퓨터 아키텍처 · 프로그래밍 언어 · 컴파일러 · 그래픽스"
# (분야 이름, 화면 이름, 저장소·사이트 폴더, Study\CS 안의 원래 자리) — 공개할 분야만.
# 번호 = 튜링 기계에서 하드웨어로 내려가는 흐름. md의 상대 링크는 원래 자리 기준으로 쓰여 있다.
FIELDS = [("Theory_of_Computation", "계산 이론", "01_Theory_of_Computation", "CS_Core/Theory_Math/Theory_of_Computation"),
          ("Programming_Languages", "프로그래밍 언어", "02_Programming_Languages", "CS_Core/Languages/Programming_Languages"),
          ("Compilers", "컴파일러", "03_Compilers", "CS_Core/Languages/Compilers"),
          ("Computer_Graphics", "그래픽스", "05_Computer_Graphics", "CS_Domains/Graphics/Computer_Graphics"),
          ("Verification", "검증", "06_Verification", "CS_Core/Languages/Verification"),
          ("Operating_Systems", "운영체제", "07_Operating_Systems", "CS_Core/Systems/Operating_Systems")]
ARCH_LABEL = "컴퓨터 아키텍처"
ARCH_DIR = "04_Computer_Architecture"
ARCH_FIRST = "00-01_System_Data_Movement"  # 상단 메뉴가 여는 첫 단원 — 왼쪽에 전체 목차
ARCH_STUDY = "Computer_Architecture/Notes"
ARCH_NOTES = ROOT / ARCH_DIR / "notes"
# 상대 링크를 풀 때만 쓰는 가상의 Study\CS 뿌리 — 실제 파일시스템은 보지 않는다
VROOT = "/study"

# 첫 화면: 칩에서 위로 쌓는다. 컴퓨터 구조에서 [컴파일러 → 프로그래밍 언어]·[OS]·[Accelerator → GPU·NPU]로 갈라지고,
# 그래픽스는 GPU 위. 계산 이론은 층이 아니라 전체를 감싸는 바탕. (층 이름, 한 줄 설명, 대표 노트, 아래 층과 맞닿는 곳, 아래 층 번호)
STAGES = [
    ("Digital Logic & VLSI", "트랜지스터에서 게이트·플립플롭·FSM까지 — 소자, 디지털 논리, HDL",
     ["14-02_MOSFET", "14-03_CMOS_Gates", "14-06_EDA_Synthesis_PnR", "01-01_Number_Systems_Boolean_Algebra",
      "01-02_Combinational_Logic", "01-03_Sequential_Logic", "01-05_HDL"], None, None),
    ("Computer Architecture", "명령어를 실행하는 기계 — ISA, 파이프라인, 캐시, 메모리, 입출력",
     # 부품 종류별 묶음 — 이름 없는 첫 묶음은 칩 없이 왼쪽 목록 맨 위(상단 메뉴가 여는 곳)
     [(None, ["00-01_System_Data_Movement"]),
      # ISA는 CPU가 지키는 계약이라 CPU 묶음 맨 앞
      ("CPU", ["00-02_CPU_Stack", "02-01_ISA", "02-02_ISA_RISC-V", "02-03_ISA_ARM", "02-04_ISA_x86",
               "02-05_Computer_Arithmetic", "02-06_Assembler_Linker_Loader", "02-07_Memory_Ordering", "04-01_Datapath", "04-02_Pipelining", "04-03_Branch_Prediction",
               "04-04_Parallelism_ILP_TLP_DLP", "04-05_Flynn_Taxonomy", "04-06_VLIW_EPIC", "04-07_Synchronization_Atomics",
               "04-08_CPU_Microarchitecture_OoO", "04-09_Microarchitecture_In_Real_Chips",
               "04-10_Asymmetric_Heterogeneous_Cores"]),
      ("캐시", ["05-01_Cache_Memory_Hierarchy", "05-02_Cache_Coherence", "05-08_Prefetching_Compression"]),
      ("메모리 (DRAM·HBM)", ["05-03_Virtual_Memory_MMU_TLB", "05-04_DRAM_Organization", "05-05_DDR_LPDDR",
                            "05-06_HBM", "05-07_PIM_NDP", "05-09_Persistent_Memory"]),
      ("인터커넥트 (PCIe·CXL)", ["09-01_Interconnection_Networks", "09-02_PCIe", "09-03_CXL", "09-04_UCIe_Chiplets",
                                "09-05_CoWoS_2.5D_Packaging", "09-06_Scale_Up_Fabric", "09-07_GPU_Collectives_Symmetric_Memory",
                                "09-08_Photonic_Interconnect"]),
      ("OS 접점", ["06-01_Interrupts_Exceptions", "06-02_Privilege_Modes_Protection", "06-03_Virtualization_Hypervisor"]),
      ("시스템 (SoC·데이터센터)", ["11-01_SoC_Real_Time_Heterogeneous", "11-02_Embedded_Systems", "11-03_FPGA",
                                 "11-04_FPGA_Datacenter", "11-05_Datacenter_Architecture", "11-06_Datacenter_Offload",
                                 "11-07_Datacenter_LLM_Cluster"]),
      ("AI 워크로드", ["10-01_Transformer", "10-02_Training_vs_Inference", "10-03_Low_Precision_Formats",
                      "10-04_FP4_KV_Cache", "10-07_Sparse_Attention_Indexer", "10-09_Edge_On_Device_Inference",
                      "10-10_Edge_Hardware_LLM"]),
      ("성능·전력", ["03-01_Performance_Amdahls_Law", "03-02_Roofline_Model", "03-03_Simulation_Methodology",
                    "13-01_Power_Modeling", "13-02_Power_DVFS_Thermal", "13-03_Edge_Sensor_Energy", "13-04_Carbon_Footprint"]),
      ("보안", ["12-01_Hardware_Security", "12-02_RowHammer", "12-03_GPU_Security", "12-04_FHE"]),
      ("신흥 컴퓨팅", ["15-01_Non_Von_Neumann", "15-02_Ising_Annealing", "15-03_Quantum_AI_For_Design",
                      "15-04_LLM_Agent_Microarchitecture"])],
     "회로로 데이터패스와 제어 FSM을 만든다", 0),
    ("Compiler & Runtime", "소스를 기계어로, 모델을 GPU·NPU 커널로",
     [("범용 (GCC·LLVM)", ["01_Compiler_Flow", "02_Build_Toolchain", "11-08_Compiler_Code_Generation"]),
      ("GPU (CUDA·HIP·SYCL)", ["07-02_GPU_Compiler"]),
      ("ML (XLA·TVM·Triton·torch.compile)", [("11-09_Compiler_Dataflow_Dynamic_Kernels", "데이터플로·동적 커널")]),
      ("LLM 서빙 런타임 (vLLM·SGLang)", ["10-05_LLM_Serving", "10-06_PD_Disaggregation", "10-08_Looped_Model_Serving"]),
      ("실행 모델", ["18_Execution_Models"])],
     "ISA — 하드웨어가 실행할 명령어를 컴파일러가 만든다", 1),
    ("Programming Languages", "프로그램의 뜻 — 문법, 의미론, 타입",
     ["01_Syntax_and_Syntactic_Sugar", "02_Semantics", "04_Functions_and_Lambda_Calculus",
      "08_Control_and_Continuations", "09_Type_Systems", "12_Type_Inference"],
     "언어의 문법과 의미를 컴파일러가 구현한다", 2),
    ("Accelerator", "한 가지 일을 크게 병렬로 하는 전용 하드웨어 — DSA, CGRA",
     ["08-01_DSA", "08-06_CGRA", "08-07_DSA_Sparse_Matrix_Graph", "08-08_DSA_Crypto_SAT_Vision"],
     "CPU가 맡기는 병렬 연산을 전용 하드웨어가 맡는다", 1),
    ("GPU", "수천 개 스레드를 warp로 묶어 돌리는 SIMT 프로세서",
     # 강의 순서 — 코어 설계는 디지털 논리의 ALU·곱셈기에서 이어진다
     [("코어 설계", [("07-01_GPU_Architecture", "1강 SM 구조"), ("07-05_CUDA_Core_Design", "2강 CUDA 코어"),
                    ("07-06_Tensor_Core_Design", "3강 텐서코어")]),
      ("시스템", [("07-03_GPU_Multitenancy", "4강 멀티테넌시"), ("07-04_GPU_Storage", "5강 GPU × 저장장치")])],
     "그래픽스와 범용 병렬 연산", 4),
    ("NPU", "신경망 행렬 연산 전용 — systolic array, 희소성",
     ["08-02_AI_Accelerators", "08-03_Accelerator_Sparsity", "08-04_Accelerator_Multitenancy",
      "08-05_Wafer_Scale_Accelerators"],
     "신경망 연산", 4),
    ("Computer Graphics", "GPU 위의 렌더링 파이프라인 — 장면을 화면 픽셀로",
     ["00_Rendering_Pipeline_Overview", "01_Shaders_And_Graphics_APIs", "03_Space_And_Transformations", "09_Rasterization"],
     "GPU가 렌더링 파이프라인을 돌린다", 5),
    ("Theory of Computation", "모든 층의 바탕 — 무엇을 계산할 수 있나: 오토마타, 형식 언어, 튜링 기계",
     ["01_Automata_And_Programming_Languages", "02_Formal_Language_Two_Roles", "03_Automata_To_Hardware_FSM"],
     None, None),
    ("Verification", "계산 이론에서 이어짐 — 각 층이 명세대로 동작하는지 확인·증명: 테스팅, 프로그램 분석, 모델 체킹, 연역적 검증",
     ["00_Common_Foundations", "01_Testing_Theory", "03_Program_Analysis", "04_Automated_Reasoning", "05_Model_Checking",
      "06_Deductive_Verification"],
     None, None),
    # 컴파일러와 같은 높이의 시스템 소프트웨어 — 번역이 아니라 실행·자원 관리라 프로그래밍 언어와 다른 갈래
    ("Operating Systems", "프로그램을 실행하고 자원을 나눠주는 시스템 소프트웨어 — 프로세스, 스케줄링, 동기화, 가상메모리, 파일시스템",
     [("가상화", []), ("병행성", []), ("영속성", [])],
     "특권 모드·인터럽트·가상메모리 — ISA의 특권 부분을 OS가 쓴다", 1),
    # 메모리 계층의 맨 아래 — 강의 순서로 묶는다
    ("Storage", "전원이 꺼져도 데이터를 담는 장치 — NAND 플래시, SSD 컨트롤러·FTL, 신뢰성, 저장 시스템 소프트웨어",
     [("기초", [("16-01_SSD_Organization", "1강 SSD 구조"), ("05-10_NAND_Flash", "2강 NAND 셀·동작"),
               ("16-02_Advanced_NAND_Commands", "3강 고급 NAND 명령")]),
      ("FTL", [("16-03_FTL_Address_Translation_GC", "4강 주소 변환·GC"), ("16-04_GC_Optimizations", "5강 GC 최적화"),
               ("16-05_Mapping_Cache", "6강 매핑 캐시"), ("16-06_Mapping_Advanced", "7강 매핑 II·ZNS"),
               ("16-07_Wear_Leveling", "8강 wear leveling")]),
      ("신뢰성·보안", [("16-08_NAND_Reliability_ECC", "9강 신뢰성·ECC"), ("16-10_Storage_Security", "10강 보안")]),
      ("시스템", [("16-09_Cross_Layer_NVMe", "11강 NVMe·계층 간 최적화"), ("16-12_Storage_IO_Stack", "12강 I/O 스택"),
                 ("05-13_SSD_File_Systems", "13강 SSD 배치·파일시스템"), ("05-12_Storage_Systems_RAID", "14강 RAID"),
                 ("16-11_In_Storage_Processing", "15강 저장장치 안 연산"), ("05-11_HBF", "부록 HBF")])],
     "메모리 계층의 맨 아래 — DMA·NVMe로 메모리와 데이터를 주고받는다", 1),
]
THEORY = 8
VERIFY = 9
KID_ORDER = [2, 10, 4, 11]
# 위 목록 밖의 노트가 어느 층에 속하는지 — 분야 폴더가 기본, 아키텍처는 단원 번호(앞 2자리·5자리)로 나눈다
STAGE_BY_DIR = {"03_Compilers": 2, "02_Programming_Languages": 3, "05_Computer_Graphics": 7, "01_Theory_of_Computation": 8,
                "06_Verification": 9, "07_Operating_Systems": 10}
ARCH_UNIT_STAGE = {"01": 0, "14": 0, "07": 5, "08": 4, "08-02": 6, "08-03": 6, "08-04": 6, "08-05": 6,
                   "16": 11, "05-10": 11, "05-11": 11, "05-12": 11, "05-13": 11}
STAGE_OVERRIDE = {"18_Execution_Models": 2, "07-02_GPU_Compiler": 2, "11-08_Compiler_Code_Generation": 2,
                  "11-09_Compiler_Dataflow_Dynamic_Kernels": 2, "10-05_LLM_Serving": 2, "10-06_PD_Disaggregation": 2,
                  "10-08_Looped_Model_Serving": 2}

# 상단 메뉴·왼쪽 목록의 분야 = 첫 화면 그림. (속한 층 번호, 분야 개요 폴더) — 파일 위치·주소는 그대로
NAV_LAYERS = [([8], "01_Theory_of_Computation"), ([9], "06_Verification"), ([0], None), ([1], None), ([11], None),
              ([2], "03_Compilers"), ([3], "02_Programming_Languages"), ([10], "07_Operating_Systems"), ([4, 5, 6], None),
              ([7], "05_Computer_Graphics")]
NAV_OF_STAGE = {st: i for i, (sts, _) in enumerate(NAV_LAYERS) for st in sts}

# 링크·그림 주소가 이 꼴이면 비공개 자료를 가리키는 것 — 빌드 실패.
BAD_TARGET = re.compile(r"^/|\.pdf\b|^[A-Za-z]:[\\/]|localhost|127\.0\.0\.1|\.md\b", re.I)
# 본문 글자로 남은 내부 경로·파일명 — 유출은 아니지만 보고한다.
TEXT_MENTIONS = {"내부 폴더명": r"_(?:Papers|Courses|Books|Labs)\b",
                 "Atlas 주소": r"/(?:arch|cs)/[a-z]+", "PDF 파일명": r"[\w.-]+\.pdf\b"}

_MD_LINK_RE = re.compile(r"(!?)\[([^\[\]]*)\]\(([^)\s]*)\)")
_HTML_A_RE = re.compile(r'<a\s[^>]*href="([^"]*)"[^>]*>(.*?)</a>', re.S)
_HTML_IMG_RE = re.compile(r'<img\s[^>]*src="([^"]*)"[^>]*>', re.S)
_ALT_RE = re.compile(r'alt="([^"]*)"')
_ATTR_RE = re.compile(r'(?:href|src)="([^"]*)"')
_WIKI_RE = re.compile(r"\[\[([^\[\]|]+?)(?:\|([^\[\]]+?))?\]\]")
_CODE_RE = re.compile(r"(```[\s\S]*?```|`[^`\n]*`)")
_FRONTMATTER_RE = re.compile(r"^---\n([\s\S]*?)\n---\n?")


def load_templates():
    text = (ROOT / "templates.html").read_text(encoding="utf-8")
    parts = re.split(r"^<!--@@ (\w+) @@-->\n", text, flags=re.M)
    return {parts[i]: parts[i + 1][:-1] for i in range(1, len(parts), 2)}


TPL = load_templates()


def strip_frontmatter(text):
    return re.sub(r"^---[\s\S]*?---\n", "", text)


def strip_orientation_quote(md):
    """제목 바로 뒤의 vault 안내 인용문단은 공개 화면에 보이지 않게 뺀다."""
    return re.sub(r"(^#[^\n]*\n)\n*(?:>[^\n]*\n)+\n*", r"\1\n", md, count=1, flags=re.M)


def parse_frontmatter(text):
    m = _FRONTMATTER_RE.match(text)
    if not m:
        return {}, text
    try:
        data = yaml.safe_load(m.group(1)) or {}
    except Exception:
        data = {}
    return (data if isinstance(data, dict) else {}), text[m.end():]


def as_list(v):
    return [] if v is None else [str(x) for x in v] if isinstance(v, list) else [str(v)]


def h1_title(path, fallback):
    m = re.search(r"^#\s+(.+)$", strip_frontmatter(path.read_text(encoding="utf-8")), re.M)
    return m.group(1).strip() if m else fallback


def by_name(paths):
    return sorted(paths, key=lambda p: p.name.lower())


def arch_index():
    """아키텍처 노트 {stem: {title, aliases}}. 제목 = frontmatter title → 첫 제목 → 파일명."""
    idx = {}
    for p in by_name(ARCH_NOTES.glob("*.md")):
        fm, body = parse_frontmatter(p.read_text(encoding="utf-8"))
        title = fm.get("title")
        if not title:
            m = re.search(r"^#\s+(.+)$", body, re.M)
            title = m.group(1).strip() if m else p.stem
        idx[p.stem] = {"title": str(title), "aliases": as_list(fm.get("aliases"))}
    return idx


def arch_groups(idx):
    """단원 순서는 units.json, 거기 없는 노트는 '기타'로 덧붙인다."""
    units = json.loads((ROOT / "units.json").read_text(encoding="utf-8"))
    known, groups = set(), []
    for g in units:
        topics = [t for t in g["topics"] if t["stem"] in idx]
        known.update(t["stem"] for t in topics)
        if topics:
            groups.append({"label": g["label"], "topics": topics})
    extra = sorted(s for s in idx if s not in known)
    if extra:
        groups.append({"label": "기타", "topics": [{"stem": s, "name": idx[s]["title"]} for s in extra]})
    return groups


def resolve_arch_stem(target, idx):
    """[[HBM]]처럼 번호를 뗀 이름·별칭도 겹치지 않을 때만 받아 준다."""
    if target in idx:
        return target
    buckets = {}
    for s, meta in idx.items():
        for key in [re.sub(r"^\d+(?:-\d+)?_", "", s)] + meta["aliases"]:
            buckets.setdefault(key, []).append(s)
    hit = buckets.get(target, [])
    return hit[0] if len(hit) == 1 else None


def field_notes(notes_dir):
    """분야 노트 목록(평평하게). 'NN-k' 하위절은 부모 번호로 묶고, 번호 없는 노트는 따로 낸다."""
    notes, aux = [], []
    for n in by_name(notes_dir.glob("*.md")):
        m = re.search(r"^title:\s*(.+)$", n.read_text(encoding="utf-8")[:600], re.M)
        num_m = re.match(r"^(\d+(?:-\d+)?)_", n.stem)
        title_raw = m.group(1).strip() if m else n.stem
        if not num_m:
            aux.append({"stem": n.stem, "title": title_raw, "path": n})
            continue
        num = num_m.group(1)
        if re.match(r"^\d+-0$", num):  # "06-0"은 하위절이 아니라 그 묶음의 부모
            num = num[:-2]
        sub_m = re.match(r"^(\d+)-\d+$", num)
        parent_m = re.match(r"^(.+?) — (.+)$", title_raw) if sub_m else None
        notes.append({"stem": n.stem, "num": num, "path": n,
                      "title": parent_m.group(2).strip() if parent_m else title_raw,
                      "group_label": parent_m.group(1).strip() if parent_m else None,
                      "group_num": sub_m.group(1) if sub_m else None})
    buckets = {}
    for n in notes:
        if n["group_num"]:
            buckets.setdefault(n["group_num"], {"root": None, "children": []})["children"].append(n)
    for n in notes:
        if not n["group_num"] and n["num"] in buckets:
            buckets[n["num"]]["root"] = n
    flat, emitted = [], set()
    for n in notes:
        key = n["group_num"] or (n["num"] if n["num"] in buckets else None)
        if not key:
            flat.append(n)
            continue
        if key in emitted:
            continue
        emitted.add(key)
        b = buckets[key]
        if len(b["children"]) >= 2:
            if b["root"]:
                flat.append(dict(b["root"], num=key))
            flat.extend(b["children"])
        else:
            if b["root"]:
                flat.append(b["root"])
            for c in b["children"]:
                flat.append(dict(c, title=f'{c["group_label"]} — {c["title"]}') if c["group_label"] else c)
    return flat, aux


def collect_pages(idx):
    """공개 페이지 목록: {src, vsrc, out, title, ...}. 링크 해석의 기준표이기도 하다."""
    pages = []
    for stem, meta in idx.items():
        pages.append({"kind": "arch", "src": ARCH_NOTES / f"{stem}.md", "vsrc": f"{ARCH_STUDY}/{stem}.md",
                      "out": f"{ARCH_DIR}/{stem}.html", "stem": stem, "title": meta["title"]})
    fields = []
    for fslug, label, outdir, study in FIELDS:
        readme = ROOT / outdir / "README.md"
        if not readme.is_file():
            raise SystemExit(f"분야 {fslug}의 README가 없음: {readme}")
        flat, aux = field_notes(ROOT / outdir / "notes")
        notes = []
        for n in flat:
            title = str(n["title"]).strip('"')
            if title == n["stem"]:  # frontmatter title이 없으면 본문 첫 제목을 쓴다
                title = h1_title(n["path"], title)
            notes.append({"stem": n["stem"], "num": n.get("num"), "title": title, "path": n["path"]})
        for n in aux:
            notes.append({"stem": n["stem"], "num": None, "title": h1_title(n["path"], n["title"]), "path": n["path"]})
        field = {"fslug": fslug, "label": label, "dir": outdir, "dslug": study.split("/")[1], "notes": notes}
        fields.append(field)
        pages.append({"kind": "field", "src": readme, "vsrc": f"{study}/README.md", "out": f"{outdir}/index.html",
                      "stem": "README", "title": label, "field": field})
        for n in notes:
            pages.append({"kind": "fnote", "src": n["path"], "vsrc": f"{study}/notes/{n['path'].name}",
                          "out": f"{outdir}/{n['stem']}.html", "stem": n["stem"], "title": n["title"],
                          "field": field, "note": {k: n[k] for k in ("stem", "num", "title")}})
    return pages, fields


def rel_href(page, target_out, anchor=""):
    rel = posixpath.relpath(target_out, posixpath.dirname(page["out"]) or ".")
    return quote(rel, safe="/.-_") + anchor


def vkey(path):
    return posixpath.normpath(path.replace("\\", "/")).lower()


class Linker:
    def __init__(self, pages, idx):
        self.idx = idx
        self.by_vsrc = {vkey(f"{VROOT}/{p['vsrc']}"): p for p in pages}
        self.by_stem = {}
        for p in pages:
            if p["stem"] != "README":
                self.by_stem.setdefault(p["stem"], p)
        # 노트 안에 남은 Atlas 주소도 공개 페이지로 잇는다
        self.by_route = {f"/arch/notes/{p['stem']}": p for p in pages if p["kind"] == "arch"}
        for p in pages:
            if p["kind"] == "field":
                self.by_route[f"/cs/domain/{p['field']['dslug']}/{p['field']['fslug']}"] = p
            elif p["kind"] == "fnote":
                self.by_route[f"/cs/domain/{p['field']['dslug']}/{p['field']['fslug']}/{p['stem']}"] = p

    def resolve(self, page, target):
        """링크 대상 → 공개 페이지(있으면), 앵커."""
        path, _, anchor = target.partition("#")
        anchor = f"#{anchor}" if anchor else ""
        if not path:
            return None, anchor
        if path.startswith("/"):
            return self.by_route.get(re.sub(r"/+$", "", path)), anchor
        if re.match(r"^[a-z]+:", path, re.I):
            return None, anchor
        f = vkey(posixpath.join(VROOT, posixpath.dirname(page["vsrc"]), path))
        return self.by_vsrc.get(f) or self.by_vsrc.get(f"{f}/readme.md"), anchor

    def wiki(self, page, m):
        target, alias = m.group(1).strip(), m.group(2)
        stem = re.sub(r"\.md$", "", target.split("#")[0], flags=re.I).split("/")[-1]
        hit = self.by_stem.get(stem)
        if page["kind"] == "arch" and not hit:
            resolved = resolve_arch_stem(stem, self.idx)
            hit = self.by_stem.get(resolved) if resolved else None
        label = (alias or (hit["title"] if hit else stem)).strip()
        return f"[{label}]({rel_href(page, hit['out'])})" if hit else label


_META_RE = re.compile(r"AI 초안|자동 초안|사람 검증|사람 검토|그룹 \d+편 중")


def strip_meta_quote(text):
    """인용문 속 작업 메모 문장만 뺀다. 같은 인용문 안의 다른 문장과 코드블록은 그대로 둔다."""
    out, dropping, prev_ended, in_code = [], False, True, False
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            in_code = not in_code
        if in_code or not line.startswith(">"):
            out.append(line)
            dropping, prev_ended = False, True
            continue
        inner = line[1:].strip()
        if _META_RE.search(inner):
            dropping = True
        elif not (dropping and not prev_ended):  # 메모 문장이 다음 줄로 이어진 경우만 계속 뺀다
            dropping = False
        if not dropping:
            out.append(line)
        prev_ended = bool(re.search(r"[.!?。)]$|다\.?$", inner))
    return "\n".join(out)


def publicize_md(page, linker):
    """frontmatter·안내 인용 제거, 공개 페이지 간 링크는 상대경로로, 그 밖은 글자만, 로컬 그림은 설명만."""
    text = strip_frontmatter(page["src"].read_text(encoding="utf-8"))
    if page["kind"] != "arch":
        text = strip_orientation_quote(text)
    else:
        text = strip_meta_quote(text)

    def md_link(m):
        bang, label, target = m.groups()
        if target.startswith(("http://", "https://", "mailto:")) or target.startswith("#"):
            return m.group(0)
        if bang:
            return f"*{label}*" if label else ""
        hit, anchor = linker.resolve(page, target)
        if hit:
            return f"[{label}]({rel_href(page, hit['out'], anchor)})"
        # VPN[31:22](10비트) 같은 표기는 링크가 아니다 — 글자를 그대로 보여준다
        if not re.search(r"[/.]", target):
            return f"\\[{label}\\]({target})"
        return label

    def a_tag(m):
        target, inner = m.groups()
        if target.startswith(("http://", "https://", "mailto:", "#")):
            return m.group(0)
        hit, anchor = linker.resolve(page, target)
        return f'<a href="{rel_href(page, hit["out"], anchor)}">{inner}</a>' if hit else inner

    def img_tag(m):
        if m.group(1).startswith(("http://", "https://", "data:")):
            return m.group(0)
        alt = _ALT_RE.search(m.group(0))
        return f"<p><em>{alt.group(1)}</em></p>" if alt else ""

    def segment(seg):
        seg = _MD_LINK_RE.sub(md_link, seg)
        seg = _HTML_A_RE.sub(a_tag, seg)
        seg = _HTML_IMG_RE.sub(img_tag, seg)
        # 위키링크가 만든 링크를 위 md 링크 처리가 다시 건드리지 않도록 마지막에 바꾼다
        return _WIKI_RE.sub(lambda m: linker.wiki(page, m), seg)

    parts = _CODE_RE.split(text)
    return "".join(p if i % 2 else segment(p) for i, p in enumerate(parts))


def bad_targets(text, out_rel=None):
    """비공개 주소를 가리키거나, docs/ 안에 실제로 없는 파일을 가리키는 링크."""
    text = "".join(p for i, p in enumerate(_CODE_RE.split(text)) if i % 2 == 0)
    targets = [m.group(3) for m in re.finditer(r"(?<!\\)(!?)\[([^\[\]]*)\]\(([^)\s]*)\)", text)]
    targets += _ATTR_RE.findall(text)
    bad = []
    for t in targets:
        if t.startswith(("http://", "https://", "mailto:", "data:", "#")) or re.search(r"\{\{|' \+|\$\{", t):
            continue
        if BAD_TARGET.search(t):
            bad.append(t)
        elif out_rel is not None:
            path = unquote(t.split("#")[0].split("?")[0])
            if path and not (OUT / posixpath.dirname(out_rel) / path).resolve().is_file():
                bad.append(f"없는 파일: {t}")
    return bad


def site_nav(depth, nav, cur=None):
    up = "../" * depth
    out = []
    for i, n in enumerate(nav):
        on = ' class="on"' if i == cur else ""
        out.append(f'    <a href="{up}{n["href"]}"{on}>{html.escape(n["name"])}</a>' + chr(10))
    return "".join(out)


def public_head(title, depth, nav, cur=None):
    up = "../" * depth
    return (TPL["head"].replace("@TITLE@", html.escape(title)).replace("@BRANDHREF@", f"{up}index.html")
            .replace("@AXISNAV@", site_nav(depth, nav, cur)).replace("@UP@", up)
            .replace("@CSSV@", asset_version("site.css")).replace("@JSV@", asset_version("site.js")))


def asset_version(name):
    """공통 CSS·JS 주소에 붙일 내용 해시 — 고치면 주소가 바뀌어 브라우저 캐시를 건너뛴다."""
    return hashlib.sha1((ROOT / "static" / name).read_bytes()).hexdigest()[:8]


def note_links(pages, linker):
    """노트 → 노트 링크(위키링크·md 링크) 집합. 코드블록 안은 보지 않는다."""
    out = {}
    for p in pages:
        if p["kind"] == "field":
            continue
        text = strip_frontmatter(p["src"].read_text(encoding="utf-8"))
        text = "".join(s for i, s in enumerate(_CODE_RE.split(text)) if i % 2 == 0)
        hits = set()
        for m in _WIKI_RE.finditer(text):
            stem = re.sub(r"\.md$", "", m.group(1).strip().split("#")[0], flags=re.I).split("/")[-1]
            hit = linker.by_stem.get(stem)
            if not hit and p["kind"] == "arch":
                resolved = resolve_arch_stem(stem, linker.idx)
                hit = linker.by_stem.get(resolved) if resolved else None
            if hit:
                hits.add(hit["out"])
        for m in _MD_LINK_RE.finditer(text):
            hit, _ = linker.resolve(p, m.group(3))
            if hit and hit["kind"] != "field":
                hits.add(hit["out"])
        hits.discard(p["out"])
        out[p["out"]] = hits
    return out


def short_title(t):
    """첫 화면 칩용 — 줄표·괄호 뒤 부제를 뗀다(좁은 화면에서 칩이 넘치지 않게)."""
    return t.split(" — ")[0].split(" (")[0].strip()


def page_field(p):
    return ARCH_DIR if p["kind"] == "arch" else p["field"]["dir"]


def stage_of(p):
    if p["stem"] in STAGE_OVERRIDE:
        return STAGE_OVERRIDE[p["stem"]]
    if p["kind"] == "arch":
        return ARCH_UNIT_STAGE.get(p["stem"][:5], ARCH_UNIT_STAGE.get(p["stem"][:2], 1))
    return STAGE_BY_DIR[p["field"]["dir"]]


def nav_of(p):
    if p["kind"] == "field":
        return NAV_OF_STAGE[STAGE_BY_DIR[p["field"]["dir"]]]
    return NAV_OF_STAGE[stage_of(p)]


def layer_nav(pages, groups):
    """분야(첫 화면 그림)마다 왼쪽 목록 묶음과 상단 메뉴가 여는 곳. 묶음 = 정해진 종류 → 층 → 아키텍처 단원 → 분야 순서."""
    notes = [p for p in pages if p["kind"] != "field"]
    by_stem = {p["stem"]: p for p in notes}
    unit_of = {t["stem"]: (g["label"], t["name"]) for g in groups for t in g["topics"]}
    order = {t["stem"]: i for i, t in enumerate(t for g in groups for t in g["topics"])}
    for p in notes:
        order.setdefault(p["stem"], len(order))

    def text(p):
        if p["kind"] == "arch":
            return unit_of.get(p["stem"], (None, p["title"]))[1]
        return (f'{p["note"]["num"]}. ' if p["note"]["num"] else "") + short_title(p["title"])
    nav = []
    for li, (sts, fdir) in enumerate(NAV_LAYERS):
        mine = sorted((p for p in notes if nav_of(p) == li), key=lambda p: order[p["stem"]])
        grps = []
        kinds = STAGES[sts[0]][2]
        if len(sts) == 1 and kinds and isinstance(kinds[0], tuple):
            for label, ss in kinds:
                grps.append((label, [by_stem[x if isinstance(x, str) else x[0]] for x in ss
                                     if (x if isinstance(x, str) else x[0]) in by_stem]))
        elif len(sts) > 1:
            grps = [(STAGES[st][0], [p for p in mine if stage_of(p) == st]) for st in sts]
        elif all(p["kind"] == "arch" for p in mine):
            for p in mine:
                label = unit_of.get(p["stem"], ("기타",))[0]
                if not grps or grps[-1][0] != label:
                    grps.append((label, []))
                grps[-1][1].append(p)
        else:
            grps = [(None, mine)]
        placed = {p["out"] for _, ps in grps for p in ps}
        rest = [p for p in mine if p["out"] not in placed]
        if rest:
            grps.append(("기타", rest))
        head = [("분야 개요", f"{fdir}/index.html")] if fdir else []
        nav.append({"name": STAGES[sts[0]][0] if len(sts) == 1 else STAGES[min(sts)][0],
                    "href": f"{fdir}/index.html" if fdir else grps[0][1][0]["out"],
                    "head": head, "groups": [(g, [(text(p), p["out"]) for p in ps]) for g, ps in grps if ps]})
    return nav


def side_for(page, nav):
    """이 페이지가 속한 분야의 왼쪽 목록 — 주소는 이 페이지 기준 상대 경로."""
    L = nav[nav_of(page)]
    def item(t, out):
        return {"text": t, "href": rel_href(page, out), "now": out == page["out"]}
    groups = [{"label": None, "links": [item(t, o) for t, o in L["head"]]}] if L["head"] else []
    groups += [{"label": g or L["name"], "links": [item(t, o) for t, o in its]} for g, its in L["groups"]]
    return groups


def linked_pairs(links, by_out):
    """방향을 무시한 노트 쌍 — 한쪽만 링크해도 이어진 것으로 본다."""
    pairs = set()
    for a, tos in links.items():
        for b in tos:
            if b in by_out:
                pairs.add(tuple(sorted((a, b))))
    return pairs


def stage_flow(pages):
    """첫 화면 층: 층 이름·설명·종류(있으면)와 아래 층과 맞닿는 곳 한 줄. 이름은 대표 노트 첫 편으로 연결."""
    by_out = {p["out"]: p for p in pages if p["kind"] != "field"}
    by_stem = {p["stem"]: p for p in by_out.values()}
    def chips(stems):
        out = [(s, t) if isinstance(s, str) else s for s in ((x, None) if isinstance(x, str) else x for x in stems)]
        out = [(by_stem[s], t) for s, t in out if s in by_stem]
        texts = [short_title(p["title"]) for p, _ in out]
        # 같은 묶음에서 짧은 제목이 겹치면(DSA — …) 부제로 구분한다
        return [{"href": quote(p["out"], safe="/.-_"),
                 "text": t or (p["title"].split(" — ", 1)[1] if texts.count(x) > 1 and " — " in p["title"] else x)}
                for (p, t), x in zip(out, texts)]
    layers = []
    for i, (title, desc, stems, meet, below) in enumerate(STAGES):
        groups = stems if stems and isinstance(stems[0], tuple) and isinstance(stems[0][1], list) else [(None, stems)]
        first = next((c for _, ss in groups for c in chips(ss)), None)
        # 아직 노트가 없는 층은 분야 개요로 연결한다
        fdir = next((fd for sts, fd in NAV_LAYERS if i in sts and fd), None)
        layers.append({"title": title, "desc": desc, "meet": meet,
                       "href": first["href"] if first else (f"{fdir}/index.html" if fdir else None),
                       "kinds": [g for g, _ in groups if g]})
    for i, st in enumerate(STAGES):
        kids = [j for j, sj in enumerate(STAGES) if sj[4] == i]
        # 컴퓨터 구조 위 갈래 순서: 소프트웨어(컴파일러·OS) → 하드웨어(가속기)
        kids.sort(key=lambda j: KID_ORDER.index(j) if j in KID_ORDER else len(KID_ORDER) + j)
        layers[i]["kids"] = [layers[j] for j in kids]
    return {"theory": layers[THEORY], "verify": layers[VERIFY], "root": layers[0]}


def field_connections(page, pages, links):
    """분야 개요 끝에 붙일 '이어지는 곳' md — 이 분야 노트와 다른 분야 노트 사이의 실제 링크만."""
    field = page["field"]["dir"]
    by_out = {p["out"]: p for p in pages if p["kind"] != "field"}
    label = {f: p["field"]["label"] for p in pages if p["kind"] == "field" for f in [p["field"]["dir"]]}
    label[ARCH_DIR] = ARCH_LABEL
    groups = {}
    for a, b in linked_pairs(links, by_out):
        fa, fb = page_field(by_out[a]), page_field(by_out[b])
        if fa == fb or field not in (fa, fb):
            continue
        mine, other = (a, b) if fa == field else (b, a)
        groups.setdefault(page_field(by_out[other]), []).append((by_out[mine], by_out[other]))
    if not groups:
        return "\n\n## 이어지는 곳\n\n- 다른 분야 노트와 이어진 링크가 아직 없다.\n"
    lines = ["", "", "## 이어지는 곳", ""]
    for f in sorted(groups):
        lines.append(f"**{label.get(f, f)}**")
        lines.append("")
        for mine, other in sorted(groups[f], key=lambda t: (t[0]["stem"], t[1]["stem"])):
            lines.append(f"- [{mine['title']}]({rel_href(page, mine['out'])}) ↔ "
                         f"[{other['title']}]({rel_href(page, other['out'])})")
        lines.append("")
    return "\n".join(lines)


def main():
    idx = arch_index()
    pages, fields = collect_pages(idx)
    linker = Linker(pages, idx)
    # docs 자체는 남기고 안만 비운다 — 탐색기·셸이 폴더를 열어 두면 rmdir이 실패한다
    OUT.mkdir(exist_ok=True)
    for child in OUT.iterdir():
        shutil.rmtree(child) if child.is_dir() else child.unlink()
    shutil.copytree(ROOT / "static" / "vendor", OUT / "static" / "vendor")
    for name in ("site.css", "site.js"):  # 모든 페이지가 같이 쓰는 스타일·스크립트 — 여기만 고치면 전부 바뀐다
        shutil.copy2(ROOT / "static" / name, OUT / "static" / name)

    app = Flask(__name__)
    groups = arch_groups(idx)
    links = note_links(pages, linker)
    nav = layer_nav(pages, groups)
    bad, mentions, written = {}, {k: {} for k in TEXT_MENTIONS}, []
    with app.app_context():
        for p in pages:
            md = publicize_md(p, linker)
            if p["kind"] == "field":
                md += field_connections(p, pages, links)
            depth = p["out"].count("/")
            head = public_head(f"{p['title']} — {SITE_BRAND}", depth, nav, nav_of(p)) + TPL["sidebar"]
            side = side_for(p, nav)
            title = p["note"]["title"] if p["kind"] == "fnote" else (p["field"]["label"] if p["kind"] == "field" else p["title"])
            html_out = render_template_string(head + TPL["doc"], side=side, md=md, title=title,
                                              eyebrow=nav[nav_of(p)]["name"], arch=p["kind"] == "arch")
            written.append((p["out"], md, html_out))
            for name, pat in TEXT_MENTIONS.items():
                n = len(re.findall(pat, md))
                if n:
                    mentions[name][p["out"]] = n
            dest = OUT / p["out"]
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(html_out, encoding="utf-8")
        # 첫 화면도 노트와 같은 틀(왼쪽 목록·제목·본문) — 페이지를 오가도 칸 위치가 안 바뀐다
        home_side = [{"label": "분야", "links": [{"text": n["name"], "href": n["href"], "now": False} for n in nav]}]
        index_html = render_template_string(public_head(SITE_BRAND, 0, nav) + TPL["sidebar"] + TPL["index"],
                                            stages=stage_flow(pages), side=home_side)
        (OUT / "index.html").write_text(index_html, encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")

    written.append(("index.html", "", index_html))
    for out_rel, md, html_out in written:
        # md는 JSON으로 박혀 있어 HTML 검사와 따로 본다
        found = bad_targets(md, out_rel) + bad_targets(re.sub(r"renderMd(?:Into)?\([^\n]*", "", html_out), out_rel)
        if found:
            bad[out_rel] = sorted(set(found))

    counts = {k: sum(p["kind"] == k for p in pages) for k in ("arch", "field", "fnote")}
    print(json.dumps({"pages": counts, "bad_links": bad,
                      "text_mentions": {k: {"files": len(v), "count": sum(v.values())}
                                        for k, v in mentions.items()}},
                     ensure_ascii=False, indent=1))
    if bad:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
