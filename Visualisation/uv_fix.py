import os, json, argparse, copy

def load_json(path):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_json(data, path):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def elements_by_uuid(model):
    els = model.get('elements', [])
    return {el.get('uuid'): el for el in els if el.get('uuid')}

def find_outliner_group_nodes(model, group_name):
    """Return list of outliner nodes (dicts) whose name equals group_name (exact match)."""
    out = []
    for root in model.get('outliner', []) or []:
        stack = [root]
        while stack:
            node = stack.pop()
            if not isinstance(node, dict):
                continue
            name = node.get('name','')
            if name == group_name:
                out.append(node)
            for child in node.get('children',[]) or []:
                if isinstance(child, dict):
                    stack.append(child)
    return out

def collect_group_elements(model, group_name):
    """
    Return list of element dicts that belong to a group.
    Strategy:
      1) check elements with 'group' or 'groups' property
      2) parse outliner nodes with matching name and collect UUID-string children
      3) parse outliner children that have 'element' numeric index and map to element by index
    """
    els = model.get('elements', [])
    # 1) direct property on elements
    direct = []
    for el in els:
        if el.get('group') == group_name:
            direct.append(el)
        elif isinstance(el.get('groups'), list) and group_name in el.get('groups'):
            direct.append(el)
    if direct:
        return direct

    by_uuid = elements_by_uuid(model)
    # 2) via outliner
    nodes = find_outliner_group_nodes(model, group_name)
    collected = []
    for node in nodes:
        for child in node.get('children',[]) or []:
            # child might be a uuid string
            if isinstance(child, str):
                el = by_uuid.get(child)
                if el:
                    collected.append(el)
            elif isinstance(child, dict):
                # child may refer element by numeric index: {'element': 5, ...}
                if 'element' in child:
                    elem_ref = child['element']
                    if isinstance(elem_ref, int):
                        if 0 <= elem_ref < len(els):
                            collected.append(els[elem_ref])
                    elif isinstance(elem_ref, str):
                        el = by_uuid.get(elem_ref)
                        if el:
                            collected.append(el)
                # occasionally a nested dict may contain only a uuid under 'uuid' key
                elif 'uuid' in child and isinstance(child['uuid'], str):
                    el = by_uuid.get(child['uuid'])
                    if el:
                        collected.append(el)
    if collected:
        return collected

    # 3) fallback: return empty list
    return []

def pair_by_name(ref_list, tgt_list):
    ref_by_name = {el.get('name'): el for el in ref_list if el.get('name') is not None}
    tgt_by_name = {el.get('name'): el for el in tgt_list if el.get('name') is not None}
    pairs = []
    for name, r in ref_by_name.items():
        t = tgt_by_name.get(name)
        if t:
            pairs.append((r, t))
    return pairs

def pair_by_uuid(ref_list, tgt_list):
    ref_by_uuid = {el.get('uuid'): el for el in ref_list if el.get('uuid')}
    tgt_by_uuid = {el.get('uuid'): el for el in tgt_list if el.get('uuid')}
    pairs = []
    for u, r in ref_by_uuid.items():
        t = tgt_by_uuid.get(u)
        if t:
            pairs.append((r, t))
    return pairs

def pair_by_box(ref_list, tgt_list):
    pairs = []
    used = set()
    for r in ref_list:
        rf_from = tuple(r.get('from') or [])
        rf_to = tuple(r.get('to') or [])
        found = None
        for i, t in enumerate(tgt_list):
            if i in used: continue
            tf_from = tuple(t.get('from') or [])
            tf_to = tuple(t.get('to') or [])
            if rf_from == tf_from and rf_to == tf_to:
                found = i
                break
        if found is not None:
            pairs.append((r, tgt_list[found]))
            used.add(found)
    return pairs

def pair_by_order(ref_list, tgt_list):
    n = min(len(ref_list), len(tgt_list))
    return [(ref_list[i], tgt_list[i]) for i in range(n)]

def copy_uv(ref_el, tgt_el):
    rf_faces = ref_el.get('faces', {})
    tf_faces = tgt_el.setdefault('faces', {})
    changed = False
    for face_name, rf_face in rf_faces.items():
        if 'uv' in rf_face:
            if face_name in tf_faces:
                tf_faces[face_name]['uv'] = rf_face['uv']
            else:
                tf_faces[face_name] = {'uv': rf_face['uv']}
            changed = True
    return changed

def build_ref_maps(ref_path, groups):
    ref = load_json(ref_path)
    out = {}
    for g in groups:
        out[g] = collect_group_elements(ref, g)
    return out

def process_file(path, ref_maps, groups):
    model = load_json(path)
    modified = False
    for g in groups:
        ref_list = ref_maps.get(g, [])
        if not ref_list:
            continue
        tgt_list = collect_group_elements(model, g)
        if not tgt_list:
            # no group in this target file
            continue

        pairs = pair_by_name(ref_list, tgt_list)
        if not pairs:
            pairs = pair_by_uuid(ref_list, tgt_list)
        if not pairs:
            pairs = pair_by_box(ref_list, tgt_list)
        if not pairs:
            pairs = pair_by_order(ref_list, tgt_list)

        for r, t in pairs:
            if copy_uv(r, t):
                modified = True

    if modified:
        save_json(model, path)
    return modified

def main(root_dir, ref_path, groups, do_backup):
    ref_maps = build_ref_maps(ref_path, groups)
    print("Reference groups sizes:")
    for g in groups:
        print(f" - {g}: {len(ref_maps.get(g,[]))} element(s)")
    for dirpath, _, files in os.walk(root_dir):
        for fn in files:
            if not fn.lower().endswith('.bbmodel'): continue
            path = os.path.join(dirpath, fn)
            if os.path.abspath(path) == os.path.abspath(ref_path):
                continue
            try:
                if do_backup:
                    with open(path, 'r', encoding='utf-8') as f:
                        old = f.read()
                    with open(path + '.bak', 'w', encoding='utf-8') as f:
                        f.write(old)
                changed = process_file(path, ref_maps, groups)
                if changed:
                    print(f"Updated: {path}")
                else:
                    print(f"No changes: {path}")
            except Exception as e:
                print(f"Error processing {path}: {e}")

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', required=True, help='Root folder with .bbmodel files')
    parser.add_argument('--ref', required=True, help='Reference .bbmodel file')
    parser.add_argument('--groups', default='r_glove,l_glove', help='Comma-separated group names')
    parser.add_argument('--backup', default='no', choices=['yes','no'], help='Create .bak backups?')
    args = parser.parse_args()
    groups = [g.strip() for g in args.groups.split(',') if g.strip()]
    main(args.root, args.ref, groups, do_backup=(args.backup=='yes'))