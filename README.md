# Bioinformatika – průzkumník

[**Otevřít v GitHub Codespaces**](https://codespaces.new/peoblouk/bioinformatika-trenazer)

Skutečný Bash dole, grafický průzkumník nahoře. Složky se sledují v celém repozitáři, aktuální adresář i mimo něj. Panel má pevnou výšku, položky a náhledy jsou stránkované. Modrá označuje čtení a pracovní adresář, zelená vytvoření či změnu, červená odstranění. Šipka znázorňuje přesun nebo kopii. Není potřeba žádný server ani port.

## Existující Codespace

V terminálu spusť:

```bash
git pull --ff-only
bash "$(git rev-parse --show-toplevel)/tools/install-explorer.sh"
```

Poté F1 → Developer: Reload Window. Používej terminál **Bioinformatika · Bash**. Případně F1 → Bioinformatika: Otevřít průzkumník. Staré terminály lze zavřít až po uložení práce; nový má vlastní sledování. Nový Codespace instalaci zkouší automaticky po připojení. Povol důvěru v repozitář, pokud se VS Code zeptá.

## Chování

`ls`, `pwd`, `cd`, `mkdir`, `mv`, `cp`, `rm`, `cat`, `grep`, `wc`, `chmod`, přesměrování a další příkazy z cvičení. Změny jsou odvozené ze skutečných souborů před a po dokončení příkazu; nejde o simulaci nebo plný parser Bashe. Složitá shellová syntaxe může mít omezené zvýraznění. Náhled čte běžné textové soubory v repozitáři, mimo něj ukazuje názvy a metadata. Velké složky jsou omezené na 1500 položek a velké soubory na prvních 16 kB; náhledy se stránkují. Stav jednotlivých terminálů je oddělený v lokální cache, není commitován.

Původní cvičení zůstává beze změny. Po výuce Codespace zastav.
