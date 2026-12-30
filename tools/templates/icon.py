import re
def icon(name,color,size=36,stroke=2.2):
    s=open(f'node_modules/lucide-static/icons/{name}.svg').read()
    s=re.sub(r'<!--.*?-->','',s,flags=re.S)
    s=s.replace('stroke="currentColor"',f'stroke="{color}"').replace('width="24"',f'width="{size}"').replace('height="24"',f'height="{size}"').replace('stroke-width="2"',f'stroke-width="{stroke}"')
    return s
