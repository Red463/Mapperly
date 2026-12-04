"""Run the existing Mapperly checks relevant to map layout, rendering and input."""
from pathlib import Path
import subprocess,sys,os
home=Path(__file__).resolve().parents[2]
core=home
repo=home
env=dict(os.environ,PYTHONPATH=str(repo/'.test-deps'),PYTHONDONTWRITEBYTECODE='1')
failed=[]
for test in ('run','modern_map','modern_theme','themes','map_interactions','map_position','map_toggle','world_route_stroke','zone_exit_pins','map_capture_input','map_drag_start','combat_pin_input','combat_map_open'):
 result=subprocess.run([sys.executable,'-B',str(core/'tests'/(test+'.py'))],cwd=core,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 output=result.stdout.decode(errors='replace').strip().splitlines()
 print(test,('PASS: '+output[-1] if not result.returncode else '\n'.join(output[-12:])),flush=True)
 if result.returncode:failed.append(test)
if failed:raise SystemExit('Failed: '+', '.join(failed))
