# usage: python3 w25_addp.py <file> <slug> <section> <json-list-of-paragraphs>
import sys, json, re
path, slug, sec, plist = sys.argv[1], sys.argv[2], sys.argv[3], json.loads(sys.argv[4])
s = open(path, encoding='utf-8').read()
m = re.search(r'"%s": \{' % re.escape(slug), s)
assert m, 'slug not found'
m2 = re.search(r'"%s": \[' % re.escape(sec), s[m.end():])
assert m2, 'section not found'
pos = m.end() + m2.end()
ins = ''.join(" %s,\n" % json.dumps(p, ensure_ascii=False).replace('"', "'") for p in plist)
s = s[:pos] + "\n" + ins.rstrip("\n") + s[pos:]
open(path, 'w', encoding='utf-8').write(s)
print('added', len(plist), 'to', slug, sec)
