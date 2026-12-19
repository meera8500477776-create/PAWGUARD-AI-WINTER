import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect
from backend import main
from backend.realtime_app import app
def test_invalid_session(tmp_path,monkeypatch):
    monkeypatch.setattr(main,"DB",tmp_path/"realtime.db")
    with TestClient(app) as c:
        with c.websocket_connect("/ws/rescue/demo") as ws:
            ws.send_text("invalid-token")
            with pytest.raises(WebSocketDisconnect) as e:
                ws.receive_json()
            assert e.value.code==1008
