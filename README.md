# Bioinformatika – průzkumník

[**Otevřít v GitHub Codespaces**](https://codespaces.new/peoblouk/bioinformatika-trenazer)

Po vytvoření Codespace se má otevřít průzkumník v editoru nahoře a skutečný Bash terminál dole. Piš příkazy do terminálu. Průzkumník automaticky ukazuje aktuální složku, její obsah a změny souborů. Klepnutím na složku nebo soubor si můžeš prohlédnout obsah; tlačítko Sledovat terminál vrátí náhled na pracovní adresář. Kliknutí v průzkumníku nemění pracovní adresář Bashe.

Pro první spuštění případně potvrď důvěru v repozitář a automatické úlohy. Port 8765 nech soukromý.

## Aktualizace existujícího Codespace

V terminálu spusť `git pull --ff-only` a v paletě příkazů zvol **Codespaces: Rebuild Container**. Nebo vytvoř nový Codespace z aktuální verze.

Pokud se náhled neotevře, v **Ports** u portu 8765 vyber **Preview in Editor**. Pokud chybí terminál, zvol **Terminal → New Terminal** (profil Bioinformatika). Server můžeš z kořene repozitáře spustit příkazem `bash tools/start.sh`.

## Cvičení

Výchozí složka `cviceni` obsahuje tři syntetické FASTA soubory a mafft.sh. Prostředí test_project_env připravuje Conda. MAFFT lze nainstalovat podle školního zadání. Připravené soubory můžeš obnovit z kořene repozitáře příkazem `bash tools/reset.sh`; původní data se zálohují. Poté otevři nový terminál.

Průzkumník pouze čte soubory uvnitř cviceni a pracovní adresář; žádné příkazy přes web nespouští. Příkazy se neodesílají do webového panelu. Historie Bash zůstává lokální. Po skončení Codespace zastav.
