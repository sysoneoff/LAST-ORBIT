import argparse,json,re,pathlib
p=argparse.ArgumentParser();p.add_argument('--commit',required=True);p.add_argument('--output',type=pathlib.Path,default=pathlib.Path('game/build.json'));args=p.parse_args()
if not re.fullmatch('[0-9a-f]{40}',args.commit):p.error('commit must be a full Git SHA')
args.output.write_text(json.dumps({'version':'0.1.0-p02','commit':args.commit,'engine':'4.8-stable','stage':'technical-foundation'},indent=2)+'\n')
