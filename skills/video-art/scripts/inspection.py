"""Build or verify the offline, per-object Director inspection page."""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import quote
from story import need, rows, complete


def build(root):
    root = Path(root).resolve()
    path = root / 'MotionPlan.json'
    plan = json.loads((path if path.exists() else root / 'Shots.json').read_text())
    shots = plan.get('timeline', plan)['shots']
    from techniques import FILE
    effects = json.loads((root/FILE).read_text()) if (root/FILE).is_file() else {}
    actors = {a['id']: a for a in plan.get('actors', [])}
    from movement_plan import FILE as checks_file
    checks=json.loads((root/checks_file).read_text()) if (root/checks_file).is_file() else {}
    from work_plan import FILE as allocation
    queue={}
    if "allocation" in plan and (root/allocation).is_file():
        queue={j["shot"]:j for j in json.loads((root/allocation).read_text())["queue"]}
    titles, grid, images = [], [], {}
    start=0
    for s in shots:
        image = (root / s['image']).resolve()
        need(image.is_file() and image.is_relative_to(root), 'Missing local plate')
        key = str(s['id'])
        need(key and key not in images, 'Duplicate shot')
        images[key] = dict(id=key, image=quote(image.relative_to(root).as_posix()))
        need(len(s['grid']) == len(set(s['grid'])) == 9, 'Need nine observations')
        grid.append(s['grid'])
        title = str(s.get('title', image.stem))
        media = [k for k in plan.get('styles', {}) if k.startswith('pencil-')]
        selected = s.get('pencil') or (media[0] if len(media) == 1 else None)
        if selected in media:
            from pencil_queue import LABELS, method
            title += ' · Pencil ' + selected[7:] + ' · ' + LABELS[method(plan)]
            if s.get('pencil_assets'):
                from pencil_queue import jobs
                accepted = {j['id']: j for j in jobs(root) if j['status']=='ready'}
                names = s['pencil_assets']
                need(set(names) <= accepted.keys(), 'Review the drawings before building the board')
                images[key]['art'] = [
                    [name, quote(accepted[name]['file']), accepted[name]['source']] for name in names
                ]
        if key in queue and "composite" in queue[key]:
            from composite_plan import LABELS
            title += " · " + " → ".join(LABELS[x] for x in queue[key]["composite"]["steps"])
        titles.append([title, f"{s.get('start',start)}–{s['end']} s"])
        start=s['end']
    text = (root / 'Prompt.md').read_text()
    body = re.split(r'(?m)^## 8\b[^\n]*\n', text)[1]
    prompts = {}
    for line in re.split(r'(?m)^## 9\b',body)[0].splitlines():
        if not line.startswith('| '):
            continue
        k,*fields = [v.strip() for v in line.strip('|').split('|')]
        if k=='ID' or k.startswith('-'):
            continue
        need(k not in prompts and len(fields)==4 and all(map(complete,fields)), 'Check '+k)
        prompts[k] = fields
    data=[]
    for k,shot,kind,box,label in rows(root / 'Inventory.md'):
        x,y,r,b = map(float,box.split(','))
        need(0<=x<r<=1 and 0<=y<b<=1 and complete(label), 'Invalid '+k)
        need(shot in images and k in prompts, 'Missing or repeated '+k)
        anchor,action,time,test=prompts.pop(k)
        actor=actors.get(k,{})
        note=actor.get('source_review','')
        ordered = next(s.get('z_order', []) for s in shots if s['id']==shot)
        if k in ordered:
            note=f"Lớp {ordered.index(k)+1}/{len(ordered)} · {note}"

        if 'flow' in actor:
            spec=actor['flow']
            status='đã gắn' if actor.get('flow_index_sha256') else 'chờ duyệt'
            note=f"Flow · {spec['batch']} · ô {spec['cell']} · {status} · {note}"
        if actor.get('driver')=='plate' and actor.get('motion_file'):
            note='Hình từ clip · '+actor['motion_file']+' · '+note
        elif actor.get('driver')=='pencil':
            note='Pencil · Khớp 2D · '+note
        elif actor.get('driver')=='hybrid':
            note='Khớp + ràng buộc · '+actor['constraints']+' · '+note
        elif actor and not actor.get('sources') and 'flow' not in actor:
            note='Chờ nguồn · '+note
        fx=[name for name,value in effects.get(shot,{}).items()
            if name!='probe' and isinstance(value,list) and k in value]
        if fx:
            note=(' · '.join(fx)+(' · '+note if note else ''))
        if shot in queue:
            item=queue[shot]
            note+=f" · {item['option']} · {item['cast'].get(k,'')} · Nhóm {item['worker']+1}"
            for tag, sources in item.get('physics',{}).items():
                if k in sources:
                    from videoart.effects import LOCAL,PHYSIKA
                    source=sources[k]
                    label=LOCAL[tag] if source=='local' else 'Physika '+PHYSIKA[tag]
                    note+=f" · {tag} → {label}"
                    why=item.get('physics_review',{}).get(tag,{}).get(k)
                    if why:
                        note+=' · '+why
            if 'quality' in item:
                q=item['quality']
                note+=f" · Cảnh {shot} · Chân thực {q['realism']}/5 · Mượt {q['smoothness']}/5 · {item['pilot']}"
        for name, skip in effects.get(shot,{}).get("omitted",{}).items():
            if k in skip:
                note+=f" · Bỏ {name} · {skip[k]}"
        for tag, reason in plan.get('exclude_traits',{}).get(k,{}).items():
            note+=f" · Loại {tag} · {reason}"
        for c in checks.get("checks",[]):
            if c["id"]==k:
                note+=f" · {c['role']} / {c['test']} {c['window']} s · {c['limits']}"
        for name,reason in checks.get("manual",{}).items():
            if name.startswith(k+"/"):
                note+=f" · {name} · {reason}"
        route=actor.get('route',[])
        need(all(len(pt)==2 and all(0<=v<=1 for v in pt) for pt in route),'Invalid route')
        data.append([k,shot,kind,[x,y,r,b],label if label in anchor else label+' · '+anchor,
                     action,time,test,note,route])
    need(not prompts and images and set(images)=={a[1] for a in data},'Shot or ID mismatch')
    template=(Path(__file__).resolve().parents[1]/'assets/inspection.html').read_text()
    if checks:
        links="　".join(f'<a href="{k}.proof.html">{v}</a>' for k,v in
            (("motion","Chuyển động"),("art","Màu và ánh sáng"),("final","Bản cuối")))
        template=template.replace('<nav id="shots">','<p>Sau khi dựng　'+links+'</p><nav id="shots">')
    payload=json.dumps([data,titles,grid,list(images.values())],ensure_ascii=False)
    return template.replace('DATASET',payload.replace('<',r'\u003c'))


def check_page(root):
    out=root/'Doi-chieu.html'
    need(out.is_file() and out.read_text()==build(root),'Rebuild Doi-chieu.html with inspection.py')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project',type=Path)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    out=args.project/'Doi-chieu.html'
    if args.check:
        check_page(args.project)
    else:
        out.write_text(build(args.project))
