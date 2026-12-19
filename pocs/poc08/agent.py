"""Run a local Strands agent. Approval is deliberately not an agent tool."""
import argparse
import json
from pathlib import Path
from datetime import datetime,timezone
from pocs.poc08.rescue import shelters,proposal,approve
from pocs.poc06.weather import fetch

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model",default="qwen2.5:3b")
    p.add_argument("--prompt",default="For fictional report DEMO-1 at 17.385,78.4867, check weather, find demo shelters and propose a rescue.")
    a=p.parse_args()
    from strands import Agent,tool
    from strands.models.ollama import OllamaModel
    plans=[]
    log=[]
    def record(name,result):
        log.append({"time":datetime.now(timezone.utc).isoformat(),"tool":name,"result":result})
        return result
    @tool
    def get_weather(lat:float,lon:float)->dict:
        """Retrieve current weather for coordinates, with nonclinical screening."""
        try:
            data=fetch(lat,lon)
            return record("get_weather",{"current":data["weather"]["current"],"screening":data["screening"]})
        except (OSError,ValueError) as e:
            return record("get_weather",{"error":str(e)})
    @tool
    def find_shelters(lat:float,lon:float)->list:
        """Find fictional demo shelters sorted by straight-line distance."""
        return record("find_shelters",shelters(lat,lon))
    @tool
    def propose_rescue(report_id:str,shelter_id:str)->dict:
        """Create a fictional rescue proposal awaiting human approval."""
        plan=proposal(report_id,shelter_id)
        plans.append(plan)
        return record("propose_rescue",plan)
    agent=Agent(model=OllamaModel(host="http://localhost:11434",model_id=a.model),tools=[get_weather,find_shelters,propose_rescue],system_prompt="You coordinate fictional animal rescue demonstrations. Use tools for facts. Never invent weather, claim a shelter is real, diagnose animals, or claim dispatch. Only propose a demo plan for human review.")
    out=Path("outputs/poc08");out.mkdir(parents=True,exist_ok=True)
    try:
        result=agent(a.prompt)
        print(result)
        if plans:
            plan=plans[-1]
            print(json.dumps(plan,indent=2))
            confirmation=input("For demo approval only, type APPROVE followed by the exact plan hash (or press Enter to reject): ")
            try: print(json.dumps(record("human_approval",approve(plan,confirmation)),indent=2))
            except ValueError: print("Not approved. Nothing dispatched.")
    finally:
        (out/"tool_log.json").write_text(json.dumps(log,indent=2))
if __name__=="__main__":
    main()
