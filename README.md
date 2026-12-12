# Bioinformatika – Linux trenažér

[Otevřít v GitHub Codespaces](https://codespaces.new/peoblouk/bioinformatika-trenazer)

## Na tabletu

1. Přihlas se na GitHub vlastním účtem a otevři odkaz výše. Vytvoř Codespace.
2. Po dokončení přípravy otevři Terminal → New Terminal. Výchozí složka je `cviceni`.
3. V panelu PORTS otevři port 8765 – Výukový panel. Port nech soukromý. Pokud se panel nespustí, z kořene repozitáře spusť `bash tools/start.sh`.
4. Zadej příkazy do skutečného terminálu a sleduj živý strom souborů v panelu. Dokončení potvrzuješ sama. Na tabletu přepínej karty nebo použij rozdělenou obrazovku.

## Cvičení

34 kroků: `mkdir`, `ls`, `cd`, `pwd`, `mv`, `cat`, `wc`, `grep`, `>`, `|`, `history`, Conda, MAFFT, cyklus `for`, `rm`, `chmod`, spuštění skriptu.

FASTA sekvence jsou syntetické. Očekávej 8 hlaviček a 16 řádků v all.fasta. Zápis `cd..` je záměrně chybný. Před druhou částí se vrať do `cviceni`; před chmod přesuň skript příkazem `mv ../mafft.sh .`.

## Reset

V kořeni repozitáře spusť `bash tools/reset.sh`. Původní cvičení bude přesunuto do zálohy. Otevři nový terminál a v panelu vyber Od začátku. Conda a MAFFT zůstávají.

Panel pouze čte soubory v `cviceni`, nespouští příkazy. Pracuješ ve skutečném Linuxu. Po skončení Codespace zastav, aby nečerpal výpočetní kvótu.
