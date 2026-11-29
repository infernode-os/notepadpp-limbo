#!/usr/bin/env python3
# gen.py - writes the Notepad++ user defined languages (UDL 2.1) for Limbo,
# the Inferno shell and mk, in Notepad++'s own export format, from the
# word lists below (which follow vscode-limbo's grammars and the native
# compiler's lexer). python3 gen.py > /dev/null checks them.
import sys
from xml.sax.saxutils import quoteattr

KEYWORD_SLOTS = 8
DELIM_SLOTS = 8

def udl(name, ext, comments, keywords, operators1, delimiters, folds_open,
		folds_close, num_extras1='', num_prefix1='', styles=None, prefix=()):
	kw = list(keywords) + [''] * (KEYWORD_SLOTS - len(keywords))
	d = []
	for i, (o, e, c) in enumerate(delimiters):
		d += ['%02d%s' % (3*i, o), '%02d%s' % (3*i+1, e), '%02d%s' % (3*i+2, c)]
	for i in range(len(delimiters), DELIM_SLOTS):
		d += ['%02d' % (3*i), '%02d' % (3*i+1), '%02d' % (3*i+2)]
	lists = [
		('Comments', comments),
		('Numbers, prefix1', num_prefix1), ('Numbers, prefix2', ''),
		('Numbers, extras1', num_extras1), ('Numbers, extras2', ''),
		('Numbers, suffix1', ''), ('Numbers, suffix2', ''), ('Numbers, range', ''),
		('Operators1', operators1), ('Operators2', ''),
		('Folders in code1, open', folds_open), ('Folders in code1, middle', ''),
		('Folders in code1, close', folds_close),
		('Folders in code2, open', ''), ('Folders in code2, middle', ''), ('Folders in code2, close', ''),
		('Folders in comment, open', ''), ('Folders in comment, middle', ''), ('Folders in comment, close', ''),
	] + [('Keywords%d' % (i+1), w) for i, w in enumerate(kw)] + [('Delimiters', ' '.join(d))]
	st = dict(DEFAULT='', COMMENTS='008000', **{'LINE COMMENTS': '008000'},
		NUMBERS='098658', OPERATORS='000000', **{'FOLDER IN CODE1': '000000',
		'FOLDER IN CODE2': '000000', 'FOLDER IN COMMENT': '008000'})
	for i in range(KEYWORD_SLOTS):
		st['KEYWORDS%d' % (i+1)] = ''
	for i in range(DELIM_SLOTS):
		st['DELIMITERS%d' % (i+1)] = ''
	st.update(styles or {})
	out = ['    <UserLang name=%s ext=%s udlVersion="2.1">' % (quoteattr(name), quoteattr(ext)),
		'        <Settings>',
		'            <Global caseIgnored="no" allowFoldOfComments="no" foldCompact="no" forcePureLC="0" decimalSeparator="0" />',
		'            <Prefix ' + ' '.join('Keywords%d="%s"' % (i+1, 'yes' if i+1 in prefix else 'no') for i in range(KEYWORD_SLOTS)) + ' />',
		'        </Settings>',
		'        <KeywordLists>']
	for n, v in lists:
		out.append('            <Keywords name=%s>%s</Keywords>' % (quoteattr(n), esc(v)))
	out += ['        </KeywordLists>', '        <Styles>']
	for n, fg in st.items():
		bold = 1 if n.startswith('KEYWORDS') and fg else 0
		# colorStyle 1: the colour given in front, the theme's behind
		cs = 1 if fg else 0
		out.append('            <WordsStyle name=%s fgColor="%s" bgColor="FFFFFF" colorStyle="%d" fontName="" fontStyle="%d" nesting="0" />'
			% (quoteattr(n), fg or '000000', cs, bold))
	out += ['        </Styles>', '    </UserLang>']
	return '\n'.join(out)

def esc(s):
	return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def doc(langs):
	return '<?xml version="1.0" encoding="UTF-8" ?>\n<NotepadPlus>\n' + '\n'.join(langs) + '\n</NotepadPlus>\n'

LIMBO = udl('Limbo', 'b',
	# a # to the end of the line
	'00# 01 02((EOL)) 03 04',
	[
		# control (limbo/lex.c's keywords[])
		'alt break case continue do else exit for if raise return spawn while',
		# declarations
		'adt con cyclic dynamic exception fn implement import include load module of or pick raises ref self to type',
		# types
		'array big byte chan fixed int list real string',
		# operators that are words
		'hd len tagof tl',
		# constants
		'iota nil',
	],
	'! % & ( ) * + , - . / : ; < = > [ ] ^ | ~',
	# "string" (one line, \ escapes), 'c', `raw string`
	[('"', '\\', '" ((EOL))'), ("'", '\\', "' ((EOL))"), ('`', '', '`')],
	'{', '}',
	# 16r1F, 2r1010, 1.5e3: letters a number may hold
	num_extras1='r R a b c d e f A B C D E F',
	styles={'KEYWORDS1': '0000FF', 'KEYWORDS2': '0000FF', 'KEYWORDS3': '267F99',
		'KEYWORDS4': '795E26', 'KEYWORDS5': '0070C1',
		'DELIMITERS1': 'A31515', 'DELIMITERS2': 'A31515', 'DELIMITERS3': 'A31515'})

INFERNOSH = udl('Inferno sh', '',
	'00# 01 02((EOL)) 03 04',
	[
		# sh(1)'s and sh-std(1)'s control
		'and apply break continue fn for getlines if in no or raise rescue subfn while',
		# builtins
		'builtin exit flag load loaded pctl quote run status unload unquote whatis',
		# $variables: a $ and what follows
		'$',
	],
	'& ; | ^ = ~ < > ( ) @',
	# 'quoted', '' in it a quote (Notepad++ has no doubling: one string
	# then another, which looks the same)
	[("'", '', "'")],
	'{', '}',
	styles={'KEYWORDS1': '0000FF', 'KEYWORDS2': '795E26', 'KEYWORDS3': '001080',
		'DELIMITERS1': 'A31515'},
	# Keywords3, $, a prefix: $name, $#name, $"name
	prefix=(3,))

MK = udl('mk', '',
	'00# 01 02((EOL)) 03 04',
	[
		# mk(1)'s variables
		'$target $stem $prereq $newprereq $alltarget $newmember $nproc $pid $stem0 $stem1 $stem2 $stem3 $stem4 $stem5 $stem6 $stem7 $stem8 $stem9 $ROOT $SYSHOST $OBJTYPE $SHELLTYPE $O $OS',
		'$',
	],
	': = < % & | \\',
	[("'", '', "'"), ('${', '', '}')],
	'', '',
	styles={'KEYWORDS1': 'AF00DB', 'KEYWORDS2': '001080', 'DELIMITERS1': 'A31515', 'DELIMITERS2': '001080'},
	prefix=(2,))

FILES = {'Limbo_byInferNode.xml': [LIMBO], 'Inferno-sh.xml': [INFERNOSH], 'mk.xml': [MK]}

if __name__ == '__main__':
	import os, xml.dom.minidom
	here = os.path.dirname(os.path.abspath(__file__))
	for f, langs in FILES.items():
		text = doc(langs)
		xml.dom.minidom.parseString(text)	# well formed
		p = os.path.join(here, 'udl', f)
		os.makedirs(os.path.dirname(p), exist_ok=True)
		with open(p, 'w', encoding='utf-8', newline='\r\n') as o:
			o.write(text)
		print(p)
