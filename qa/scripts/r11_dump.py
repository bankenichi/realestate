"""R11 audit: dump structured geometry from the 4 hero sheets into JSON."""
import json, re, sys
import xml.etree.ElementTree as ET

NS = '{http://www.w3.org/2000/svg}'
FILES = {
    'A_bp': r'C:\Users\kenic\Documents\realestate\blueprints\opt_A\hero_a_blueprint.svg',
    'A_el': r'C:\Users\kenic\Documents\realestate\blueprints\opt_A\hero_a_elevations.svg',
    'B_bp': r'C:\Users\kenic\Documents\realestate\blueprints\opt_B\hero_b_blueprint.svg',
    'B_el': r'C:\Users\kenic\Documents\realestate\blueprints\opt_B\hero_b_elevations.svg',
}

def attrs(el):
    return dict(el.attrib)

def main():
    out = {}
    for key, path in FILES.items():
        tree = ET.parse(path)
        root = tree.getroot()
        sheet = {'viewBox': root.attrib.get('viewBox'), 'width': root.attrib.get('width'),
                 'height': root.attrib.get('height'), 'elements': []}
        for i, el in enumerate(root.iter()):
            tag = el.tag.replace(NS, '')
            if tag in ('text', 'line', 'polyline', 'rect', 'circle', 'path', 'g', 'svg', 'defs', 'style', 'use'):
                rec = {'ord': i, 'tag': tag, **attrs(el)}
                if tag == 'text':
                    rec['text'] = ''.join(el.itertext()).strip()
                sheet['elements'].append(rec)
        out[key] = sheet
    with open(r'C:\Users\kenic\AppData\Local\Temp\opencode\r11_dump.json', 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False)
    for key, sheet in out.items():
        tags = {}
        for el in sheet['elements']:
            tags[el['tag']] = tags.get(el['tag'], 0) + 1
        print(key, sheet['viewBox'], sheet['width'], 'x', sheet['height'], tags)

if __name__ == '__main__':
    main()
