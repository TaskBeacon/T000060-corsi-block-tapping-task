from pathlib import Path
from types import SimpleNamespace
import runpy
import yaml

root=Path(__file__).resolve().parents[1]
u=runpy.run_path(str(root/"src/utils.py"))
Controller=runpy.run_path(str(root/"src/controller.py"))["CorsiSpanController"]


def test_counterbalance_and_unique_targets():
    cfg=SimpleNamespace(**yaml.safe_load((root/"config/config.yaml").read_text(encoding="utf8"))["task"])
    assert u["resolve_direction_order"](999,cfg.directions,fixed=False)==["forward","backward"]
    assert u["resolve_direction_order"](998,cfg.directions,fixed=False)==["backward","forward"]
    pool=u["build_sequence_pool"](cfg)
    assert pool["forward"]["practice"][0]==["block_8","block_7","block_5"]
    for direction in cfg.directions:
        for length,pairs in pool[direction]["scored"].items():
            for seq in pairs:
                assert len(set(seq))==length
                assert u["expected_response"](seq,"backward")==seq[::-1]


def test_stop_after_failed_level():
    c=Controller(direction="forward",start_length=2,max_length=9,attempts_per_length=2,correct_to_advance=1)
    for hit in (True,False,False,False):
        c.record(hit)
    assert c.span==2 and c.finished
    assert c.termination_reason=="failed_level"
