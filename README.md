# notepadpp-limbo

[Limbo](https://infernode.io), the Inferno® shell and mk for
[Notepad++](https://notepad-plus-plus.org), from the InferNode project:
user defined languages (UDL 2.1) and a Function List parser. The same
languages as [vscode-limbo](https://github.com/infernode-os/vscode-limbo)
and [vim-limbo](https://github.com/infernode-os/vim-limbo).

- `udl/Limbo_byInferNode.xml`: Limbo, for `.b` files. Its keywords are the native
  compiler's (`limbo/lex.c`), with `nil` and `iota`; `#` comments;
  `"strings"` and `'c'` with `\` escapes, `` `raw strings` ``; radix
  numbers (`16r1F`); folding on braces.
- `udl/Inferno-sh.xml`: the Inferno shell (sh(1), sh-std(1)): its control
  words and builtins, `$variables`, `'quotes'`, folding on braces.
- `udl/mk.xml`: mk(1): its variables (`$target`, `$stem`, ...), `${...}`,
  comments.
- `functionList/limbo.xml`: every function and method of a `.b` in the
  Function List panel (View > Function List).

## Install

From Notepad++'s own collection of user defined languages, once it is
listed there: [notepad-plus-plus/userDefinedLanguages](https://github.com/notepad-plus-plus/userDefinedLanguages).
Or by hand, as follows.

Language > User Defined Language > Define your language... > Import,
and choose each file in `udl/`. Or copy them into
`%AppData%\Notepad++\userDefineLangs\` and start Notepad++ again.

Limbo is chosen for `.b` files. The Inferno shell and mk have no
extension to go by (`mkfile`, `#!/dis/sh` scripts, and `.sh`, which is a
POSIX shell's to Notepad++): choose them from the Language menu. A `.m`
module interface can be given Limbo the same way, or by adding `m` to
Limbo's extensions in the User Defined Language dialog, which takes `.m`
from Objective-C.

For the Function List, copy `functionList/limbo.xml` into
`%AppData%\Notepad++\functionList\`, and add to `overrideMap.xml` there,
inside `<associationMap>`:

```xml
<association id="limbo.xml" userDefinedLangName="Limbo"/>
```

The colours are for a light theme; for a dark one, change them in the
User Defined Language dialog.

## Changing them

The files are made by `gen.py` from its word lists; change those and run

```bash
python3 gen.py
```

`test.py` checks that the files are what `gen.py` makes, that each is well
formed and has every list and style UDL 2.1 has, and with
`INFERNODE=/path/to/infernode` that Limbo's keywords are the compiler's
and that the Function List finds every function of the tree:

```bash
INFERNODE=/path/to/infernode python3 test.py
```

These checks run on Linux; the definitions have not been run in
Notepad++ itself by the tests.

## Releasing

Actions > Release > Run workflow, with the version (`0.1.1`): every test
runs on main and, if they pass, the commit is tagged `v<version>`. Notepad++'s collection points at the file on main, so a change there reaches it without another pull request.
Every night the tests also run against InferNode's master, and an issue
labelled `canary` stays open while they fail there.

## Notices

Inferno® Operating System, originally by Bell Labs (Lucent), then Vita
Nuova Holdings. InferNode is a fork of it by infernode-os.

Inferno and Limbo are registered trademarks of Vita Nuova Holdings
Limited in the USA and other countries. They are used here only to name
the language these files support. This is not made or endorsed by Vita
Nuova. InferNode™ and its logo are trademarks of Peter Finn.

MIT licensed. See [LICENSE](LICENSE).
