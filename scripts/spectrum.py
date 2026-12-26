"""Apply the night palette and embed local Devicon vectors after layout."""
import json
import re
from pathlib import Path
from xml.etree import ElementTree

LOGOS = json.loads(Path(__file__).with_name("logos.json").read_text())
ALIASES = {"html":"html5","css":"css3","node.js":"nodejs","vs code":"vscode",
           "terminal":"bash","dockerfile":"docker"}
CYAN, LILAC, PINK, GOLD, MINT, BLUE, CORAL = (
    "#49e6ff","#b698ff","#ff71bc","#ffbf59","#46efb4","#60aaff","#ff6b66")
HUES = [CYAN,LILAC,PINK,GOLD,MINT,BLUE,CORAL]
BRAND = dict(java="#ff9352",python="#ffd34d",javascript="#f3d742",html5="#ff7548",
             css3="#45b6ff",typescript="#469dff",docker="#26c4ff",nodejs="#81d263",
             git="#ff754f",github=LILAC,vscode=BLUE,ollama=PINK,express=MINT)

def brand(name):
    return ALIASES.get(name.lower(),name.lower())

def logo(name,x,y,size):
    key = brand(name)
    if key not in LOGOS:
        return ""
    source = LOGOS[key]
    body = source[source.index(">")+1:source.rindex("</svg>")]
    prefix = f"mark-{key}-{x}-{y}-"
    body = body.replace('id="', 'id="'+prefix).replace('url(#','url(#'+prefix)
    pad = ""
    if key in ("github","express","ollama","java","bash"):
        pad = f'<rect x="{x-2}" y="{y-2}" width="{size+4}" height="{size+4}" rx="6" fill="#f6f8ff"/>'
    return pad+f'<g transform="translate({x} {y}) scale({size/128})">'+body+'</g>'

def accent(key):
    index = int(key.split('-')[-1]) if key.split('-')[-1].isdigit() else 0
    if key.startswith("project-"):
        return [MINT, LILAC, CYAN, GOLD][index-1]
    if key.startswith("tool-"):
        return BRAND.get(brand(key[5:].replace("-"," ")), PINK if "agentic" in key else CYAN)
    return {"section-stack":LILAC,"section-stats":MINT,"section-connect":GOLD,
            "section-open_source":PINK,"projects":LILAC,"footer":MINT,
            "activity":PINK,"languages":BLUE}.get(key,HUES[index%len(HUES)])

def replace_colors(s,colors):
    return re.sub(r'#[0-9a-fA-F]{6}\b',lambda m:colors.get(m[0],m[0]),s)

def paint(key,s):
    hue = accent(key)
    colors = {"#ff3047":hue,"#ff7984":hue,"#42101a":"#263455","#fff1ef":"#f4f6ff",
              "#bdaeb2":"#acbad3","#b50019":"#442da7","#480009":"#0d0a34",
              "#27090e":"#182138","#0e0306":"#080d1a","#100407":"#080d1a",
              "#110408":"#090e1d","#090204":"#070b15","#240410":"#0c1023",
              "#310710":"#201535","#320810":"#151f39","#030001":"#040610",
              "#0b0104":"#080c19","#9c1027":"#57429c","#a00b28":"#6255a6",
              "#840525":"#42488d","#b8102b":"#794abc","#1e1014":"#11192a",
              "#800b22":"#38306d","#bd0a28":"#7556ea","#fa1537":"#28b6ec","#ff6571":MINT}
    if key=="hero":
        colors.update(zip("#16050a #28060c #420610 #620617 #88051d #a90921 #c40928 #e60b2b #ff1937 #ff3347 #ff4d5a #ff6370 #ff8285 #ff9a96 #ffb1ac #ffd2be".split(),
                          "#100d25 #191337 #291552 #43206d #622983 #853ba0 #ab47ac #ce4e9a #e56394 #f6758b #ff8b81 #ffa27f #ffb88b #ffca9e #ffdfa9 #fff1cd".split()))
        colors.update({"#220509":"#161433","#20050a":"#100d24","#760819":LILAC})
        gradients=["#c3ffff #9ffcff #76f6ff #56eeff #39dfff #23caff #15adff #258fff #416aff",
                   "#ebcaff #dfb5ff #d4a4ff #c898ff #bc85ff #ae74fd #a463ff #9358ff #754df5",
                   "#ffe6a5 #ffd283 #ffb46c #ff9966 #ff816b #ff707b #ff608e #fb529f #ed44a2"]
        def letter(m):
            col=(int(m[1])-359)//190
            row=(int(m[2])-122)//19
            return m[0].replace(m[3],gradients[col].split()[row])
        s=re.sub(r'<rect x="(\d+)" y="(\d+)" width="17" height="17" fill="(#[a-f0-9]+)"',letter,s)
    if key=="night":
        colors.update({"#93001c":"#7834b0","#32010e":"#ff6781","#4e0818":"#482b82",
             "#23030d":"#211852","#090208":"#090e24","#650418":"#1d609a",
             "#ed1738":"#149bd4","#ff7984":GOLD,"#ff6563":"#ff9853","#ffb7a1":"#fff0a0",
             "#da0528":"#ef527f","#a30a22":"#fc739f","#590514":"#5d55bd",
             "#390911":"#112550","#040105":"#050712"})
        s=re.sub(r'(<rect [^>]*height="[34]" fill=")#ff3047(")',lambda m:m[1]+("#ff7258" if int(re.search(r'width="(\d+)"',m[0])[1])>60 else CYAN)+m[2],s)
    if key.startswith("project-") or key=="footer":
        colors.update({"#ff7984":GOLD if key in ("project-1","footer") else PINK,
          "#89061e":"#276189","#450416":"#123a4e","#12020b":"#071e26","#060209":"#040e15",
          "#0e0107":"#080822","#ac0928":"#fa627d","#5f051c":"#a44290","#37050e":"#1c2145",
          "#99051a":"#9977ff","#670716":"#3680a9","#a30c28":"#bd7418"})
    s=replace_colors(s,colors)
    if key=="stack" or key.startswith("tool-"):
        # Name is the adjacent visible label. Keep generic symbols for concepts.
        s=re.sub(r'<g transform="translate\((\d+) (\d+)\)">.*?</g>(<text [^>]*>([^<]+)</text>)',
                 lambda m:logo(m[4],int(m[1])-1,int(m[2])-1,30)+m[3] if brand(m[4]) in LOGOS else m[0],s,flags=re.S)
    if key=="languages" or re.fullmatch(r"lang-\d+",key):
        def bar(m):
            y,name=int(m[1]),m[2]
            tint=BRAND.get(brand(name),CYAN)
            fragment=m[0].replace(hue,tint)
            if brand(name) in LOGOS:
                fragment=logo(name,16,y-18,22)+fragment.replace('x="34"','x="47"',1)
            return fragment
        s=re.sub(r'<text x="34" y="(\d+)" font-size="17"[^>]*>([^<]+)</text>.*?(?=<text x="34"|</g>|<rect width="100%")',bar,s,flags=re.S)
    if key.startswith("project-"):
        match=re.search(r'<text x="44" y="206"[^>]*>([^<]+)',s)
        if match and brand(match[1]) in LOGOS:
            s=re.sub(r'<rect x="22" y="194"[^>]+/>',logo(match[1],19,189,20),s)
            s=s.replace('x="44" y="206"', 'x="49" y="206"')
    return s

def apply(folder):
    for file in folder.glob("*.svg"):
        data=file.read_text()
        if "data-spectrum=" in data:
            continue
        data=paint(file.stem,data).replace("<svg ",'<svg data-spectrum="1" ',1)
        ElementTree.fromstring(data)
        file.write_text(data)
