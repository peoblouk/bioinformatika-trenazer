# Bioinformatika – Linux trenažér

[**Spustit v Codespaces**](https://codespaces.new/peoblouk/bioinformatika-trenazer)

## Začni cvičit

1. Přihlas se na GitHub vlastním účtem, otevři odkaz a vytvoř Codespace.
2. Po přípravě se automaticky otevře výukový panel v editoru a skutečný Bash terminál dole. Pokud se VS Code zeptá na povolení automatických úloh, povol je pro tento repozitář.
3. Čti zadání nahoře a piš příkazy dole. Správný příkaz tě posune automaticky. Vpravo sleduj živý strom souborů, změny, obsah a FASTA hlavičky.
4. Pokud nevíš, použij tlačítko Zobrazit příkaz. Panel vysvětlí jednotlivé části příkazu.

Na tabletu doporučujeme orientaci na šířku. Všech 34 kroků je v panelu. Příkazy se provádějí ve skutečném Linuxu, nikoli v simulaci. Kontrola pracuje s příkazem, návratovým kódem a pracovní složkou; nejde o obecný analyzátor všech možných ekvivalentních příkazů.

### Pokud se okno automaticky neotevře

- Otevři panel **Ports**, u 8765 vyber **Preview in Editor**. Port nech soukromý.
- Pokud terminál chybí, otevři **Terminal → New Terminal** a vyber profil **Bioinformatika**.
- Pokud server neběží, z libovolné složky v repozitáři spusť `bash /workspaces/bioinformatika-trenazer/tools/start.sh`.

### Aktualizace již existujícího Codespace

V terminálu spusť `git pull --ff-only`, potom přes paletu příkazů spusť **Codespaces: Rebuild Container**. Případně vytvoř nový Codespace z aktuální verze. Existující složku cviceni příprava znovu nepřepisuje.

## Obsah

34 kroků: mkdir, ls, cd, pwd, mv, cat, wc, grep, přesměrování, roury, history, Conda, MAFFT, for, rm, chmod, spouštění skriptů. Vstupní data jsou syntetická (8 FASTA hlaviček, 16 řádků v all.fasta). Zápis cd.. je úmyslná chyba.

## Obnovení cvičení

Z kořene repozitáře spusť `bash tools/reset.sh`. Původní cvičení se zálohuje. Zavři starý terminál, otevři nový profil Bioinformatika a v panelu klikni Od začátku. Balíčky Conda zůstávají.

Historie cvičení je lokální v Codespace a není součástí commitu. Panel poskytuje pouze čtení souborů a událostí; nespouští vzdálené příkazy. Po skončení Codespace zastav kvůli výpočetní kvótě.
