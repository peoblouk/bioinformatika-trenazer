# Bioinformatika – průzkumník

[Otevřít v GitHub Codespaces](https://codespaces.new/peoblouk/bioinformatika-trenazer)

Průzkumník je nyní nativní panel VS Code, který čte skutečné soubory v cviceni. Terminál Bash se otevírá dole. Nepoužívá port, webový server ani přihlašování v iframe.

## Existující Codespace

V terminálu spusť:

```bash
git pull --ff-only
bash "$(git rev-parse --show-toplevel)/tools/install-explorer.sh"
```

Pokud se panel neotevře, stiskni F1 a zvol Developer: Reload Window. Ručně jej lze otevřít příkazem Bioinformatika: Otevřít průzkumník. Nový Codespace instalaci zkouší automaticky při připojení. Případně potvrď důvěru v repozitář.

## Cvičení

Piš příkazy do terminálu Bioinformatika. Složky a soubory se aktualizují automaticky. Kliknutím na soubor zobrazíš jeho obsah. Modré zvýraznění označuje aktuální složku terminálu. Cvičná data jsou syntetická. Conda se připravuje při vytvoření prostředí. Po výuce Codespace zastav.

Původní webový server zůstává pouze jako záložní možnost, automaticky se nespouští. Port není nutné zveřejňovat.
