import json
from backend.analytics import evaluation
def test_missing(tmp_path):
    assert evaluation(tmp_path/"missing.json")=={"status":"not_evaluated","metrics":None}
def test_valid_artifact(tmp_path):
    p=tmp_path/"metrics.json"
    p.write_text(json.dumps({"classes":["cat","dog"],"test_count":4,"confusion_matrix":[[2,0],[1,1]],"metrics":{"accuracy":.75}}))
    assert evaluation(p)["status"]=="artifact_available"
def test_inconsistent_artifact(tmp_path):
    p=tmp_path/"metrics.json"
    p.write_text(json.dumps({"classes":["cat","dog"],"test_count":4,"confusion_matrix":[[2,0],[1,1]],"metrics":{"accuracy":1}}))
    assert evaluation(p)["status"]=="invalid_artifact"
