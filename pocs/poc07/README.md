# POC-07 Rescue hotspots
DBSCAN using Haversine distance, configurable 500 m radius and minimum three reports. Demo coordinates are fictional reports, not actual sightings. Use consented, deduplicated, recent reports; this CLI does not filter timestamps or deduplicate different IDs referring to the same animal. Keep precise locations private and restrict public map precision. No automatic rescue dispatch. Cluster size is report count, not animal count or severity.
```cmd
.venv\Scripts\python -m pip install -r pocs\poc07\requirements.txt
.venv\Scripts\python -m pocs.poc07.cluster pocs\poc07\demo.json
.venv\Scripts\python -m pytest tests/test_hotspots.py -q
```
Output: outputs/poc07/hotspots.json. No PyTorch needed. Map UI and live report integration pending.
