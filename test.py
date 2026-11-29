#!/usr/bin/env python3
# test.py - the definitions are well formed and say what the languages
# have. INFERNODE=/path/to/infernode also checks Limbo's keywords against
# the native compiler's lexer (limbo/lex.c) and the Function List against
# every function of the tree.
import os, re, sys, xml.dom.minidom
import gen

here = os.path.dirname(os.path.abspath(__file__))
fails = 0
def ok(c, what):
	global fails
	print(('PASS: ' if c else 'FAIL: ') + what)
	fails += not c

for f, langs in gen.FILES.items():
	p = os.path.join(here, 'udl', f)
	ok(open(p, encoding='utf-8', newline='').read() == gen.doc(langs).replace('\n', '\r\n'), f + ' is what gen.py makes (run python3 gen.py)')
	d = xml.dom.minidom.parse(p)
	for ul in d.getElementsByTagName('UserLang'):
		names = [k.getAttribute('name') for k in ul.getElementsByTagName('Keywords')]
		want = ['Comments', 'Numbers, prefix1', 'Numbers, prefix2', 'Numbers, extras1', 'Numbers, extras2',
			'Numbers, suffix1', 'Numbers, suffix2', 'Numbers, range', 'Operators1', 'Operators2'] + \
			['Folders in %s, %s' % (a, b) for a in ('code1', 'code2', 'comment') for b in ('open', 'middle', 'close')] + \
			['Keywords%d' % i for i in range(1, 9)] + ['Delimiters']
		ok(names == want, '%s: every keyword list of UDL 2.1, in order' % ul.getAttribute('name'))
		styles = [s.getAttribute('name') for s in ul.getElementsByTagName('WordsStyle')]
		want = ['DEFAULT', 'COMMENTS', 'LINE COMMENTS', 'NUMBERS', 'OPERATORS', 'FOLDER IN CODE1', 'FOLDER IN CODE2',
			'FOLDER IN COMMENT'] + ['KEYWORDS%d' % i for i in range(1, 9)] + ['DELIMITERS%d' % i for i in range(1, 9)]
		ok(sorted(styles) == sorted(want), '%s: every style of UDL 2.1' % ul.getAttribute('name'))
		delim = [k for k in ul.getElementsByTagName('Keywords') if k.getAttribute('name') == 'Delimiters'][0]
		nums = re.findall(r'(?:^| )(\d\d)', delim.firstChild.data if delim.firstChild else '')
		ok(nums == ['%02d' % i for i in range(24)], '%s: 24 delimiter fields' % ul.getAttribute('name'))

d = xml.dom.minidom.parse(os.path.join(here, 'udl', 'Limbo_byInferNode.xml'))
words = set()
for k in d.getElementsByTagName('Keywords'):
	if k.getAttribute('name').startswith('Keywords') and k.firstChild:
		words |= set(k.firstChild.data.split())

fl = xml.dom.minidom.parse(os.path.join(here, 'functionList', 'limbo.xml'))
main = fl.getElementsByTagName('function')[0].getAttribute('mainExpr')
name = fl.getElementsByTagName('nameExpr')[0].getAttribute('expr')
comment = fl.getElementsByTagName('parser')[0].getAttribute('commentExpr')
def functions(text):
	text = re.sub(comment.replace('(?m-s:', '(?m:'), '', text)
	return [re.match(name, m.group(0)).group(0) for m in re.finditer(main, text)]
sample = 'implement X;\n# f()\n{\ninit(nil: ref Draw->Context,\n\targs: list of string)\n{\n}\n\nT.m(t: self ref T): int\n{\n\treturn 0;\n}\nX: module { f: fn(); };\n'
ok(functions(sample) == ['init', 'T.m'], 'the Function List finds a function and a method: ' + str(functions(sample)))

tree = os.environ.get('INFERNODE')
if tree and os.path.isdir(os.path.join(tree, 'limbo')):
	lex = open(os.path.join(tree, 'limbo', 'lex.c'), encoding='latin-1').read()
	kw = lex[lex.index('keywords[]'):]
	kw = set(re.findall(r'"(\w+)",\s*L', kw[:kw.index('};')]))
	ok(kw <= words, 'every keyword of the compiler\'s lexer is a keyword here' + ('' if kw <= words else ': missing ' + ' '.join(sorted(kw - words))))
	ok(words - kw <= {'nil', 'iota', 'string', 'int', 'big', 'byte', 'real', 'array', 'list', 'chan'} | kw,
		'no word is a keyword here that the lexer does not know: ' + ' '.join(sorted(words - kw)))
	seen = want = 0
	missed = []
	for root, dirs, files in os.walk(os.path.join(tree, 'appl')):
		for f in files:
			if not f.endswith('.b'):
				continue
			t = open(os.path.join(root, f), encoding='utf-8', errors='replace').read()
			# a function: a name and ( at the margin, its { at the margin later
			ref = set(re.findall(r'(?m)^([A-Za-z_]\w*(?:\.[A-Za-z_]\w*)?)\s*\([^;{}]*?\)[^;{}\n]*\n\{', t))
			got = set(functions(t))
			want += len(ref)
			seen += len(ref & got)
			missed += [f + ':' + n for n in ref - got]
	ok(seen == want, 'the Function List finds %d of the tree\'s %d functions%s' % (seen, want, '' if not missed else ': not ' + ' '.join(missed[:8])))
else:
	print('SKIP: INFERNODE not set')
print('FAIL' if fails else 'ALL PASS')
sys.exit(1 if fails else 0)
