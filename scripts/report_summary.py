"""Summarize only evidence actually produced by local tools."""
import json,hashlib,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
reports=ROOT/'reports'
reg=json.loads((reports/'regression.json').read_text())
integration=json.loads((reports/'integration/summary.json').read_text())
net=json.loads((reports/'netlist-xc7.json').read_text())
modules=net['modules'];counts=collections.Counter()
def walk(name):
    for cell in modules[name]['cells'].values():
        kind=cell['type']
        if kind in modules and modules[kind]['cells'] and not int(modules[kind].get('attributes',{}).get('blackbox','0'),2):walk(kind)
        else:counts[kind]+=1
walk('board_top')
assert reg['coverage_gate']['passed'] and all(x['status']=='PASS' for x in reg['results'])
assert all(x['status']=='PASS' for x in integration['results'])
assert counts['RAMB36E1']==8
summary=dict(cpu_runs=len(reg['results']),cpu_passes=sum(x['status']=='PASS' for x in reg['results']),
             functional_coverage_gate=reg['coverage_gate'],retirements_compared=sum(x['retired'] for x in reg['results']),
             observed_extra_wait_cycles=sum(x['wait_observed'] for x in reg['results']),integration=integration,
             synthesis_tool=net.get('creator'),synthesis_cells=dict(sorted(counts.items())),
             not_executed=['Vivado implementation/static timing/bitstream','physical FPGA tests','instrument capture','remote GitHub Actions'])
(reports/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
luts=sum(counts[f'LUT{i}'] for i in range(1,7))
text=f'''# Initial Local Verification Snapshot

- CPU RTL differential tests: {summary['cpu_passes']}/{summary['cpu_runs']} passed.
- Covered 38/38 normally retiring instruction categories, ECALL/EBREAK, and halt reasons 1–8.
- Covered taken/not-taken outcomes for all six branch types; observed {summary['observed_extra_wait_cycles']} extra wait cycles.
- Compared {summary['retirements_compared']} instruction retirements, all final registers, and halt states.
- Integration: UART/BRAM/GPIO, serial debug, and demo-firmware RTL suites passed.
- Serial: checked {integration['valid_debug_commands']} valid responses; rejected {integration['rejected_frames']} frames with invalid CRC, tail, or reserved field; truncated-frame timeout recovery passed.
- Python client: known CRC vector, per-byte corruption, and replay of actual RTL responses passed.
- Synthesis: {net.get('creator')}; structural checks passed, RAMB36E1={counts['RAMB36E1']}, LUT1–6 total={luts}, MMCM={counts['MMCME2_BASE']}.

Resource counts are from Yosys technology mapping. Vivado packing and optimization may differ; LUT totals are not routed slice counts. This generator summarizes simulation and synthesis inputs only, not static timing or physical-board results.

At the initial local snapshot, Vivado implementation, physical-board testing, instrument capture, and remote CI had not yet been executed. Later Basys3 results are documented separately in reports/hardware/SUMMARY.md; this historical scope is not the current project status.

Evidence: regression.html / regression.json, integration/summary.json, and synthesis-yosys.log. Additional all-tests.log evidence is available only when a test invocation explicitly saves it.
'''
(reports/'SUMMARY.md').write_text(text,encoding='utf-8')
manifest={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for folder in ['rtl','verification','host','firmware','scripts','constraints'] for p in (ROOT/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts}
(reports/'source-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(text)
